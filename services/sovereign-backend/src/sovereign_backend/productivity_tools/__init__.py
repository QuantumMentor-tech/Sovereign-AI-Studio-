"""
Step 56: Document, Spreadsheet, Email, and Structured-Data Tools package.
"""
from sovereign_backend.productivity_tools.format_detection import FormatMismatchError, detect_format
from sovereign_backend.productivity_tools.format_registry import get_format_capability, list_format_capabilities
from sovereign_backend.productivity_tools.models import FORMAT_CAPABILITY_STATES, FormatCapabilityRecord, FormatDetectionResult
from sovereign_backend.productivity_tools.security_policy import ActiveContentBlockedError, assert_safe_xml_bytes, assert_safe_zip_package
from sovereign_backend.productivity_tools.service import ProductivityToolsService

__all__ = [
    "ActiveContentBlockedError",
    "FORMAT_CAPABILITY_STATES",
    "FormatCapabilityRecord",
    "FormatDetectionResult",
    "FormatMismatchError",
    "ProductivityToolsService",
    "assert_safe_xml_bytes",
    "assert_safe_zip_package",
    "detect_format",
    "get_format_capability",
    "list_format_capabilities",
]
