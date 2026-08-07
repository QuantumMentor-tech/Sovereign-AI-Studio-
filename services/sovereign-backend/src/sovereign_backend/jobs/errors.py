"""
Job-system error codes and safe messages.
No handler names, no traceback, no file paths.
"""
from typing import Final

ERR_TASK_NOT_FOUND: Final[str] = "task_not_found"
ERR_TASK_VERSION_NOT_SUPPORTED: Final[str] = "task_version_not_supported"
ERR_TASK_DISABLED: Final[str] = "task_disabled"
ERR_TASK_PARAMETERS_INVALID: Final[str] = "task_parameters_invalid"
ERR_JOB_QUEUE_FULL: Final[str] = "job_queue_full"
ERR_JOB_NOT_FOUND: Final[str] = "job_not_found"
ERR_IDEMPOTENCY_CONFLICT: Final[str] = "idempotency_conflict"
ERR_JOB_EXECUTION_FAILED: Final[str] = "job_execution_failed"
ERR_JOB_TIMED_OUT: Final[str] = "job_timed_out"
ERR_JOB_RESULT_INVALID: Final[str] = "job_result_invalid"
ERR_JOB_RESULT_TOO_LARGE: Final[str] = "job_result_too_large"
ERR_JOB_PARAMETERS_TOO_LARGE: Final[str] = "job_parameters_too_large"
ERR_SERVICE_SHUTTING_DOWN: Final[str] = "service_shutting_down"
ERR_INTERNAL_JOB_ERROR: Final[str] = "internal_job_error"
ERR_JOB_CANCELLED: Final[str] = "job_cancelled"
ERR_CANCELLATION_INVALID_STATE: Final[str] = "cancellation_invalid_state"

_SAFE_MESSAGES: dict[str, str] = {
    ERR_TASK_NOT_FOUND:            "The requested task type was not found.",
    ERR_TASK_VERSION_NOT_SUPPORTED:"The requested task version is not supported.",
    ERR_TASK_DISABLED:             "The requested task is currently disabled.",
    ERR_TASK_PARAMETERS_INVALID:   "The task parameters are invalid.",
    ERR_JOB_QUEUE_FULL:            "The job queue is full. Please try again later.",
    ERR_JOB_NOT_FOUND:             "The requested job was not found.",
    ERR_IDEMPOTENCY_CONFLICT:      "The request ID was used with different task or parameters.",
    ERR_JOB_EXECUTION_FAILED:      "The job encountered an error during execution.",
    ERR_JOB_TIMED_OUT:             "The job exceeded its allowed execution time.",
    ERR_JOB_RESULT_INVALID:        "The job result failed validation.",
    ERR_JOB_RESULT_TOO_LARGE:      "The job result exceeded the allowed size limit.",
    ERR_JOB_PARAMETERS_TOO_LARGE:  "The job parameters exceeded the allowed size limit.",
    ERR_SERVICE_SHUTTING_DOWN:     "The service is shutting down. Please try again later.",
    ERR_INTERNAL_JOB_ERROR:        "An internal job system error occurred.",
    ERR_JOB_CANCELLED:             "The job was cancelled.",
    ERR_CANCELLATION_INVALID_STATE:"The job cannot be cancelled in its current state.",
}


def get_job_safe_message(code: str) -> str:
    return _SAFE_MESSAGES.get(code, "An unexpected job system error occurred.")
