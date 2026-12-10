"""
OpenAI External LLM Provider package — Step 39.
"""
from sovereign_backend.providers.openai.adapter import OpenAIProviderAdapter
from sovereign_backend.providers.openai.transport import OPENAI_API_VERSION, OPENAI_OFFICIAL_ORIGIN, OpenAITransport

__all__ = [
    "OPENAI_API_VERSION",
    "OPENAI_OFFICIAL_ORIGIN",
    "OpenAIProviderAdapter",
    "OpenAITransport",
]
