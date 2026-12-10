"""
DeepSeek External LLM Provider package — Step 42.
"""
from sovereign_backend.providers.deepseek.adapter import DeepSeekProviderAdapter
from sovereign_backend.providers.deepseek.transport import (
    DEEPSEEK_API_VERSION,
    DEEPSEEK_OFFICIAL_ORIGIN,
    DeepSeekTransport,
)

__all__ = [
    "DEEPSEEK_API_VERSION",
    "DEEPSEEK_OFFICIAL_ORIGIN",
    "DeepSeekProviderAdapter",
    "DeepSeekTransport",
]
