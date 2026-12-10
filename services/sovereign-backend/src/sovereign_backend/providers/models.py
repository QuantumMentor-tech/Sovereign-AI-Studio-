"""
Unified External LLM Provider domain models and error taxonomy — Step 38.
Never stores or logs credentials, prompts, or generated responses.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal, Optional

__all__ = [
    "PROVIDER_AVAILABILITY_STATES",
    "PROVIDER_ERROR_CATEGORIES",
    "RETRYABLE_ERROR_CATEGORIES",
    "ProviderAvailabilityState",
    "ProviderErrorCategory",
    "ProviderMessageRole",
    "ProviderContentType",
    "ProviderResponseFormat",
    "ContentSafetyOutcome",
    "ProviderStreamEventType",
    "ProviderCapabilities",
    "NormalizedProviderModel",
    "ProviderMessage",
    "ProviderGenerateRequest",
    "NormalizedUsage",
    "ProviderContentSafety",
    "ProviderGenerateResponse",
    "ProviderStreamEvent",
    "ProviderProbeResult",
    "ProviderRecord",
    "ProviderUsageRecord",
    "ProviderError",
]

PROVIDER_AVAILABILITY_STATES: tuple[str, ...] = (
    "not-configured",
    "available",
    "unavailable",
    "degraded",
    "rate-limited",
    "unknown",
)

PROVIDER_ERROR_CATEGORIES: tuple[str, ...] = (
    "provider-authentication-failed",
    "provider-permission-denied",
    "provider-model-not-found",
    "provider-rate-limited",
    "provider-quota-exhausted",
    "provider-content-blocked",
    "provider-invalid-request",
    "provider-timeout",
    "provider-unavailable",
    "provider-protocol-error",
    "provider-response-too-large",
    "provider-stream-interrupted",
    "provider-internal-error",
)

RETRYABLE_ERROR_CATEGORIES: frozenset[str] = frozenset({
    "provider-rate-limited",
    "provider-unavailable",
    "provider-timeout",
})

ProviderAvailabilityState = Literal[
    "not-configured",
    "available",
    "unavailable",
    "degraded",
    "rate-limited",
    "unknown",
]

ProviderErrorCategory = Literal[
    "provider-authentication-failed",
    "provider-permission-denied",
    "provider-model-not-found",
    "provider-rate-limited",
    "provider-quota-exhausted",
    "provider-content-blocked",
    "provider-invalid-request",
    "provider-timeout",
    "provider-unavailable",
    "provider-protocol-error",
    "provider-response-too-large",
    "provider-stream-interrupted",
    "provider-internal-error",
]

ProviderMessageRole = Literal["system", "user", "assistant"]
ProviderContentType = Literal["text"]
ProviderResponseFormat = Literal["text", "json-object"]
ContentSafetyOutcome = Literal[
    "ok",
    "content-blocked",
    "content-filtered",
    "no-content",
    "provider-refusal",
]
ProviderStreamEventType = Literal[
    "started",
    "delta",
    "usage",
    "completed",
    "failed",
    "cancelled",
]


@dataclass(frozen=True)
class ProviderCapabilities:
    text_generation: bool = True
    streaming_text_generation: bool = True
    model_discovery: bool = True
    system_instructions: bool = True
    usage_metadata: bool = True
    json_output_when_supported: bool = False
    disabled_capabilities: tuple[str, ...] = (
        "image_generation",
        "audio_generation",
        "video_generation",
        "file_upload",
        "grounding",
        "code_execution",
        "function_calling",
        "tool_calling",
        "embedding",
    )


@dataclass(frozen=True)
class NormalizedProviderModel:
    provider_id: str
    provider_model_id: str
    display_name: str
    description: Optional[str] = None
    input_token_limit: Optional[int] = None
    output_token_limit: Optional[int] = None
    supported_generation_modes: tuple[str, ...] = ("text",)
    streaming_supported: Optional[bool] = None
    system_instruction_supported: Optional[bool] = None
    json_output_supported: Optional[bool] = None
    status: str = "active"
    catalog_revision: int = 1
    discovered_at: Optional[str] = None


@dataclass(frozen=True)
class ProviderMessage:
    role: ProviderMessageRole
    content: str
    content_type: ProviderContentType = "text"


@dataclass(frozen=True)
class ProviderGenerateRequest:
    provider_id: str
    model_id: str
    messages: tuple[ProviderMessage, ...]
    system_instruction: Optional[str] = None
    maximum_output_tokens: Optional[int] = 1024
    temperature: Optional[float] = None
    top_p: Optional[float] = None
    top_k: Optional[int] = None
    stop_sequences: tuple[str, ...] = ()
    response_format: ProviderResponseFormat = "text"
    seed: Optional[int] = None
    explicit_user_confirmed: bool = False
    request_id: Optional[str] = None


@dataclass(frozen=True)
class NormalizedUsage:
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    cached_input_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    provider_reported: bool = False
    extra: dict[str, int | float | str | bool] = field(default_factory=dict)


@dataclass(frozen=True)
class ProviderContentSafety:
    outcome: ContentSafetyOutcome = "ok"
    category: Optional[str] = None
    message: Optional[str] = None
    provider_request_id: Optional[str] = None
    retryable: bool = False


@dataclass(frozen=True)
class ProviderGenerateResponse:
    provider_id: str
    model_id: str
    text: str
    finish_reason: str
    usage: NormalizedUsage
    content_safety: ProviderContentSafety = field(default_factory=ProviderContentSafety)
    provider_request_id: Optional[str] = None
    duration_ms: Optional[int] = None
    compatibility_warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class ProviderStreamEvent:
    event_type: ProviderStreamEventType
    sequence: int
    text_delta: Optional[str] = None
    usage: Optional[NormalizedUsage] = None
    error_category: Optional[ProviderErrorCategory] = None
    safe_message: Optional[str] = None
    finish_reason: Optional[str] = None
    provider_request_id: Optional[str] = None


@dataclass(frozen=True)
class ProviderProbeResult:
    provider_id: str
    availability_state: ProviderAvailabilityState
    api_surface_version: Optional[str] = None
    error_category: Optional[ProviderErrorCategory] = None
    safe_message: Optional[str] = None
    probed_at: str = ""


@dataclass(frozen=True)
class ProviderRecord:
    provider_id: str
    display_name: str
    enabled: bool
    availability_state: ProviderAvailabilityState
    credential_configured: bool
    api_surface_version: Optional[str]
    last_probe_at: Optional[str]
    last_probe_error_code: Optional[str]
    capabilities: ProviderCapabilities
    revision: int
    created_at: str
    updated_at: str


@dataclass(frozen=True)
class ProviderUsageRecord:
    usage_id: str
    provider_id: str
    provider_model_id: str
    request_id: str
    input_tokens: Optional[int]
    output_tokens: Optional[int]
    cached_input_tokens: Optional[int]
    total_tokens: Optional[int]
    provider_reported: bool
    status: str
    error_category: Optional[str]
    duration_ms: Optional[int]
    created_at: str


class ProviderError(Exception):
    """Sanitized provider exception. Never holds raw credentials or raw provider bodies."""

    def __init__(
        self,
        category: ProviderErrorCategory,
        safe_message: str,
        *,
        retryable: Optional[bool] = None,
        retry_after_seconds: Optional[float] = None,
        provider_request_id: Optional[str] = None,
    ) -> None:
        super().__init__(safe_message)
        self.category: ProviderErrorCategory = category
        self.safe_message: str = safe_message
        self.retryable: bool = (
            retryable if retryable is not None else (category in RETRYABLE_ERROR_CATEGORIES)
        )
        self.retry_after_seconds: Optional[float] = retry_after_seconds
        self.provider_request_id: Optional[str] = provider_request_id
