"""
Unified ObservabilityService facade for Step 50.
"""
from __future__ import annotations

from pathlib import Path

from sovereign_backend.observability.audit import SecurityAuditRecorder
from sovereign_backend.observability.decision_tracing import DecisionTraceService
from sovereign_backend.observability.diagnostic_export import DiagnosticExportService
from sovereign_backend.observability.performance import PerformanceMetricsService
from sovereign_backend.observability.repository import ObservabilityRepository
from sovereign_backend.observability.retention import RetentionService
from sovereign_backend.observability.span_service import SpanService
from sovereign_backend.observability.state_transitions import StateTransitionRecorder
from sovereign_backend.observability.trace_recorder import TraceRecorder


class ObservabilityService:
    def __init__(self, db_path: str | Path) -> None:
        self.repo = ObservabilityRepository(db_path)
        self.traces = TraceRecorder(self.repo)
        self.spans = SpanService(self.repo)
        self.decisions = DecisionTraceService(self.repo)
        self.transitions = StateTransitionRecorder(self.repo)
        self.performance = PerformanceMetricsService(self.repo)
        self.audit = SecurityAuditRecorder(self.repo)
        self.retention = RetentionService(self.repo)
        self.diagnostics = DiagnosticExportService(self.repo)
