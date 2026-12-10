"""
Google Gemini External LLM Provider package — Step 41.
"""
from sovereign_backend.providers.gemini.adapter import GoogleGeminiProviderAdapter
from sovereign_backend.providers.gemini.models import (
    GEMINI_API_SURFACE,
    GEMINI_API_VERSION,
    GEMINI_DISPLAY_NAME,
    GEMINI_PROVIDER_ID,
)
from sovereign_backend.providers.gemini.transport import GEMINI_OFFICIAL_ORIGIN, GeminiTransport

__all__ = [
    "GEMINI_API_SURFACE",
    "GEMINI_API_VERSION",
    "GEMINI_DISPLAY_NAME",
    "GEMINI_OFFICIAL_ORIGIN",
    "GEMINI_PROVIDER_ID",
    "GeminiTransport",
    "GoogleGeminiProviderAdapter",
]
