"""
Runtime error codes — Step 33.
"""
from typing import Final

__all__ = [
    "ERR_RUNTIME_ADAPTER_NOT_FOUND", "ERR_RUNTIME_NOT_INSTALLED",
    "ERR_RUNTIME_INCOMPATIBLE", "ERR_RUNTIME_BUSY", "ERR_RUNTIME_TIMEOUT",
    "ERR_RUNTIME_CANCELLED", "ERR_RUNTIME_OUTPUT_LIMIT",
    "ERR_RUNTIME_MODEL_NOT_FOUND", "ERR_RUNTIME_SOURCE_MISSING",
    "ERR_RUNTIME_REQUEST_INVALID", "ERR_RUNTIME_EXECUTION_FAILED",
    "ERR_RUNTIME_NO_CAPACITY",
]

ERR_RUNTIME_ADAPTER_NOT_FOUND: Final = "runtime_adapter_not_found"
ERR_RUNTIME_NOT_INSTALLED: Final = "runtime_not_installed"
ERR_RUNTIME_INCOMPATIBLE: Final = "runtime_incompatible"
ERR_RUNTIME_BUSY: Final = "runtime_busy"
ERR_RUNTIME_TIMEOUT: Final = "runtime_timeout"
ERR_RUNTIME_CANCELLED: Final = "runtime_cancelled"
ERR_RUNTIME_OUTPUT_LIMIT: Final = "runtime_output_limit_exceeded"
ERR_RUNTIME_MODEL_NOT_FOUND: Final = "runtime_model_not_found"
ERR_RUNTIME_SOURCE_MISSING: Final = "runtime_model_source_missing"
ERR_RUNTIME_REQUEST_INVALID: Final = "runtime_request_invalid"
ERR_RUNTIME_EXECUTION_FAILED: Final = "runtime_execution_failed"
ERR_RUNTIME_NO_CAPACITY: Final = "runtime_no_capacity"
