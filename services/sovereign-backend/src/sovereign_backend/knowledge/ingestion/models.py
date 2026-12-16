"""
Ingestion pipeline models for Step 61.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ParsedTable:
    title: str
    headers: list[str]
    rows: list[list[str]]
    has_formula_flags: list[bool] = field(default_factory=list)
    locator: dict[str, Any] = field(default_factory=dict)


@dataclass
class ParsedDocument:
    title: str
    format: str
    author: str | None = None
    language: str | None = None
    page_count: int = 0
    worksheet_count: int = 0
    blocks: list[dict[str, Any]] = field(default_factory=list)
    tables: list[ParsedTable] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
