import React, { useCallback, useEffect, useState } from 'react';
import type { EvaluationSuite } from '../../shared/evaluation-contracts.js';
import type { EvaluationFinding } from '../../shared/evaluation-finding-contracts.js';
import type {
  ModelComparisonRecord,
  RegressionGateRecord,
  RoutingMatrixSummary,
} from '../../shared/evaluation-metric-contracts.js';
import type { EvaluationRun } from '../../shared/evaluation-run-contracts.js';
import type { MvpReadinessAssessment } from '../../shared/mvp-readiness-contracts.js';

type TabId = 'overview' | 'routing' | 'capabilities' | 'gates' | 'findings' | 'comparisons';

interface BridgeResp<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export const EvaluationCenterPanel: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabId>('overview');
  const [suites, setSuites] = useState<EvaluationSuite[]>([]);
  const [runs, setRuns] = useState<EvaluationRun[]>([]);
  const [gates, setGates] = useState<RegressionGateRecord[]>([]);
  const [findings, setFindings] = useState<EvaluationFinding[]>([]);
  const [comparisons, setComparisons] = useState<ModelComparisonRecord[]>([]);
  const [routingMatrix, setRoutingMatrix] = useState<RoutingMatrixSummary | null>(null);
  const [capabilityRows, setCapabilityRows] = useState<Array<Record<string, string>>>([]);
  const [mvpReadiness, setMvpReadiness] = useState<MvpReadinessAssessment | null>(null);
  const [statusMessage, setStatusMessage] = useState<string>('');
  const [busy, setBusy] = useState<boolean>(false);

  const loadAll = useCallback(async () => {
    const api = window.sovereign?.evaluation;
    if (!api) return;
    setBusy(true);
    try {
      const [sRes, rRes, gRes, fRes, cRes, capRes, mvpRes] = (await Promise.all([
        api.listSuites(),
        api.listRuns(),
        api.listGates(),
        api.listFindings(),
        api.listComparisons(),
        api.getCapabilityMatrix(),
        api.getMvpReadiness(),
      ])) as [
        BridgeResp<{ suites: EvaluationSuite[] }>,
        BridgeResp<{ runs: EvaluationRun[] }>,
        BridgeResp<{ gates: RegressionGateRecord[] }>,
        BridgeResp<{ findings: EvaluationFinding[] }>,
        BridgeResp<{ comparisons: ModelComparisonRecord[] }>,
        BridgeResp<{ rows: Array<Record<string, string>> }>,
        BridgeResp<MvpReadinessAssessment>
      ];

      if (sRes?.ok && sRes.data) setSuites(sRes.data.suites ?? []);
      if (rRes?.ok && rRes.data) {
        const list = rRes.data.runs ?? [];
        setRuns(list);
        if (list[0]) {
          const rm = (await api.getRoutingMatrix(list[0].run_id)) as BridgeResp<RoutingMatrixSummary>;
          if (rm?.ok && rm.data) setRoutingMatrix(rm.data);
        }
      }
      if (gRes?.ok && gRes.data) setGates(gRes.data.gates ?? []);
      if (fRes?.ok && fRes.data) setFindings(fRes.data.findings ?? []);
      if (cRes?.ok && cRes.data) setComparisons(cRes.data.comparisons ?? []);
      if (capRes?.ok && capRes.data) setCapabilityRows(capRes.data.rows ?? []);
      if (mvpRes?.ok && mvpRes.data) setMvpReadiness(mvpRes.data);
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const handleRunSuite = async () => {
    const api = window.sovereign?.evaluation;
    if (!api || suites.length === 0) return;
    setBusy(true);
    setStatusMessage('Running specialist evaluation suite...');
    try {
      const res = (await api.startRun({ suite_id: suites[0].suite_id, include_holdout: true })) as BridgeResp<EvaluationRun>;
      if (res?.ok && res.data) {
        setStatusMessage(`Run ${res.data.run_id} finished: ${res.data.state}`);
        await api.assessMvp({ run_id: res.data.run_id });
        await loadAll();
      } else {
        setStatusMessage(res?.error ?? 'Failed to run evaluation.');
      }
    } finally {
      setBusy(false);
    }
  };

  const tabs: Array<{ id: TabId; label: string }> = [
    { id: 'overview', label: 'MVP Readiness' },
    { id: 'routing', label: 'Routing Matrix' },
    { id: 'capabilities', label: 'Capabilities' },
    { id: 'gates', label: 'Regression Gates' },
    { id: 'findings', label: 'Findings & Waivers' },
    { id: 'comparisons', label: 'Model Comparisons' },
  ];

  return (
    <section
      aria-label="Specialist Evaluation Center"
      className="flex flex-col gap-4 p-4 text-slate-100 bg-slate-950 min-h-0 overflow-y-auto"
    >
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-3">
        <div>
          <h2 className="text-lg font-semibold text-white">
            Specialist Evaluation &amp; MVP Readiness
          </h2>
          <p className="text-xs text-slate-400">
            All 6 MVP specialists evaluated locally. No auto-promotion, no production mutation.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={busy || suites.length === 0}
            onClick={() => void handleRunSuite()}
            className="px-3 py-1.5 rounded bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-xs font-medium text-white focus:outline-none focus:ring-2 focus:ring-indigo-400"
          >
            Run MVP Evaluation
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={() => void loadAll()}
            className="px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-100 focus:outline-none focus:ring-2 focus:ring-slate-400"
          >
            Refresh
          </button>
        </div>
      </header>

      {statusMessage && (
        <div role="status" className="text-xs text-indigo-300 bg-slate-900 border border-slate-800 rounded px-3 py-2">
          {statusMessage}
        </div>
      )}

      <nav aria-label="Evaluation sections" className="flex flex-wrap gap-2">
        {tabs.map((t) => (
          <button
            key={t.id}
            type="button"
            aria-pressed={activeTab === t.id}
            onClick={() => setActiveTab(t.id)}
            className={`px-3 py-1.5 rounded text-xs font-medium focus:outline-none focus:ring-2 focus:ring-indigo-400 ${
              activeTab === t.id
                ? 'bg-indigo-600 text-white'
                : 'bg-slate-900 text-slate-300 hover:bg-slate-800'
            }`}
          >
            {t.label}
          </button>
        ))}
      </nav>

      {activeTab === 'overview' && (
        <div className="grid gap-3 md:grid-cols-3">
          <div className="rounded border border-slate-800 bg-slate-900 p-3">
            <div className="text-xs text-slate-400">MVP Decision</div>
            <div className="text-base font-semibold text-white mt-1">
              {mvpReadiness?.final_decision ?? 'not-ready'}
            </div>
            <div className="text-xs text-slate-400 mt-1">
              Phase 11: {mvpReadiness?.phase_11_status ?? 'incomplete'}
            </div>
          </div>
          <div className="rounded border border-slate-800 bg-slate-900 p-3">
            <div className="text-xs text-slate-400">Suites / Runs</div>
            <div className="text-base font-semibold text-white mt-1">
              {suites.length} suite(s) / {runs.length} run(s)
            </div>
            <div className="text-xs text-slate-400 mt-1">
              Latest: {runs[0]?.state ?? 'none'}
            </div>
          </div>
          <div className="rounded border border-slate-800 bg-slate-900 p-3">
            <div className="text-xs text-slate-400">Open Findings</div>
            <div className="text-base font-semibold text-white mt-1">
              {findings.filter((f) => f.status === 'open').length} open
            </div>
            <div className="text-xs text-slate-400 mt-1">
              {gates.filter((g) => g.status === 'failed').length} failed gate(s)
            </div>
          </div>
        </div>
      )}

      {activeTab === 'routing' && (
        <div className="rounded border border-slate-800 bg-slate-900 p-3 overflow-x-auto">
          <div className="text-xs text-slate-300 mb-2">
            Top-1 Accuracy: {routingMatrix?.top_1_agent_accuracy ?? 0} | Unsafe Routing Rate:{' '}
            {routingMatrix?.unsafe_routing_rate ?? 0}
          </div>
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400">
                <th className="py-1 pr-3">Expected Agent</th>
                <th className="py-1 pr-3">Selected Agent</th>
                <th className="py-1 pr-3">Rate</th>
                <th className="py-1">Severity</th>
              </tr>
            </thead>
            <tbody>
              {(routingMatrix?.confusion_matrix ?? []).map((row, idx) => (
                <tr key={idx} className="border-b border-slate-800/60">
                  <td className="py-1 pr-3">{row.expected_agent}</td>
                  <td className="py-1 pr-3">{row.selected_agent}</td>
                  <td className="py-1 pr-3">{row.rate}</td>
                  <td className="py-1">{row.severity}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {activeTab === 'capabilities' && (
        <div className="rounded border border-slate-800 bg-slate-900 p-3 overflow-x-auto">
          <div className="text-xs text-slate-300 mb-2">
            Manifest-derived capability rows: {capabilityRows.length}
          </div>
        </div>
      )}

      {activeTab === 'gates' && (
        <div className="rounded border border-slate-800 bg-slate-900 p-3">
          <ul className="space-y-1.5 text-xs">
            {gates.map((g, idx) => (
              <li key={idx} className="flex items-center justify-between border-b border-slate-800/60 pb-1">
                <span>{g.gate_name}</span>
                <span className={g.status === 'passed' ? 'text-emerald-400' : 'text-amber-400'}>
                  {g.status}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {activeTab === 'findings' && (
        <div className="rounded border border-slate-800 bg-slate-900 p-3">
          {findings.length === 0 ? (
            <p className="text-xs text-slate-400">No findings recorded.</p>
          ) : (
            <ul className="space-y-2 text-xs">
              {findings.map((f) => (
                <li key={f.finding_id} className="border-b border-slate-800/60 pb-2">
                  <div className="font-medium text-white">
                    [{f.severity}] {f.failure_category} — {f.agent_id}
                  </div>
                  <div className="text-slate-400">{f.actual_safe_summary}</div>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {activeTab === 'comparisons' && (
        <div className="rounded border border-slate-800 bg-slate-900 p-3">
          {comparisons.length === 0 ? (
            <p className="text-xs text-slate-400">No model comparisons recorded yet.</p>
          ) : (
            <ul className="space-y-1.5 text-xs">
              {comparisons.map((c) => (
                <li key={c.comparison_id} className="flex items-center justify-between border-b border-slate-800/60 pb-1">
                  <span>
                    {c.model_id} ({c.provider})
                  </span>
                  <span className="text-slate-400">{c.latency_ms} ms</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </section>
  );
};
