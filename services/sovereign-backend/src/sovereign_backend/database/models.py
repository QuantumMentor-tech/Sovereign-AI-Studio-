"""
Database domain models (Python dataclasses) — Step 25.
Migration records and metadata only. No domain tables.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Literal

__all__ = ["MigrationRecord", "MetadataRecord", "DatabaseStatus"]

DatabaseStatus = Literal[
    "not-configured",
    "initializing",
    "ready",
    "migration-required",
    "schema-too-new",
    "checksum-mismatch",
    "integrity-failed",
    "unavailable",
]


@dataclass(frozen=True)
class MigrationRecord:
    version: int
    name: str
    checksum: str
    applied_at: str
    application_version: str


@dataclass(frozen=True)
class MetadataRecord:
    key: str
    value: str
    updated_at: str
