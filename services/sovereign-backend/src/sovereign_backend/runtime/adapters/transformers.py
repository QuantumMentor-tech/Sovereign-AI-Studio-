"""
Transformers runtime adapter — Step 33.
Probes installed torch + transformers + safetensors packages.
Never adds dependencies. Local files only. trust_remote_code=False always.
Safetensors-only for initial production support (no unsafe pickle loads).
"""
from __future__ import annotations
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, TYPE_CHECKING

from sovereign_backend.runtime.adapters.base import BaseRuntimeAdapter
from sovereign_backend.runtime.errors import (
    ERR_RUNTIME_NOT_INSTALLED, ERR_RUNTIME_INCOMPATIBLE,
    ERR_RUNTIME_EXECUTION_FAILED, ERR_RUNTIME_CANCELLED, ERR_RUNTIME_TIMEOUT,
)
from sovereign_backend.runtime.limits import (
    PROBE_TIMEOUT_SECONDS, EXECUTION_TIMEOUT_SECONDS, MAX_OUTPUT_BYTES,
    MAX_PROMPT_CHARS, MAX_NEW_TOKENS, MIN_TEMPERATURE, MAX_TEMPERATURE,
)
from sovereign_backend.runtime.models import (
    AdapterInfo, AdapterProbeResult, ModelCompatibilityResult,
    GenerateOnceRequest, GenerateOnceResult, RuntimeProfileOptions,
)
from sovereign_backend.runtime.resource_guard import check_resource_advisory

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

logger = logging.getLogger(__name__)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_import_version(module_name: str) -> Optional[str]:
    """Safely import a module and return its version. No path mutation."""
    try:
        import importlib
        mod = importlib.import_module(module_name)
        v = getattr(mod, "__version__", None)
        return str(v)[:32] if v else "unknown"
    except ImportError:
        return None
    except Exception:
        return None


def _tokenization_options(
    profile_options: Optional[RuntimeProfileOptions],
) -> dict[str, object]:
    options: dict[str, object] = {"return_tensors": "pt"}
    if profile_options is not None:
        options.update({
            "truncation": True,
            "max_length": profile_options.context_size,
        })
    return options


