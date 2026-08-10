"""
Model discovery Pydantic models — Step 32.
No private paths in any response model.
"""
from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel

__all__ = [
    "DiscoverySourceKind", "ModelPackageKind", "CandidateState",
    "MetadataConfidence", "RuntimeCompatibilityHint",
    "DiscoveryStartRequest", "DiscoveryRunSummary",
    "DiscoveryCandidateSummary", "CandidateRegistrationRequest",
    "DiscoveryMetadataResponse", "DiscoverySourceToken",
]

DiscoverySourceKind = Literal["single-file", "directory"]
ModelPackageKind = Literal[
    "gguf", "safetensors-package", "transformers-package",
    "pytorch-checkpoint", "onnx-model", "unknown-model",
]
CandidateState = Literal["detected", "registered", "ignored", "invalid", "missing"]
MetadataConfidence = Literal["verified", "reported", "inferred", "unknown"]
RuntimeCompatibilityHint = Literal["llama-cpp", "transformers", "pytorch", "onnx-runtime", "unknown"]
DiscoveryRunStatus = Literal["queued", "running", "succeeded", "failed", "cancelled", "partial"]


class DiscoverySourceToken(BaseModel):
    """Safe source token returned after dialog. No path."""
    model_config = {"frozen": True}
    selection_token: str
    safe_name: str
    source_kind: DiscoverySourceKind
    expires_at: str


class DiscoveryStartRequest(BaseModel):
    """Start a discovery run. selection_token from Electron main only."""
    selection_token: str
    project_id: str
    workspace_id: Optional[str] = None


class DiscoveryRunSummary(BaseModel):
    """Safe discovery run summary — no private source path."""
    model_config = {"frozen": True}
    discovery_run_id: str
    project_id: str
    workspace_id: Optional[str] = None
    source_kind: DiscoverySourceKind
    safe_source_name: str
    status: DiscoveryRunStatus
    visited_entry_count: int
    candidate_count: int
    warning_count: int
    started_at: str
    completed_at: Optional[str] = None
    created_by_job_id: Optional[str] = None
    failure_code: Optional[str] = None


class DiscoveryCandidateSummary(BaseModel):
    """Safe candidate summary — no private source path."""
    model_config = {"frozen": True}
    candidate_id: str
    discovery_run_id: str
    package_kind: ModelPackageKind
    source_kind: DiscoverySourceKind
    safe_name: str
    format_label: Optional[str] = None
    architecture_hint: Optional[str] = None
    quantization_hint: Optional[str] = None
    context_length: Optional[int] = None
    parameter_count: Optional[int] = None
    size_bytes: Optional[int] = None
    shard_count: Optional[int] = None
    runtime_compatibility: Optional[list[str]] = None
    metadata_confidence: MetadataConfidence = "unknown"
    candidate_state: CandidateState = "detected"
    registered_model_id: Optional[str] = None
    warnings: list[str] = []


class CandidateRegistrationRequest(BaseModel):
    """Request to register a candidate as a model. No path from renderer."""
    project_id: str
    workspace_id: Optional[str] = None
    display_name: Optional[str] = None


class DiscoveryMetadataResponse(BaseModel):
    """Safe model metadata — no raw model headers."""
    model_config = {"frozen": True}
    model_id: str
    architecture_hint: Optional[str] = None
    model_family_hint: Optional[str] = None
    quantization_hint: Optional[str] = None
    context_length: Optional[int] = None
    parameter_count: Optional[int] = None
    tensor_count: Optional[int] = None
    tokenizer_type: Optional[str] = None
    runtime_compatibility: list[str] = []
    metadata_confidence: MetadataConfidence = "unknown"
