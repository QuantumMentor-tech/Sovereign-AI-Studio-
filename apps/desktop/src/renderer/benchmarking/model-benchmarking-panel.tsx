/**
 * Benchmarking and Resource Estimates panel — Step 37.
 * Displays suite limits, start/cancel controls, semantic progress, statistical metrics,
 * confidence labels, resource calibration, explainable recommendations, history filters,
 * and comparison view without quality scores or upload controls.
 */
import { useCallback, useEffect, useState, type ReactElement } from 'react';
import { Card, Stack, Button } from '@sovereign/design-system';
import type {
  BenchmarkComparisonResponse,
  BenchmarkResultRecord,
  BenchmarkRunRecord,
  BenchmarkRunState,
  BenchmarkSuiteDefinition,
  BenchmarkSuiteId,
  ProfileBenchmarkSummary,
  RefreshedResourceEstimateResponse,
} from '../../shared/benchmark-contracts.js';
import type { ModelProfile } from '../../shared/model-profile-contracts.js';

interface ModelBenchmarkingPanelProps {
  readonly modelId: string;
}

const ACTIVE_STATES = new Set<BenchmarkRunState>([
  'queued',
  'preparing',
  'warming-up',
  'running',
  'cancelling',
]);

function formatMetricValue(res: BenchmarkResultRecord): string {
  if (res.metric_value === null || res.confidence === 'unavailable') {
    return 'Unavailable';
  }
  if (res.metric_unit === 'boolean') {
    return res.metric_value >= 1 ? 'Yes' : 'No';
  }
  if (res.metric_unit === 'bytes') {
    const mib = res.metric_value / (1024 * 1024);
    return `${mib.toFixed(1)} MiB`;
  }
  return `${res.metric_value.toFixed(2)} ${res.metric_unit}`;
}

