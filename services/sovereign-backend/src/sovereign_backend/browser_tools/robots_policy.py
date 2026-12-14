"""
Robots.txt evaluation and brief metadata cache for Step 55.
"""
from __future__ import annotations

import time
from urllib.robotparser import RobotFileParser

from sovereign_backend.browser_tools.request_headers import SOVEREIGN_USER_AGENT


class RobotsPolicyService:
    def __init__(self, ttl_seconds: float = 300.0) -> None:
        self._ttl = ttl_seconds
        self._cache: dict[str, tuple[float, RobotFileParser | None]] = {}

    def evaluate_from_text(self, *, origin: str, target_url: str, robots_text: str | None) -> tuple[str, float | None]:
        """
        Parses robots.txt content and returns (robots_state, crawl_delay_seconds).
        robots_state in {'allowed', 'disallowed', 'unavailable'}.
        """
        if robots_text is None:
            self._cache[origin] = (time.monotonic(), None)
            return "unavailable", None

        rp = RobotFileParser()
        rp.parse(robots_text.splitlines())
        self._cache[origin] = (time.monotonic(), rp)
        allowed = rp.can_fetch(SOVEREIGN_USER_AGENT, target_url)
        delay = rp.crawl_delay(SOVEREIGN_USER_AGENT)
        crawl_delay = float(delay) if delay is not None else None
        return ("allowed" if allowed else "disallowed"), crawl_delay

    def check_cached(self, *, origin: str, target_url: str) -> str | None:
        entry = self._cache.get(origin)
        if entry is None:
            return None
        ts, rp = entry
        if (time.monotonic() - ts) > self._ttl:
            return None
        if rp is None:
            return "unavailable"
        return "allowed" if rp.can_fetch(SOVEREIGN_USER_AGENT, target_url) else "disallowed"
