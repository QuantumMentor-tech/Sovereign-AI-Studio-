import React, { createContext, useCallback, useContext, useState } from "react";
import type { DecisionTraceRecord } from "../../shared/decision-trace-contracts.js";
import type {
  DiagnosticExportRecord,
  PerformanceSummaryResponse,
  RetentionPolicyRecord,
  SecurityAuditEventRecord,
  UpdateRetentionPolicyRequest,
} from "../../shared/observability-contracts.js";
import type { TaskHistoryItem, TaskHistoryQuery } from "../../shared/task-history-contracts.js";
import type {
  ObservabilityEventRecord,
  StateTransitionRecord,
  TraceSpanRecord,
} from "../../shared/trace-contracts.js";

export interface ActivityContextValue {
  items: TaskHistoryItem[];
  selectedTrace: TaskHistoryItem | null;
  events: ObservabilityEventRecord[];
  spans: TraceSpanRecord[];
  decisions: DecisionTraceRecord[];
  transitions: StateTransitionRecord[];
  performance: PerformanceSummaryResponse | null;
  auditEvents: SecurityAuditEventRecord[];
  retentionPolicy: RetentionPolicyRecord | null;
  exports: DiagnosticExportRecord[];
  loading: boolean;
  error: string | null;
  refreshHistory: (query?: TaskHistoryQuery) => Promise<void>;
  selectTrace: (traceId: string) => Promise<void>;
  refreshObservabilityPanels: () => Promise<void>;
  updateRetention: (req: UpdateRetentionPolicyRequest) => Promise<void>;
  runRetention: () => Promise<void>;
  exportDiagnostics: () => Promise<void>;
}

const ActivityContext = createContext<ActivityContextValue | null>(null);

export function ActivityProvider({ children }: { children: React.ReactNode }) {
  const [items, setItems] = useState<TaskHistoryItem[]>([]);
  const [selectedTrace, setSelectedTrace] = useState<TaskHistoryItem | null>(null);
  const [events, setEvents] = useState<ObservabilityEventRecord[]>([]);
  const [spans, setSpans] = useState<TraceSpanRecord[]>([]);
  const [decisions, setDecisions] = useState<DecisionTraceRecord[]>([]);
  const [transitions, setTransitions] = useState<StateTransitionRecord[]>([]);
  const [performance, setPerformance] = useState<PerformanceSummaryResponse | null>(null);
  const [auditEvents, setAuditEvents] = useState<SecurityAuditEventRecord[]>([]);
  const [retentionPolicy, setRetentionPolicy] = useState<RetentionPolicyRecord | null>(null);
  const [exports, setExports] = useState<DiagnosticExportRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const bridge = window.sovereign?.observability;

  const refreshHistory = useCallback(
    async (query?: TaskHistoryQuery) => {
      if (!bridge) return;
      setLoading(true);
      setError(null);
      const res = await bridge.listTaskHistory(query);
      setLoading(false);
      if (!res.ok || !res.data) {
        setError(res.error ?? "Failed to load task history.");
        return;
      }
      setItems(res.data.items);
    },
    [bridge]
  );

  const selectTrace = useCallback(
    async (traceId: string) => {
      if (!bridge) return;
      setLoading(true);
      setError(null);
      const [traceRes, evRes, spanRes, decRes, trRes] = await Promise.all([
        bridge.getTrace(traceId),
        bridge.listEvents(traceId),
        bridge.listSpans(traceId),
        bridge.listDecisions(traceId),
        bridge.listTransitions(traceId),
      ]);
      setLoading(false);
      if (!traceRes.ok || !traceRes.data) {
        setError(traceRes.error ?? "Failed to load trace.");
        return;
      }
      setSelectedTrace(traceRes.data.trace);
      if (evRes.ok && evRes.data) setEvents(evRes.data.events);
      if (spanRes.ok && spanRes.data) setSpans(spanRes.data.spans);
      if (decRes.ok && decRes.data) setDecisions(decRes.data.decisions);
      if (trRes.ok && trRes.data) setTransitions(trRes.data.transitions);
    },
    [bridge]
  );

  const refreshObservabilityPanels = useCallback(async () => {
    if (!bridge) return;
    const [perfRes, auditRes, retRes, expRes] = await Promise.all([
      bridge.getPerformanceSummary(),
      bridge.listAuditEvents(),
      bridge.getRetentionPolicy(),
      bridge.listDiagnosticExports(),
    ]);
    if (perfRes.ok && perfRes.data) setPerformance(perfRes.data);
    if (auditRes.ok && auditRes.data) setAuditEvents(auditRes.data.audit_events);
    if (retRes.ok && retRes.data) setRetentionPolicy(retRes.data.retention_policy);
    if (expRes.ok && expRes.data) setExports(expRes.data.exports);
  }, [bridge]);

  const updateRetention = useCallback(
    async (req: UpdateRetentionPolicyRequest) => {
      if (!bridge) return;
      const res = await bridge.updateRetentionPolicy(req);
      if (!res.ok || !res.data) {
        setError(res.error ?? "Failed to update retention policy.");
        return;
      }
      setRetentionPolicy(res.data.retention_policy);
    },
    [bridge]
  );

  const runRetention = useCallback(async () => {
    if (!bridge) return;
    const res = await bridge.runRetention();
    if (!res.ok) {
      setError(res.error ?? "Retention pruning failed.");
      return;
    }
    await refreshHistory();
    await refreshObservabilityPanels();
  }, [bridge, refreshHistory, refreshObservabilityPanels]);

  const exportDiagnostics = useCallback(async () => {
    if (!bridge) return;
    const res = await bridge.exportDiagnostics({ limit: 50 });
    if (!res.ok) {
      setError(res.error ?? "Diagnostic export failed.");
      return;
    }
    await refreshObservabilityPanels();
  }, [bridge, refreshObservabilityPanels]);

  return (
    <ActivityContext.Provider
      value={{
        items,
        selectedTrace,
        events,
        spans,
        decisions,
        transitions,
        performance,
        auditEvents,
        retentionPolicy,
        exports,
        loading,
        error,
        refreshHistory,
        selectTrace,
        refreshObservabilityPanels,
        updateRetention,
        runRetention,
        exportDiagnostics,
      }}
    >
      {children}
    </ActivityContext.Provider>
  );
}

export function useActivity(): ActivityContextValue {
  const ctx = useContext(ActivityContext);
  if (!ctx) throw new Error("useActivity must be used inside ActivityProvider.");
  return ctx;
}
