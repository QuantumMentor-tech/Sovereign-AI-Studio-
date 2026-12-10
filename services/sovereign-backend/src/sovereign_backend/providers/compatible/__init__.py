"""
OpenAI-Compatible External LLM Provider package — Step 42.
"""
from sovereign_backend.providers.compatible.adapter import CompatibleProviderAdapter
from sovereign_backend.providers.compatible.dns_policy import resolve_and_validate_host, validate_resolved_ip
from sovereign_backend.providers.compatible.models import (
    ALLOWED_REQUEST_FIELDS,
    COMPATIBLE_FIXED_PATHS,
    CompatibleModelAllowlistEntry,
    CompatibleProviderRecord,
)
from sovereign_backend.providers.compatible.network_guard import CompatibleNetworkGuard
from sovereign_backend.providers.compatible.repository import CompatibleProviderRepository
from sovereign_backend.providers.compatible.service import CompatibleProviderService
from sovereign_backend.providers.compatible.transport import CompatibleTransport
from sovereign_backend.providers.compatible.url_policy import validate_compatible_base_url

__all__ = [
    "ALLOWED_REQUEST_FIELDS",
    "COMPATIBLE_FIXED_PATHS",
    "CompatibleModelAllowlistEntry",
    "CompatibleNetworkGuard",
    "CompatibleProviderAdapter",
    "CompatibleProviderRecord",
    "CompatibleProviderRepository",
    "CompatibleProviderService",
    "CompatibleTransport",
    "resolve_and_validate_host",
    "validate_compatible_base_url",
    "validate_resolved_ip",
]