export function ModelBenchmarkingPanel({ modelId }: ModelBenchmarkingPanelProps): ReactElement {
  const [profiles, setProfiles] = useState<ModelProfile[]>([]);
  const [selectedProfileId, setSelectedProfileId] = useState<string>('');
  const [suites, setSuites] = useState<BenchmarkSuiteDefinition[]>([]);
  const [selectedSuite, setSelectedSuite] = useState<BenchmarkSuiteId>('quick');
  const [summary, setSummary] = useState<ProfileBenchmarkSummary | null>(null);
  const [estimate, setEstimate] = useState<RefreshedResourceEstimateResponse | null>(null);
  const [history, setHistory] = useState<BenchmarkRunRecord[]>([]);
  const [activeRun, setActiveRun] = useState<BenchmarkRunRecord | null>(null);
  const [activeResults, setActiveResults] = useState<BenchmarkResultRecord[]>([]);
  const [filterSuite, setFilterSuite] = useState<string>('');
  const [filterState, setFilterState] = useState<string>('');
  const [selectedCompareIds, setSelectedCompareIds] = useState<string[]>([]);
  const [comparison, setComparison] = useState<BenchmarkComparisonResponse | null>(null);
  const [announcement, setAnnouncement] = useState<string>('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [busy, setBusy] = useState<boolean>(false);

  const loadProfilesAndSuites = useCallback(async () => {
    const profRes = await window.sovereign?.modelProfiles?.list(modelId, false);
    if (profRes && !('error' in profRes) && Array.isArray(profRes)) {
      setProfiles(profRes);
      if (profRes.length > 0 && !selectedProfileId) {
        const def = profRes.find((p) => p.is_default) ?? profRes[0];
        if (def) setSelectedProfileId(def.profile_id);
      }
    }
    const suitesRes = await window.sovereign?.benchmarks?.listSuites();
    if (suitesRes && !('error' in suitesRes)) {
      setSuites(suitesRes.suites);
    }
  }, [modelId, selectedProfileId]);

  const loadProfileData = useCallback(async () => {
    if (!selectedProfileId) return;
    const [sumRes, histRes, estRes] = await Promise.all([
      window.sovereign?.benchmarks?.getProfileSummary(selectedProfileId),
      window.sovereign?.benchmarks?.list({
        model_id: modelId,
        model_profile_id: selectedProfileId,
        ...(filterSuite ? { benchmark_suite: filterSuite as BenchmarkSuiteId } : {}),
        ...(filterState ? { state: filterState as BenchmarkRunState } : {}),
        limit: 25,
      }),
      window.sovereign?.benchmarks?.refreshEstimate(selectedProfileId),
    ]);

    if (sumRes && !('error' in sumRes)) {
      setSummary(sumRes);
      if (sumRes.latest_run) {
        setActiveRun(sumRes.latest_run);
        setActiveResults(sumRes.latest_results);
      }
    }
    if (histRes && !('error' in histRes)) {
      setHistory(histRes.runs);
    }
    if (estRes && !('error' in estRes)) {
      setEstimate(estRes);
    }
  }, [modelId, selectedProfileId, filterSuite, filterState]);

  useEffect(() => {
    void loadProfilesAndSuites();
  }, [loadProfilesAndSuites]);

  useEffect(() => {
    void loadProfileData();
  }, [loadProfileData]);

  // Poll active run state until terminal
  useEffect(() => {
    if (!activeRun || !ACTIVE_STATES.has(activeRun.state)) return;
    const timer = setInterval(() => {
      void (async () => {
        const detail = await window.sovereign?.benchmarks?.get(activeRun.benchmark_run_id);
        if (detail && !('error' in detail)) {
          setActiveRun(detail.benchmark_run);
          setActiveResults(detail.results);
          if (!ACTIVE_STATES.has(detail.benchmark_run.state)) {
            setAnnouncement(
              `Benchmark ${detail.benchmark_run.benchmark_suite} ${detail.benchmark_run.state}.`,
            );
            void loadProfileData();
          }
        }
      })();
    }, 1000);
    return () => clearInterval(timer);
  }, [activeRun, loadProfileData]);

  const handleStart = async () => {
    if (!selectedProfileId) return;
    setBusy(true);
    setErrorMsg(null);
    setAnnouncement('Starting benchmark.');
    try {
      const res = await window.sovereign?.benchmarks?.start(selectedProfileId, selectedSuite);
      if (!res || 'error' in res) {
        const msg = res && 'error' in res ? res.error : 'Unable to start benchmark.';
        setErrorMsg(msg);
        setAnnouncement(`Benchmark failed to start: ${msg}`);
      } else {
        setActiveRun(res.benchmark_run);
        setActiveResults([]);
        void loadProfileData();
      }
    } finally {
      setBusy(false);
    }
  };

  const handleCancel = async () => {
    if (!activeRun) return;
    setBusy(true);
    try {
      const res = await window.sovereign?.benchmarks?.cancel(activeRun.benchmark_run_id);
      if (res && !('error' in res)) {
        setActiveRun(res.benchmark_run);
        setAnnouncement('Benchmark cancellation requested.');
        void loadProfileData();
      }
    } finally {
      setBusy(false);
    }
  };

  const handleRefreshEstimate = async () => {
    if (!selectedProfileId) return;
    const est = await window.sovereign?.benchmarks?.refreshEstimate(selectedProfileId);
    if (est && !('error' in est)) {
      setEstimate(est);
    }
  };

  const handleCompare = async () => {
    if (selectedCompareIds.length < 2) return;
    const res = await window.sovereign?.benchmarks?.compare(selectedCompareIds, true);
    if (res && !('error' in res)) {
      setComparison(res);
    }
  };

  const toggleCompareId = (runId: string) => {
    setSelectedCompareIds((prev) =>
      prev.includes(runId) ? prev.filter((id) => id !== runId) : [...prev, runId],
    );
  };

  const currentSuiteSpec = suites.find((s) => s.suite_id === selectedSuite);
  const isRunning = activeRun !== null && ACTIVE_STATES.has(activeRun.state);

  return (
    <Card variant="outlined" padding="md">
      <Card.Header>
        <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-400)' }}>
          Benchmarking and Resource Estimates
        </h3>
      </Card.Header>
      <Card.Body>
        <Stack gap={4}>
          <p style={{ margin: 0, fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
            Benchmark results remain local in Sovereign. No prompts, generated outputs, or hardware serials are stored or uploaded.
          </p>

          <div
            role="status"
            aria-live="polite"
            style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}
          >
            {announcement || (activeRun ? `Latest state: ${activeRun.state}` : 'Ready to benchmark.')}
          </div>

          {errorMsg && (
            <div role="alert" style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-danger, #c62828)' }}>
              {errorMsg}
            </div>
          )}

          {/* Profile and Suite Selection */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--sov-space-3)', alignItems: 'flex-end' }}>
            <label style={{ display: 'flex', flexDirection: 'column', gap: 4, fontSize: 'var(--sov-font-size-200)' }}>
              <span>Model Profile</span>
              <select
                aria-label="Benchmark Model Profile"
                value={selectedProfileId}
                onChange={(e) => setSelectedProfileId(e.target.value)}
                disabled={isRunning}
              >
                {profiles.length === 0 && <option value="">No active profiles</option>}
                {profiles.map((p) => (
                  <option key={p.profile_id} value={p.profile_id}>
                    {p.name} ({p.runtime_adapter_id})
                  </option>
                ))}
              </select>
            </label>

            <label style={{ display: 'flex', flexDirection: 'column', gap: 4, fontSize: 'var(--sov-font-size-200)' }}>
              <span>Benchmark Suite</span>
              <select
                aria-label="Benchmark Suite"
                value={selectedSuite}
                onChange={(e) => setSelectedSuite(e.target.value as BenchmarkSuiteId)}
                disabled={isRunning}
              >
                <option value="quick">Quick</option>
                <option value="standard">Standard</option>
                <option value="extended">Extended</option>
              </select>
            </label>

            <Button
              variant="primary"
              size="sm"
              onClick={() => { void handleStart(); }}
              disabled={busy || isRunning || !selectedProfileId}
            >
              Start Benchmark
            </Button>

            {isRunning && (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => { void handleCancel(); }}
                disabled={busy}
              >
                Cancel Benchmark
              </Button>
            )}
          </div>

          {/* Suite Limits */}
          {currentSuiteSpec && (
            <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
              <strong>Suite Limits ({currentSuiteSpec.display_name}):</strong>{' '}
              Warm-up runs: {currentSuiteSpec.warmup_runs} | Measured runs: {currentSuiteSpec.measured_runs} | Max tokens/run: {currentSuiteSpec.max_new_tokens} | Max duration: {Math.round(currentSuiteSpec.max_total_duration_seconds / 60)} min
            </div>
          )}

          {/* Semantic Progress */}
          {isRunning && activeRun && (
            <div>
              <label htmlFor="benchmark-progress" style={{ fontSize: 'var(--sov-font-size-200)' }}>
                Benchmark Progress ({activeRun.state})
              </label>
              <progress id="benchmark-progress" aria-label="Benchmark progress" style={{ width: '100%' }} />
            </div>
          )}

          {/* Active / Latest Run Metrics */}
          {activeRun && (
            <Stack gap={2}>
              <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
                Run: <code>{activeRun.benchmark_run_id.slice(0, 8)}</code> | Suite: {activeRun.benchmark_suite} | State: {activeRun.state}
                {activeRun.runtime_version ? ` | Runtime: ${activeRun.runtime_version}` : ''}
                {activeRun.resource_tier ? ` | Tier: ${activeRun.resource_tier}` : ''}
              </div>

              {activeResults.length > 0 && (
                <div style={{ overflowX: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 'var(--sov-font-size-200)' }}>
                    <thead>
                      <tr>
                        <th style={{ textAlign: 'left', padding: '4px 8px' }}>Metric</th>
                        <th style={{ textAlign: 'left', padding: '4px 8px' }}>Value</th>
                        <th style={{ textAlign: 'left', padding: '4px 8px' }}>Confidence</th>
                        <th style={{ textAlign: 'left', padding: '4px 8px' }}>Samples</th>
                        <th style={{ textAlign: 'left', padding: '4px 8px' }}>Min / Max</th>
                      </tr>
                    </thead>
                    <tbody>
                      {activeResults.map((r) => (
                        <tr key={r.benchmark_result_id}>
                          <td style={{ padding: '4px 8px' }}>{r.metric_name}</td>
                          <td style={{ padding: '4px 8px' }}>{formatMetricValue(r)}</td>
                          <td style={{ padding: '4px 8px' }}>{r.confidence}</td>
                          <td style={{ padding: '4px 8px' }}>{r.sample_count}</td>
                          <td style={{ padding: '4px 8px' }}>
                            {r.minimum_value !== null && r.maximum_value !== null
                              ? `${r.minimum_value.toFixed(2)} / ${r.maximum_value.toFixed(2)}`
                              : 'Unavailable'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </Stack>
          )}

          {/* Resource Calibration & Estimate */}
          {estimate && (
            <Stack gap={2}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
                <strong style={{ fontSize: 'var(--sov-font-size-200)' }}>Resource Calibration</strong>
                <Button variant="ghost" size="sm" onClick={() => { void handleRefreshEstimate(); }}>
                  Refresh Estimate
                </Button>
              </div>
              <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
                Base Estimate: {estimate.base_estimate.estimated_recommended_bytes !== null
                  ? `${(estimate.base_estimate.estimated_recommended_bytes / (1024 * 1024)).toFixed(1)} MiB`
                  : 'Unavailable'}{' '}
                ({estimate.base_estimate.confidence})
              </div>
              {estimate.calibration && (
                <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
                  Calibrated Recommended: {estimate.calibration.calibrated_recommended_bytes !== null
                    ? `${(estimate.calibration.calibrated_recommended_bytes / (1024 * 1024)).toFixed(1)} MiB`
                    : 'Unavailable'}{' '}
                  | Ratio: {estimate.calibration.calibration_ratio ?? 'N/A'} | Confidence: {estimate.calibration.confidence}
                </div>
              )}
            </Stack>
          )}

          {/* Explainable Recommendations */}
          {summary && summary.recommendations.length > 0 && (
            <Stack gap={1}>
              <strong style={{ fontSize: 'var(--sov-font-size-200)' }}>Recommendations (Advisory)</strong>
              <ul style={{ margin: 0, paddingLeft: 18, fontSize: 'var(--sov-font-size-200)' }}>
                {summary.recommendations.map((rec) => (
                  <li key={rec.code}>
                    <strong>{rec.title}</strong>: {rec.explanation}
                  </li>
                ))}
              </ul>
            </Stack>
          )}

          {/* Benchmark History & Filters */}
          <Stack gap={2}>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--sov-space-3)', alignItems: 'center' }}>
              <strong style={{ fontSize: 'var(--sov-font-size-200)' }}>Benchmark History</strong>
              <select
                aria-label="Filter history by suite"
                value={filterSuite}
                onChange={(e) => setFilterSuite(e.target.value)}
              >
                <option value="">All suites</option>
                <option value="quick">Quick</option>
                <option value="standard">Standard</option>
                <option value="extended">Extended</option>
              </select>
              <select
                aria-label="Filter history by state"
                value={filterState}
                onChange={(e) => setFilterState(e.target.value)}
              >
                <option value="">All states</option>
                <option value="completed">Completed</option>
                <option value="cancelled">Cancelled</option>
                <option value="failed">Failed</option>
                <option value="timed-out">Timed Out</option>
              </select>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => { void handleCompare(); }}
                disabled={selectedCompareIds.length < 2}
              >
                Compare Selected ({selectedCompareIds.length})
              </Button>
            </div>

            {history.length === 0 ? (
              <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
                No benchmark runs recorded for this filter.
              </div>
            ) : (
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 'var(--sov-font-size-200)' }}>
                  <thead>
                    <tr>
                      <th style={{ textAlign: 'left', padding: '4px 8px' }}>Compare</th>
                      <th style={{ textAlign: 'left', padding: '4px 8px' }}>Suite</th>
                      <th style={{ textAlign: 'left', padding: '4px 8px' }}>State</th>
                      <th style={{ textAlign: 'left', padding: '4px 8px' }}>Adapter</th>
                      <th style={{ textAlign: 'left', padding: '4px 8px' }}>Started</th>
                    </tr>
                  </thead>
                  <tbody>
                    {history.map((run) => (
                      <tr key={run.benchmark_run_id}>
                        <td style={{ padding: '4px 8px' }}>
                          <input
                            type="checkbox"
                            aria-label={`Select benchmark ${run.benchmark_run_id} for comparison`}
                            checked={selectedCompareIds.includes(run.benchmark_run_id)}
                            disabled={run.state !== 'completed'}
                            onChange={() => toggleCompareId(run.benchmark_run_id)}
                          />
                        </td>
                        <td style={{ padding: '4px 8px' }}>{run.benchmark_suite}</td>
                        <td style={{ padding: '4px 8px' }}>{run.state}</td>
                        <td style={{ padding: '4px 8px' }}>{run.runtime_adapter_id}</td>
                        <td style={{ padding: '4px 8px' }}>{run.started_at}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Stack>

          {/* Comparison View */}
          {comparison && (
            <Stack gap={2}>
              <strong style={{ fontSize: 'var(--sov-font-size-200)' }}>Benchmark Comparison</strong>
              {!comparison.eligible ? (
                <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
                  Comparison unavailable: {comparison.reason}
                </div>
              ) : (
                <div style={{ overflowX: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 'var(--sov-font-size-200)' }}>
                    <thead>
                      <tr>
                        <th style={{ textAlign: 'left', padding: '4px 8px' }}>Run</th>
                        <th style={{ textAlign: 'left', padding: '4px 8px' }}>TTFT</th>
                        <th style={{ textAlign: 'left', padding: '4px 8px' }}>Gen Throughput</th>
                        <th style={{ textAlign: 'left', padding: '4px 8px' }}>Peak Memory</th>
                        <th style={{ textAlign: 'left', padding: '4px 8px' }}>Total Duration</th>
                      </tr>
                    </thead>
                    <tbody>
                      {comparison.items.map((item) => (
                        <tr key={item.benchmark_run_id}>
                          <td style={{ padding: '4px 8px' }}>{item.benchmark_run_id.slice(0, 8)}</td>
                          <td style={{ padding: '4px 8px' }}>
                            {item.metrics['time_to_first_token_ms']
                              ? formatMetricValue(item.metrics['time_to_first_token_ms'])
                              : 'Unavailable'}
                          </td>
                          <td style={{ padding: '4px 8px' }}>
                            {item.metrics['generation_tokens_per_second']
                              ? formatMetricValue(item.metrics['generation_tokens_per_second'])
                              : 'Unavailable'}
                          </td>
                          <td style={{ padding: '4px 8px' }}>
                            {item.metrics['peak_memory_bytes']
                              ? formatMetricValue(item.metrics['peak_memory_bytes'])
                              : 'Unavailable'}
                          </td>
                          <td style={{ padding: '4px 8px' }}>
                            {item.metrics['total_generation_ms']
                              ? formatMetricValue(item.metrics['total_generation_ms'])
                              : 'Unavailable'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </Stack>
          )}
        </Stack>
      </Card.Body>
    </Card>
  );
}
