"""
llama.cpp runtime adapter — Step 33.
Probes llama-cli/llama-server/main executables.
Fixed argument construction. No renderer-controlled flags. No shell.
"""
from __future__ import annotations
import logging
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, TYPE_CHECKING

from sovereign_backend.runtime.adapters.base import BaseRuntimeAdapter
from sovereign_backend.runtime.errors import (
    ERR_RUNTIME_NOT_INSTALLED, ERR_RUNTIME_TIMEOUT, ERR_RUNTIME_CANCELLED,
    ERR_RUNTIME_OUTPUT_LIMIT, ERR_RUNTIME_EXECUTION_FAILED,
)
from sovereign_backend.runtime.limits import (
    PROBE_TIMEOUT_SECONDS, EXECUTION_TIMEOUT_SECONDS, MAX_OUTPUT_BYTES,
    MAX_PROMPT_CHARS, MAX_NEW_TOKENS, MIN_TEMPERATURE, MAX_TEMPERATURE,
)
from sovereign_backend.runtime.models import (
    AdapterInfo, AdapterProbeResult, ModelCompatibilityResult,
    GenerateOnceRequest, GenerateOnceResult, CompatibilityState,
    ResourceAdvisoryState, RuntimeProfileOptions,
)
from sovereign_backend.runtime.resource_guard import check_resource_advisory

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

logger = logging.getLogger(__name__)

# Allowlisted executable names — ordered by preference
_ALLOWLISTED_EXECUTABLES = ("llama-cli", "llama-server", "main")

# Supported GGUF architectures (conservative)
_SUPPORTED_ARCHITECTURES = frozenset({
    "llama", "mistral", "phi", "phi2", "phi3", "gemma", "gemma2",
    "falcon", "mpt", "gptneox", "gpt2", "starcoder", "qwen", "qwen2",
    "internlm", "baichuan", "bloom", "rwkv", "bert",
})

