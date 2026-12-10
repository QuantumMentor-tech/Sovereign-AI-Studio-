"""
Anthropic External LLM Provider package — Step 40.
"""
from sovereign_backend.providers.anthropic.adapter import AnthropicProviderAdapter
from sovereign_backend.providers.anthropic.transport import (
    ANTHROPIC_API_VERSION,
    ANTHROPIC_OFFICIAL_ORIGIN,
    AnthropicTransport,
)

__all__ = [
    "ANTHROPIC_API_VERSION",
    "ANTHROPIC_OFFICIAL_ORIGIN",
    "AnthropicProviderAdapter",
    "AnthropicTransport",
]
