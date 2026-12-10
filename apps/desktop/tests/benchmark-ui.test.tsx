// @vitest-environment jsdom
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { ModelBenchmarkingPanel } from '../src/renderer/benchmarking/model-benchmarking-panel.js';

describe('Step 37 ModelBenchmarkingPanel UI', () => {
  beforeEach(() => {
    (window as any).sovereign = {
      modelProfiles: {
        list: vi.fn().mockResolvedValue([
          {
            profile_id: 'prof-1',
            model_id: 'mod-1',
            name: 'Balanced CPU',
            runtime_adapter_id: 'llama.cpp',
            is_default: true,
            status: 'active',
          },
        ]),
      },
      benchmarks: {
        listSuites: vi.fn().mockResolvedValue({
          suites: [
            {
              suite_id: 'quick',
              display_name: 'Quick Benchmark',
              description: 'Verify runtime viability.',
              definition_version: '1.0',
              warmup_runs: 1,
              measured_runs: 1,
              max_new_tokens: 32,
              max_total_duration_seconds: 180,
              prompt_count: 1,
            },
          ],
        }),
        getProfileSummary: vi.fn().mockResolvedValue({
          model_profile_id: 'prof-1',
          total_runs: 1,
          completed_runs: 1,
          latest_run: {
            benchmark_run_id: 'run-12345678',
            model_id: 'mod-1',
            model_variant_id: null,
            model_profile_id: 'prof-1',
            runtime_adapter_id: 'llama.cpp',
            benchmark_suite: 'quick',
            benchmark_definition_version: '1.0',
            state: 'completed',
            profile_revision: 1,
            model_metadata_revision: null,
            resource_tier: 'standard',
            logical_core_bucket: '5-8',
            memory_bucket: '16-31 GiB',
            compute_backend_hint: 'cpu',
            runtime_version: 'b4000',
            application_version: '0.1.0',
            database_schema_version: 12,
            started_at: '2026-01-01T00:00:00Z',
            completed_at: '2026-01-01T00:00:10Z',
            failure_code: null,
            revision: 2,
          },
          latest_results: [
            {
              benchmark_result_id: 'res-1',
              benchmark_run_id: 'run-12345678',
              metric_name: 'time_to_first_token_ms',
              metric_value: 42.5,
              metric_unit: 'ms',
              confidence: 'measured',
              sample_count: 1,
              minimum_value: 42.5,
              maximum_value: 42.5,
              mean_value: 42.5,
              median_value: 42.5,
              standard_deviation: null,
              warning_codes: [],
              created_at: '2026-01-01T00:00:10Z',
            },
            {
              benchmark_result_id: 'res-2',
              benchmark_run_id: 'run-12345678',
              metric_name: 'accelerator_peak_memory_bytes',
              metric_value: null,
              metric_unit: 'bytes',
              confidence: 'unavailable',
              sample_count: 0,
              minimum_value: null,
              maximum_value: null,
              mean_value: null,
              median_value: null,
              standard_deviation: null,
              warning_codes: [],
              created_at: '2026-01-01T00:00:10Z',
            },
          ],
          latest_calibration: null,
          recommendations: [
            {
              code: 'profile-stable',
              title: 'Current profile appears stable',
              explanation: 'Observed runtime metrics stayed within configured profile limits.',
              severity: 'info',
            },
          ],
        }),
        list: vi.fn().mockResolvedValue({ runs: [], count: 0 }),
        refreshEstimate: vi.fn().mockResolvedValue({
          model_profile_id: 'prof-1',
          base_estimate: {
            estimated_minimum_bytes: 1024 * 1024 * 500,
            estimated_recommended_bytes: 1024 * 1024 * 600,
            confidence: 'reported',
            assumptions: [],
          },
          calibration: null,
        }),
        start: vi.fn().mockResolvedValue({
          benchmark_run: {
            benchmark_run_id: 'run-new',
            model_id: 'mod-1',
            model_variant_id: null,
            model_profile_id: 'prof-1',
            runtime_adapter_id: 'llama.cpp',
            benchmark_suite: 'quick',
            benchmark_definition_version: '1.0',
            state: 'queued',
            profile_revision: 1,
            model_metadata_revision: null,
            resource_tier: 'standard',
            logical_core_bucket: '5-8',
            memory_bucket: '16-31 GiB',
            compute_backend_hint: 'cpu',
            runtime_version: null,
            application_version: '0.1.0',
            database_schema_version: 12,
            started_at: '2026-01-01T00:01:00Z',
            completed_at: null,
            failure_code: null,
            revision: 1,
          },
          job_id: 'job-1',
        }),
        get: vi.fn(),
        cancel: vi.fn(),
        compare: vi.fn(),
      },
    };
  });

  it('renders benchmarking controls, suite limits, metrics, confidence, recommendations, and privacy notice', async () => {
    render(<ModelBenchmarkingPanel modelId="mod-1" />);

    expect(screen.getByText('Benchmarking and Resource Estimates')).toBeInTheDocument();
    expect(
      screen.getByText(/Benchmark results remain local in Sovereign/i),
    ).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByText(/Warm-up runs: 1/i)).toBeInTheDocument();
      expect(screen.getByText('time_to_first_token_ms')).toBeInTheDocument();
    });

    expect(screen.getByText('42.50 ms')).toBeInTheDocument();
    expect(screen.getByText('measured')).toBeInTheDocument();
    expect(screen.getByText('accelerator_peak_memory_bytes')).toBeInTheDocument();
    expect(screen.getAllByText('Unavailable').length).toBeGreaterThan(0);
    expect(screen.getByText('Current profile appears stable')).toBeInTheDocument();

    // No upload controls
    expect(screen.queryByRole('button', { name: /upload/i })).not.toBeInTheDocument();

    // Start Benchmark invokes preload API
    const startBtn = screen.getByRole('button', { name: 'Start Benchmark' });
    fireEvent.click(startBtn);
    await waitFor(() => {
      expect((window as any).sovereign.benchmarks.start).toHaveBeenCalledWith('prof-1', 'quick');
    });
  });
});