# Environment keys that are safe to inherit
_SAFE_ENV_KEYS = frozenset({"PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "LANG", "LC_ALL"})


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _find_executable() -> Optional[str]:
    """Find first available allowlisted executable."""
    for name in _ALLOWLISTED_EXECUTABLES:
        found = shutil.which(name)
        if found:
            p = Path(found)
            if p.is_file() and not p.is_symlink():
                return str(p)
    return None


def _sanitized_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for k in _SAFE_ENV_KEYS:
        v = os.environ.get(k)
        if v:
            env[k] = v
    return env


class LlamaCppAdapter(BaseRuntimeAdapter):
    """llama.cpp runtime adapter."""

    ADAPTER_ID = "llama-cpp"
    ADAPTER_VERSION = "1.0"

    def __init__(self) -> None:
        self._executable: Optional[str] = None
        self._runtime_version: Optional[str] = None

    @property
    def adapter_id(self) -> str:
        return self.ADAPTER_ID

    @property
    def display_name(self) -> str:
        return "llama.cpp"

    @property
    def adapter_version(self) -> str:
        return self.ADAPTER_VERSION

    @property
    def supported_package_kinds(self) -> list[str]:
        return ["gguf"]

    @property
    def supported_compute_hints(self) -> list[str]:
        return ["cpu", "cuda", "metal"]

    def probe(self) -> AdapterProbeResult:
        """Probe llama.cpp availability. Two-second timeout. No model path."""
        probed_at = _now_iso()
        exe = _find_executable()

        if exe is None:
            self._executable = None
            self._runtime_version = None
            return AdapterProbeResult(
                adapter_id=self.ADAPTER_ID,
                availability_state="not-installed",
                error_code=ERR_RUNTIME_NOT_INSTALLED,
                probed_at=probed_at,
            )

        # Probe version with fixed safe argument
        version_str: Optional[str] = None
        try:
            result = subprocess.run(
                [exe, "--version"],
                capture_output=True,
                timeout=PROBE_TIMEOUT_SECONDS,
                shell=False,
                stdin=subprocess.DEVNULL,
                env=_sanitized_env(),
            )
            raw = (result.stdout + result.stderr)[:512].decode("utf-8", errors="replace")
            # Extract version string safely
            for line in raw.splitlines():
                if "version" in line.lower() or line.strip().startswith("llama"):
                    version_str = line.strip()[:64]
                    break
            if not version_str and raw.strip():
                version_str = raw.strip()[:64]
        except subprocess.TimeoutExpired:
            pass
        except Exception:
            pass

        self._executable = exe
        self._runtime_version = version_str

        logger.info('{"event": "llama_cpp_probed", "version": "%s"}', version_str or "unknown")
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
        """Resolve GGUF model compatibility."""
        warnings: list[str] = []

        if self._executable is None:
            return ModelCompatibilityResult(
                model_id=model_id,
                adapter_id=self.ADAPTER_ID,
                compatibility_state="incompatible",
                warnings=["llama.cpp runtime not installed."],
            )

        if package_kind != "gguf":
            return ModelCompatibilityResult(
                model_id=model_id,
                adapter_id=self.ADAPTER_ID,
                compatibility_state="incompatible",
                warnings=[f"Unsupported package kind: {package_kind}. llama.cpp requires GGUF."],
            )

        # Verify file still exists (path is private — not returned)
        if not Path(model_source_path).exists():
            return ModelCompatibilityResult(
                model_id=model_id,
                adapter_id=self.ADAPTER_ID,
                compatibility_state="incompatible",
                warnings=["Model source file not found."],
            )

        if model_size_bytes is None or model_size_bytes <= 0:
            warnings.append("Model size unknown.")

        # Architecture check
        arch = (metadata or {}).get("architecture_hint", "").lower() if metadata else ""
        if arch and arch not in _SUPPORTED_ARCHITECTURES:
            warnings.append(f"Architecture '{arch}' may not be supported by llama.cpp.")

        # Resource advisory
        hw = hardware_snapshot or {}
        total_mem = hw.get("memory", {}).get("total_bytes") if hw else None
        avail_mem = hw.get("memory", {}).get("available_bytes") if hw else None
        advisory = check_resource_advisory(model_size_bytes, total_mem, avail_mem, warnings)

        # Compute hint
        compute_hint = "cpu"
        if hw:
            for device in hw.get("devices", []):
                hint = device.get("compute_backend_hint", "")
                if hint in ("cuda", "metal") and device.get("detection_status") == "detected":
                    compute_hint = hint
                    break

        state: CompatibilityState = "compatible"
        if advisory == "blocked":
            state = "compatible-with-warning"
        elif warnings:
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
    ) -> GenerateOnceResult:
        """
        Execute one bounded llama.cpp inference.
        Fixed command construction. No renderer flags. No shell.
        Prompt and output are never logged.
        """
        raise NotImplementedError("Use _generate_once_internal")

    def _generate_once_internal(
        self,
        job_id: str,
        request: GenerateOnceRequest,
        model_source_path: str,
        ctx: Optional["ExecutionContext"] = None,
        profile_options: Optional[RuntimeProfileOptions] = None,
    ) -> GenerateOnceResult:
        """Internal generation. Separated for testability."""
        if self._executable is None:
            return GenerateOnceResult(
                job_id=job_id,
                model_id=request.model_id,
                adapter_id=self.ADAPTER_ID,
                text="",
                finish_reason="runtime-error",
                runtime_warnings=["llama.cpp not available."],
            )

        # Validate request limits (double-check)
        prompt = request.prompt[:MAX_PROMPT_CHARS]
        n_predict = max(1, min(request.maximum_new_tokens, MAX_NEW_TOKENS))
        temp = max(MIN_TEMPERATURE, min(request.temperature, MAX_TEMPERATURE))

        # Fixed command — no renderer-controlled flags
        cmd = [
            self._executable,
            "--model", model_source_path,    # private path — backend only
            "--prompt", prompt,
            "--n-predict", str(n_predict),
            "--temp", str(temp),
            "--no-display-prompt",
            "--log-disable",
        ]
        if request.seed is not None:
            cmd += ["--seed", str(int(request.seed))]

        execution_timeout = EXECUTION_TIMEOUT_SECONDS
        if profile_options is not None:
            gpu_layers = (
                0 if profile_options.compute_mode == "cpu"
                else profile_options.gpu_offload_layers
            )
            cmd += [
                "--ctx-size", str(profile_options.context_size),
                "--threads", str(profile_options.cpu_threads),
                "--batch-size", str(profile_options.batch_size),
                "--n-gpu-layers", str(gpu_layers),
            ]
            if not profile_options.memory_map_enabled:
                cmd.append("--no-mmap")
            if profile_options.memory_lock_enabled:
                cmd.append("--mlock")
            execution_timeout = float(profile_options.execution_timeout_seconds)

        start = time.monotonic()
        proc: Optional[subprocess.Popen] = None
        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.DEVNULL,
                shell=False,
                env=_sanitized_env(),
            )

            # Read with timeout and output limit
            output_chunks: list[bytes] = []
            total_bytes = 0
            output_truncated = False

            try:
                stdout_data, _ = proc.communicate(timeout=execution_timeout)
                if len(stdout_data) > MAX_OUTPUT_BYTES:
                    stdout_data = stdout_data[:MAX_OUTPUT_BYTES]
                    output_truncated = True
                output_chunks.append(stdout_data)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.communicate()
                duration_ms = (time.monotonic() - start) * 1000
                return GenerateOnceResult(
                    job_id=job_id,
                    model_id=request.model_id,
                    adapter_id=self.ADAPTER_ID,
                    text="",
                    finish_reason="timeout",
                    duration_ms=round(duration_ms, 1),
                    runtime_warnings=["Execution timed out."],
                )

            # Check cancellation
            if ctx and ctx.is_cancellation_requested():
                return GenerateOnceResult(
                    job_id=job_id,
                    model_id=request.model_id,
                    adapter_id=self.ADAPTER_ID,
                    text="",
                    finish_reason="cancelled",
                    duration_ms=round((time.monotonic() - start) * 1000, 1),
                    runtime_warnings=[],
                )

            duration_ms = (time.monotonic() - start) * 1000
            raw_text = b"".join(output_chunks).decode("utf-8", errors="replace").strip()

            finish_reason = "completed"
            warnings: list[str] = []
            if output_truncated:
                finish_reason = "maximum-tokens"
                warnings.append("Output was truncated at size limit.")
            elif proc.returncode != 0:
                finish_reason = "runtime-error"
                warnings.append(f"Process exited with code {proc.returncode}.")

            logger.info(
                '{"event": "llama_cpp_generation_complete", "finish_reason": "%s", '
                '"duration_ms": %.1f}',
                finish_reason, duration_ms,
            )

            return GenerateOnceResult(
                job_id=job_id,
                model_id=request.model_id,
                adapter_id=self.ADAPTER_ID,
                text=raw_text,
                finish_reason=finish_reason,
                duration_ms=round(duration_ms, 1),
                runtime_warnings=warnings,
            )

        except Exception as exc:
            if proc is not None:
                try:
                    proc.kill()
                    proc.communicate()
                except Exception:
                    pass
            logger.error(
                '{"event": "llama_cpp_generation_error", "error_type": "%s"}',
                type(exc).__name__,
            )
            return GenerateOnceResult(
                job_id=job_id,
                model_id=request.model_id,
                adapter_id=self.ADAPTER_ID,
                text="",
                finish_reason="runtime-error",
                duration_ms=round((time.monotonic() - start) * 1000, 1),
                runtime_warnings=[f"Execution error: {type(exc).__name__}"],
            )
        finally:
            if proc is not None and proc.poll() is None:
                try:
                    proc.kill()
                    proc.communicate()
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
        Execute bounded streaming llama.cpp inference.
        Incremental UTF-8 stdout decoding, bounded output (256 KiB),
        separate stderr handling, and child termination on cancellation.
        """
        import codecs
        import subprocess
        import time

        max_output_bytes = 256 * 1024
        if self._executable is None:
            return GenerateOnceResult(
                job_id=getattr(cancellation_context, "job_id", "stream"),
                model_id=request.model_id,
                adapter_id=self.ADAPTER_ID,
                text="",
                finish_reason="runtime-error",
                runtime_warnings=["llama.cpp not available."],
            )

        start = time.monotonic()
        timeout_s = min(
            profile_options.execution_timeout_seconds if profile_options else 120,
            600,
        )
        max_tokens = min(max(1, request.maximum_new_tokens), 2048)
        cmd = [
            self._executable,
            "-m", model_source_path,
            "-p", request.prompt,
            "-n", str(max_tokens),
            "--temp", str(request.temperature),
            "--no-display-prompt",
        ]
        if request.seed is not None:
            cmd.extend(["-s", str(request.seed)])
        if profile_options is not None:
            cmd.extend(["-c", str(profile_options.context_size), "-t", str(profile_options.cpu_threads)])

        proc = None
        decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        assembled_parts: list[str] = []
        total_bytes = 0
        output_limit_hit = False
        cancelled = False
        timed_out = False

        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                shell=False,
            )
            assert proc.stdout is not None
            while True:
                if cancellation_context and cancellation_context.is_cancellation_requested():
                    cancelled = True
                    proc.terminate()
                    break
                if (time.monotonic() - start) > timeout_s:
                    timed_out = True
                    proc.terminate()
                    break
                chunk = proc.stdout.read(256)
                if not chunk:
                    break
                remaining = max_output_bytes - total_bytes
                if remaining <= 0:
                    output_limit_hit = True
                    proc.terminate()
                    break
                if len(chunk) > remaining:
                    chunk = chunk[:remaining]
                    output_limit_hit = True
                total_bytes += len(chunk)
                text_delta = decoder.decode(chunk, final=False)
                if text_delta:
                    assembled_parts.append(text_delta)
                    on_delta(text_delta)
                if output_limit_hit:
                    proc.terminate()
                    break

            tail = decoder.decode(b"", final=True)
            if tail and not cancelled and not timed_out:
                assembled_parts.append(tail)
                on_delta(tail)

            try:
                proc.wait(timeout=3)
            except Exception:
                proc.kill()
                proc.wait(timeout=2)

            duration_ms = round((time.monotonic() - start) * 1000, 1)
            full_text = "".join(assembled_parts)
            if cancelled:
                return GenerateOnceResult(
                    job_id=getattr(cancellation_context, "job_id", "stream"),
                    model_id=request.model_id,
                    adapter_id=self.ADAPTER_ID,
                    text=full_text,
                    finish_reason="cancelled",
                    duration_ms=duration_ms,
                )
            if timed_out:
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
                    runtime_warnings=["Output stopped at 256 KiB hard limit."],
                )
            finish_reason = "completed" if proc.returncode == 0 else "runtime-error"
            return GenerateOnceResult(
                job_id=getattr(cancellation_context, "job_id", "stream"),
                model_id=request.model_id,
                adapter_id=self.ADAPTER_ID,
                text=full_text,
                finish_reason=finish_reason,
                duration_ms=duration_ms,
            )
        except Exception as exc:
            if proc is not None and proc.poll() is None:
                try:
                    proc.kill()
                    proc.wait(timeout=2)
                except Exception:
                    pass
            return GenerateOnceResult(
                job_id=getattr(cancellation_context, "job_id", "stream"),
                model_id=request.model_id,
                adapter_id=self.ADAPTER_ID,
                text="".join(assembled_parts),
                finish_reason="runtime-error",
                duration_ms=round((time.monotonic() - start) * 1000, 1),
                runtime_warnings=[f"Execution error: {type(exc).__name__}"],
            )

    def dispose(self) -> None:
        pass  # No persistent resources for llama.cpp CLI adapter

    def health(self) -> dict:
        state = "available" if self._executable else "unavailable"
        return {
            "adapter_id": self.ADAPTER_ID,
            "status": state,
            "runtime_version": self._runtime_version,
        }