class TransformersAdapter(BaseRuntimeAdapter):
    """Transformers runtime adapter. Safetensors-only. No trust_remote_code."""

    ADAPTER_ID = "transformers"
    ADAPTER_VERSION = "1.0"

    def __init__(self) -> None:
        self._torch_version: Optional[str] = None
        self._transformers_version: Optional[str] = None
        self._safetensors_version: Optional[str] = None
        self._available: bool = False
        self._cuda_available: bool = False
        self._mps_available: bool = False

    @property
    def adapter_id(self) -> str:
        return self.ADAPTER_ID

    @property
    def display_name(self) -> str:
        return "Hugging Face Transformers"

    @property
    def adapter_version(self) -> str:
        return self.ADAPTER_VERSION

    @property
    def supported_package_kinds(self) -> list[str]:
        return ["transformers-package", "safetensors-package"]

    @property
    def supported_compute_hints(self) -> list[str]:
        return ["cpu", "cuda", "metal"]

    def probe(self) -> AdapterProbeResult:
        """Probe installed torch/transformers packages. No sys.path mutation."""
        probed_at = _now_iso()

        torch_v = _safe_import_version("torch")
        tf_v = _safe_import_version("transformers")
        st_v = _safe_import_version("safetensors")

        if torch_v is None or tf_v is None:
            self._available = False
            missing = []
            if torch_v is None:
                missing.append("torch")
            if tf_v is None:
                missing.append("transformers")
            return AdapterProbeResult(
                adapter_id=self.ADAPTER_ID,
                availability_state="not-installed",
                error_code=ERR_RUNTIME_NOT_INSTALLED,
                probed_at=probed_at,
            )

        self._torch_version = torch_v
        self._transformers_version = tf_v
        self._safetensors_version = st_v

        # Probe accelerator availability safely
        try:
            import torch  # type: ignore[import]
            self._cuda_available = torch.cuda.is_available()
        except Exception:
            self._cuda_available = False

        try:
            import torch  # type: ignore[import]
            self._mps_available = (
                hasattr(torch.backends, "mps") and
                torch.backends.mps.is_available()
            )
        except Exception:
            self._mps_available = False

        self._available = True
        version_str = f"torch={torch_v} transformers={tf_v}"

        logger.info(
            '{"event": "transformers_probed", "torch": "%s", "tf": "%s"}',
            torch_v, tf_v,
        )
        return AdapterProbeResult(
            adapter_id=self.ADAPTER_ID,
            availability_state="supported",
            runtime_version=version_str,
            probed_at=probed_at,
        )

    def resolve_compatibility(
        self,
        model_id: str,
        model_source_path: str,
        package_kind: str,
        model_size_bytes: Optional[int],
        metadata: Optional[dict],
        hardware_snapshot: Optional[dict],
    ) -> ModelCompatibilityResult:
        """Resolve Transformers model compatibility. Safetensors-only."""
        warnings: list[str] = []

        if not self._available:
            return ModelCompatibilityResult(
                model_id=model_id,
                adapter_id=self.ADAPTER_ID,
                compatibility_state="incompatible",
                warnings=["Transformers runtime not installed."],
            )

        if package_kind not in ("transformers-package", "safetensors-package"):
            return ModelCompatibilityResult(
                model_id=model_id,
                adapter_id=self.ADAPTER_ID,
                compatibility_state="incompatible",
                warnings=[f"Unsupported package kind: {package_kind}."],
            )

        # Verify source exists
        source = Path(model_source_path)
        if not source.exists():
            return ModelCompatibilityResult(
                model_id=model_id,
                adapter_id=self.ADAPTER_ID,
                compatibility_state="incompatible",
                warnings=["Model source not found."],
            )

        # Check for safetensors weights (required for initial production support)
        if source.is_dir():
            has_safetensors = any(source.glob("*.safetensors"))
            if not has_safetensors:
                warnings.append(
                    "No safetensors weights found. "
                    "PyTorch .bin/.pt weights require unsafe pickle loading "
                    "which is not supported in Step 33."
                )
                return ModelCompatibilityResult(
                    model_id=model_id,
                    adapter_id=self.ADAPTER_ID,
                    compatibility_state="incompatible",
                    warnings=warnings,
                )

        # Check trust_remote_code requirement
        config_path = source / "config.json" if source.is_dir() else None
        if config_path and config_path.exists():
            try:
                import json
                size = config_path.stat().st_size
                if size < 4 * 1024 * 1024:
                    with open(config_path, "r", errors="replace") as f:
                        cfg = json.load(f)
                    if cfg.get("trust_remote_code") is True:
                        return ModelCompatibilityResult(
                            model_id=model_id,
                            adapter_id=self.ADAPTER_ID,
                            compatibility_state="incompatible",
                            warnings=["Model requires trust_remote_code=True which is not permitted."],
                        )
            except Exception:
                warnings.append("Could not verify model configuration.")

        # Resource advisory
        hw = hardware_snapshot or {}
        total_mem = hw.get("memory", {}).get("total_bytes") if hw else None
        avail_mem = hw.get("memory", {}).get("available_bytes") if hw else None
        advisory = check_resource_advisory(model_size_bytes, total_mem, avail_mem, warnings)

        # Compute hint
        compute_hint = "cpu"
        if self._cuda_available:
            compute_hint = "cuda"
        elif self._mps_available:
            compute_hint = "metal"

        state = "compatible"
        if advisory == "blocked" or warnings:
            state = "compatible-with-warning"

        return ModelCompatibilityResult(
            model_id=model_id,
            adapter_id=self.ADAPTER_ID,
            compatibility_state=state,
            preferred_compute_hint=compute_hint,
            resource_advisory=advisory,
            warnings=warnings[:10],
        )

    def generate_once(
        self,
        request: GenerateOnceRequest,
        model_source_path: str,
        ctx: Optional["ExecutionContext"] = None,
        profile_options: Optional[RuntimeProfileOptions] = None,
    ) -> GenerateOnceResult:
        """Not used directly — see _generate_once_internal."""
        raise NotImplementedError("Use _generate_once_internal")

    def _generate_once_internal(
        self,
        job_id: str,
        request: GenerateOnceRequest,
        model_source_path: str,
        ctx: Optional["ExecutionContext"] = None,
    ) -> GenerateOnceResult:
        """
        Execute one bounded Transformers inference.
        local_files_only=True. trust_remote_code=False. Safetensors only.
        Prompt and output never logged.
        """
        if not self._available:
            return GenerateOnceResult(
                job_id=job_id,
                model_id=request.model_id,
                adapter_id=self.ADAPTER_ID,
                text="",
                finish_reason="runtime-error",
                runtime_warnings=["Transformers not available."],
            )

        prompt = request.prompt[:MAX_PROMPT_CHARS]
        max_tokens = max(1, min(request.maximum_new_tokens, MAX_NEW_TOKENS))
        temp = max(MIN_TEMPERATURE, min(request.temperature, MAX_TEMPERATURE))

        start = time.monotonic()
        tokenizer = None
        model = None
        previous_threads = None
        try:
            import torch  # type: ignore[import]
            from transformers import AutoTokenizer, AutoModelForCausalLM  # type: ignore[import]

            if profile_options is not None:
                previous_threads = torch.get_num_threads()
                torch.set_num_threads(profile_options.cpu_threads)

            if ctx and ctx.is_cancellation_requested():
                return GenerateOnceResult(
                    job_id=job_id, model_id=request.model_id, adapter_id=self.ADAPTER_ID,
                    text="", finish_reason="cancelled",
                    duration_ms=round((time.monotonic() - start) * 1000, 1),
                    runtime_warnings=[],
                )

            # Load from local files only — never contact remote hubs
            tokenizer = AutoTokenizer.from_pretrained(
                model_source_path,
                local_files_only=True,
                trust_remote_code=False,
            )
            model = AutoModelForCausalLM.from_pretrained(
                model_source_path,
                local_files_only=True,
                trust_remote_code=False,
            )

            # Select device
            device = "cpu"
            compute_mode = profile_options.compute_mode if profile_options else "automatic"
            if compute_mode != "cpu":
                if self._cuda_available:
                    device = "cuda"
                elif self._mps_available:
                    device = "mps"
                elif compute_mode == "accelerator-preferred":
                    return GenerateOnceResult(
                        job_id=job_id, model_id=request.model_id, adapter_id=self.ADAPTER_ID,
                        text="", finish_reason="runtime-error",
                        duration_ms=round((time.monotonic() - start) * 1000, 1),
                        runtime_warnings=["Accelerator-preferred mode requested but no accelerator is available."],
                    )

            model = model.to(device)

            if ctx and ctx.is_cancellation_requested():
                return GenerateOnceResult(
                    job_id=job_id, model_id=request.model_id, adapter_id=self.ADAPTER_ID,
                    text="", finish_reason="cancelled",
                    duration_ms=round((time.monotonic() - start) * 1000, 1),
                    runtime_warnings=[],
                )

            inputs = tokenizer(prompt, **_tokenization_options(profile_options)).to(device)
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=max_tokens,
                    temperature=temp if temp != 1.0 else None,
                    do_sample=temp > 0,
                )

            input_len = inputs["input_ids"].shape[1]
            new_tokens = outputs[0][input_len:]
            text = tokenizer.decode(new_tokens, skip_special_tokens=True)

            # Bound output
            if len(text.encode("utf-8")) > MAX_OUTPUT_BYTES:
                text = text[:MAX_OUTPUT_BYTES // 4]
                finish_reason = "maximum-tokens"
            else:
                finish_reason = "completed"
                if len(new_tokens) >= max_tokens:
                    finish_reason = "maximum-tokens"

            duration_ms = round((time.monotonic() - start) * 1000, 1)
            if profile_options is not None and duration_ms > profile_options.execution_timeout_seconds * 1000:
                return GenerateOnceResult(
                    job_id=job_id, model_id=request.model_id, adapter_id=self.ADAPTER_ID,
                    text="", finish_reason="timeout", duration_ms=duration_ms,
                    runtime_warnings=["Execution exceeded the profile timeout."],
                )
            logger.info(
                '{"event": "transformers_generation_complete", "finish_reason": "%s", '
                '"duration_ms": %.1f}', finish_reason, duration_ms,
            )
            return GenerateOnceResult(
                job_id=job_id, model_id=request.model_id, adapter_id=self.ADAPTER_ID,
                text=text, finish_reason=finish_reason,
                generated_token_count=len(new_tokens),
                duration_ms=duration_ms, runtime_warnings=[],
            )

        except Exception as exc:
            duration_ms = round((time.monotonic() - start) * 1000, 1)
            logger.error(
                '{"event": "transformers_generation_error", "error_type": "%s"}',
                type(exc).__name__,
            )
            return GenerateOnceResult(
                job_id=job_id, model_id=request.model_id, adapter_id=self.ADAPTER_ID,
                text="", finish_reason="runtime-error",
                duration_ms=duration_ms,
                runtime_warnings=[f"Execution error: {type(exc).__name__}"],
            )
        finally:
            if previous_threads is not None:
                try:
                    import torch  # type: ignore[import]
                    torch.set_num_threads(previous_threads)
                except Exception:
                    pass
            # Dispose model references
            if model is not None:
                try:
                    del model
                except Exception:
                    pass
            if tokenizer is not None:
                try:
                    del tokenizer
                except Exception:
                    pass
            try:
                import torch  # type: ignore[import]
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass

    def generate_stream(
        self,
        request: GenerateOnceRequest,
        model_source_path: str,
        on_delta,
        cancellation_context=None,
        profile_options: Optional[RuntimeProfileOptions] = None,
    ) -> GenerateOnceResult:
        """
        Execute bounded streaming Transformers inference on an owned worker thread.
        Local files only (trust_remote_code=False). Respects cancellation stopping criteria.
        """
        import threading
        import time

        if not self._available:
            return GenerateOnceResult(
                job_id=getattr(cancellation_context, "job_id", "stream"),
                model_id=request.model_id,
                adapter_id=self.ADAPTER_ID,
                text="",
                finish_reason="runtime-error",
                runtime_warnings=["Transformers runtime not available."],
            )

        start = time.monotonic()
        max_output_bytes = 256 * 1024
        max_tokens = min(max(1, request.maximum_new_tokens), 2048)
        timeout_s = min(
            profile_options.execution_timeout_seconds if profile_options else 120,
            600,
        )
        model = None
        tokenizer = None
        worker: Optional[threading.Thread] = None
        assembled: list[str] = []
        total_bytes = 0
        output_limit_hit = False
        worker_error: list[str] = []

        try:
            import torch  # type: ignore[import]
            from transformers import (  # type: ignore[import]
                AutoModelForCausalLM,
                AutoTokenizer,
                StoppingCriteria,
                StoppingCriteriaList,
                TextIteratorStreamer,
            )

            class _CancelCriteria(StoppingCriteria):
                def __call__(self, input_ids, scores, **kwargs) -> bool:
                    if cancellation_context and cancellation_context.is_cancellation_requested():
                        return True
                    if (time.monotonic() - start) > timeout_s:
                        return True
                    return False

            tokenizer = AutoTokenizer.from_pretrained(
                model_source_path, local_files_only=True, trust_remote_code=False
            )
            model = AutoModelForCausalLM.from_pretrained(
                model_source_path, local_files_only=True, trust_remote_code=False
            )
            inputs = tokenizer(request.prompt, return_tensors="pt")
            streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)

            def _run() -> None:
                try:
                    with torch.no_grad():
                        model.generate(
                            **inputs,
                            max_new_tokens=max_tokens,
                            do_sample=request.temperature > 0.0,
                            temperature=max(request.temperature, 1e-5) if request.temperature > 0.0 else None,
                            streamer=streamer,
                            stopping_criteria=StoppingCriteriaList([_CancelCriteria()]),
                        )
                except Exception as exc:
                    worker_error.append(type(exc).__name__)

            worker = threading.Thread(target=_run, daemon=True)
            worker.start()

            for delta in streamer:
                if cancellation_context and cancellation_context.is_cancellation_requested():
                    break
                if (time.monotonic() - start) > timeout_s:
                    break
                if not delta:
                    continue
                delta_bytes = len(delta.encode("utf-8"))
                if total_bytes + delta_bytes > max_output_bytes:
                    output_limit_hit = True
                    break
                total_bytes += delta_bytes
                assembled.append(delta)
                on_delta(delta)

            worker.join(timeout=5.0)
            duration_ms = round((time.monotonic() - start) * 1000, 1)
            full_text = "".join(assembled)

            if cancellation_context and cancellation_context.is_cancellation_requested():
                return GenerateOnceResult(
                    job_id=getattr(cancellation_context, "job_id", "stream"),
                    model_id=request.model_id,
                    adapter_id=self.ADAPTER_ID,
                    text=full_text,
                    finish_reason="cancelled",
                    duration_ms=duration_ms,
                )
            if (time.monotonic() - start) > timeout_s:
                return GenerateOnceResult(
                    job_id=getattr(cancellation_context, "job_id", "stream"),
                    model_id=request.model_id,
                    adapter_id=self.ADAPTER_ID,
                    text=full_text,
                    finish_reason="timeout",
                    duration_ms=duration_ms,
                )
            if output_limit_hit:
                return GenerateOnceResult(
                    job_id=getattr(cancellation_context, "job_id", "stream"),
                    model_id=request.model_id,
                    adapter_id=self.ADAPTER_ID,
                    text=full_text,
                    finish_reason="output-limit",
                    duration_ms=duration_ms,
                )
            if worker_error:
                return GenerateOnceResult(
                    job_id=getattr(cancellation_context, "job_id", "stream"),
                    model_id=request.model_id,
                    adapter_id=self.ADAPTER_ID,
                    text=full_text,
                    finish_reason="runtime-error",
                    duration_ms=duration_ms,
                    runtime_warnings=[f"Execution error: {worker_error[0]}"],
                )
            return GenerateOnceResult(
                job_id=getattr(cancellation_context, "job_id", "stream"),
                model_id=request.model_id,
                adapter_id=self.ADAPTER_ID,
                text=full_text,
                finish_reason="completed",
                duration_ms=duration_ms,
            )
        except Exception as exc:
            return GenerateOnceResult(
                job_id=getattr(cancellation_context, "job_id", "stream"),
                model_id=request.model_id,
                adapter_id=self.ADAPTER_ID,
                text="".join(assembled),
                finish_reason="runtime-error",
                duration_ms=round((time.monotonic() - start) * 1000, 1),
                runtime_warnings=[f"Execution error: {type(exc).__name__}"],
            )
        finally:
            if worker is not None and worker.is_alive():
                worker.join(timeout=2.0)
            if model is not None:
                del model
            if tokenizer is not None:
                del tokenizer

    def dispose(self) -> None:
        pass

    def health(self) -> dict:
        state = "available" if self._available else "unavailable"
        return {
            "adapter_id": self.ADAPTER_ID,
            "status": state,
            "torch_version": self._torch_version,
            "transformers_version": self._transformers_version,
        }
