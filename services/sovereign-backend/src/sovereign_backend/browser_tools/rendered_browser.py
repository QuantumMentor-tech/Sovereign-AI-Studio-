"""
Optional JavaScript-rendered browser adapter boundary for Step 55.
Unavailable by default unless a verified isolated engine is explicitly configured.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


class RenderedBrowserUnavailableError(RuntimeError):
    """Raised when rendered-browser mode is requested without a verified isolated adapter."""


@dataclass(frozen=True)
class RenderedBrowserCapability:
    available: bool
    reason: str
    isolated_profile: bool = False
    downloads_disabled: bool = True
    persistent_cookies_disabled: bool = True
    subresource_interception: bool = False

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "available": self.available,
            "reason": self.reason,
            "isolated_profile": self.isolated_profile,
            "downloads_disabled": self.downloads_disabled,
            "persistent_cookies_disabled": self.persistent_cookies_disabled,
            "subresource_interception": self.subresource_interception,
        }


class RenderedBrowserAdapter:
    def probe(self) -> RenderedBrowserCapability:
        return RenderedBrowserCapability(
            available=False,
            reason="No verified isolated browser-automation engine is installed; static-fetch is active.",
        )

    async def fetch_rendered(self, url: str) -> Any:
        raise RenderedBrowserUnavailableError(
            "Rendered browser mode is unavailable; no verified isolated engine is installed."
        )
