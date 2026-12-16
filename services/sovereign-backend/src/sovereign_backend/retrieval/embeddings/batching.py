"""
Bounded batching for local embedding generation in Step 62.
"""
from __future__ import annotations

from typing import Iterator, TypeVar

T = TypeVar("T")


def iter_batches(items: list[T], batch_size: int) -> Iterator[list[T]]:
    size = max(1, int(batch_size))
    for i in range(0, len(items), size):
        yield items[i : i + size]
