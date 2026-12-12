"""
Approved execution target adapters for Step 49.
"""
from sovereign_backend.execution.executors.deterministic import DeterministicExecutor
from sovereign_backend.execution.executors.external_provider import ExternalProviderExecutor
from sovereign_backend.execution.executors.local_model import LocalModelExecutor

__all__ = [
    "DeterministicExecutor",
    "ExternalProviderExecutor",
    "LocalModelExecutor",
]
