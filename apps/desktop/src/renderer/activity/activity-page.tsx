/**
 * Activity page — Step 22.
 * Functional local job interface. Truthful state.
 * No streaming. No progress percentages. No cancellation. No fake data.
 */
import {
  useCallback, useEffect, useRef, useState, type ReactElement,
} from 'react';
import { Stack, Alert, Button } from '@sovereign/design-system';
import { JobApiProvider, useJobApi } from '../jobs/job-api-context.js';
import { TaskCatalogPanel } from './task-catalog-panel.js';
import { RecentJobsPanel } from './recent-jobs-panel.js';
import { RunDiagnosticTask } from './run-diagnostic-task.js';
import { JobDetailPanel } from './job-detail-panel.js';
import { useBackendStatus } from '../backend/backend-context.js';
import { AccessibilityLiveRegion } from '../accessibility/accessibility-live-region.js';
import type { TaskCatalogEntry, JobSnapshot } from '../../shared/task-contracts.js';
import { isTerminalState } from '../jobs/job-state-utils.js';

const POLL_INTERVAL_MS = 1_000;
const MAX_POLL_DURATION_MS = 60_000;

function ActivityContent(): ReactElement {
  const { getCatalog, listJobs, getJob } = useJobApi();
  const { status: backendStatus } = useBackendStatus();

  const [catalog, setCatalog] = useState<readonly TaskCatalogEntry[]>([]);
  const [jobs, setJobs] = useState<readonly JobSnapshot[]>([]);
  const [selectedJobId, setSelectedJobId] = useState<string | null>(null);
  const [announcement, setAnnouncement] = useState('');
  const [loadError, setLoadError] = useState<string | null>(null);

  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const pollStartRef = useRef<number>(0);
  const mountedRef = useRef(true);

  const isReady = backendStatus.status === 'ready' || backendStatus.status === 'degraded';

  // Load catalog and jobs when backend becomes ready
  const loadData = useCallback(async () => {
    if (!isReady) return;
    const [cat, jobList] = await Promise.all([getCatalog(), listJobs({ limit: 20 })]);
    if (!mountedRef.current) return;
    if (cat !== null) setCatalog(cat.tasks);
    if (jobList !== null) setJobs(jobList.jobs);
    setLoadError(null);
  }, [getCatalog, listJobs, isReady]);

  useEffect(() => {
    mountedRef.current = true;
    void loadData();
    return () => { mountedRef.current = false; stopPolling(); };
  }, [backendStatus.status]);

  // Polling
  const stopPolling = useCallback(() => {
    if (pollRef.current !== null) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  }, []);

  const startPolling = useCallback(() => {
    if (pollRef.current !== null) return;
    pollStartRef.current = Date.now();
    pollRef.current = setInterval(async () => {
      if (!mountedRef.current || !isReady) { stopPolling(); return; }
      if (Date.now() - pollStartRef.current > MAX_POLL_DURATION_MS) { stopPolling(); return; }

      const jobList = await listJobs({ limit: 20 });
      if (!mountedRef.current || jobList === null) return;
      setJobs(jobList.jobs);

      const hasActive = jobList.jobs.some(j => !isTerminalState(j.state));
      if (!hasActive) stopPolling();

      // Detect newly terminal jobs for announcements
      const firstTerminal = jobList.jobs.find(j => isTerminalState(j.state));
      if (firstTerminal?.state === 'succeeded') setAnnouncement('Job completed successfully.');
      else if (firstTerminal?.state === 'failed' || firstTerminal?.state === 'timed-out') setAnnouncement('Job encountered an error.');
    }, POLL_INTERVAL_MS);
  }, [listJobs, isReady, stopPolling]);

  const handleJobSubmitted = useCallback((job: JobSnapshot) => {
    setJobs(prev => [job, ...prev.filter(j => j.job_id !== job.job_id)]);
    setSelectedJobId(job.job_id);
    setAnnouncement('Job submitted successfully.');
    startPolling();
  }, [startPolling]);

  const handleRefresh = useCallback(async () => {
    await loadData();
    setAnnouncement('Activity refreshed.');
  }, [loadData]);

  const selectedJob = jobs.find(j => j.job_id === selectedJobId) ?? null;

  if (!isReady) {
    return (
      <section aria-labelledby="activity-heading" data-sov-page="activity">
        <h2 id="activity-heading" style={{ fontSize: 'var(--sov-font-size-600)', fontWeight: 'var(--sov-font-weight-bold)', color: 'var(--sov-color-text-primary)', margin: '0 0 var(--sov-space-6)' }}>
          Activity
        </h2>
        <Alert intent="info">Backend is not ready. Start the backend to use local tasks.</Alert>
      </section>
    );
  }

  return (
    <section aria-labelledby="activity-heading" data-sov-page="activity">
      <AccessibilityLiveRegion id="activity-announcer" message={announcement} />

      <h2 id="activity-heading" style={{ fontSize: 'var(--sov-font-size-600)', fontWeight: 'var(--sov-font-weight-bold)', color: 'var(--sov-color-text-primary)', margin: '0 0 var(--sov-space-4)' }}>
        Activity
      </h2>

      <Alert intent="info">
        Job history is memory-only. Restarting the backend clears all job records.
        Streaming, progress, and cancellation are not yet implemented.
      </Alert>

      <Stack gap={6} style={{ marginTop: 'var(--sov-space-6)' }}>
        {/* Task Catalog */}
        <section aria-labelledby="catalog-heading">
          <h3 id="catalog-heading" style={{ margin: '0 0 var(--sov-space-3)', fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
            Available Tasks
          </h3>
          <TaskCatalogPanel tasks={catalog} />
        </section>

        {/* Run Diagnostic */}
        <section aria-labelledby="run-heading">
          <h3 id="run-heading" style={{ margin: '0 0 var(--sov-space-3)', fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
            Run a Task
          </h3>
          <RunDiagnosticTask onJobSubmitted={handleJobSubmitted} />
        </section>

        {/* Refresh */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
            Recent Jobs
          </h3>
          <Button variant="ghost" size="sm" onClick={() => { void handleRefresh(); }} aria-label="Refresh job list">
            Refresh
          </Button>
        </div>

        <RecentJobsPanel jobs={jobs} selectedJobId={selectedJobId} onSelectJob={setSelectedJobId} />

        {selectedJob !== null && <JobDetailPanel job={selectedJob} />}
      </Stack>
    </section>
  );
}

export function ActivityPage(): ReactElement {
  return (
    <JobApiProvider>
      <ActivityContent />
    </JobApiProvider>
  );
}
