"""
Step 61: Local Document Ingestion and Knowledge Collections package.
"""
from sovereign_backend.knowledge.collections import CollectionOwnershipError
from sovereign_backend.knowledge.models import (
    COLLECTION_SCOPES,
    COLLECTION_STATES,
    DUPLICATE_STATES,
    INGESTION_JOB_STATES,
    KNOWLEDGE_POLICY_VERSION,
    MAX_SECTION_BYTES,
    MAX_SOURCE_BYTES,
    NORMALIZATION_VERSION,
    PROHIBITED_SOURCE_TYPES,
    SECTION_TYPES,
    SOURCE_STATES,
    SOURCE_TYPES,
    SUPPORTED_FORMATS,
)
from sovereign_backend.knowledge.service import KnowledgeService
from sovereign_backend.knowledge.source_validation import SourceValidationError

__all__ = [
    "COLLECTION_SCOPES",
    "COLLECTION_STATES",
    "CollectionOwnershipError",
    "DUPLICATE_STATES",
    "INGESTION_JOB_STATES",
    "KNOWLEDGE_POLICY_VERSION",
    "KnowledgeService",
    "MAX_SECTION_BYTES",
    "MAX_SOURCE_BYTES",
    "NORMALIZATION_VERSION",
    "PROHIBITED_SOURCE_TYPES",
    "SECTION_TYPES",
    "SOURCE_STATES",
    "SOURCE_TYPES",
    "SUPPORTED_FORMATS",
    "SourceValidationError",
]
