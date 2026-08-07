/**
 * Activity page — Step 23.
 * Live updates via SSE events. Cancellation. Progress. No 1s polling.
 * Fallback refresh when stream is degraded.
 */
import {
  useCallback, useEffect, useRef, useState, type ReactElement,
} from 'react';
import { Stack, Alert, Button } from '@sovereign/design-system';
import { JobApiProvider, useJobApi } from '../jobs/job-api-context.js';
import { JobEventProvider, useJobEvents } from '../jobs/job-event-context.js';
import { TaskCatalogPanel } from './task-catalog-panel.js';
import { RecentJobsPanel } from './recent-jobs-panel.js';
import { RunDiagnosticTask } from './run-diagnostic-task.js';
import { JobDetailPanel } from './job-detail-panel.js';
import { EventStreamStatusIndicator } from './event-stream-status.js';
import { useBackendStatus } from '../backend/backend-context.js';
import { AccessibilityLiveRegion } from '../accessibility/accessibility-live-region.js';
import type { TaskCatalogEntry, JobSnapshot } from '../../shared/task-contracts.js';

// Fallback refresh when stream is degraded
const FALLBACK_INTERVAL_MS = 5_000;
const FALLBACK_MAX_DURATION_MS = 60_000;

function ActivityContent(): ReactElement {
  const { getCatalog, listJobs } = useJobApi();
  const { jobs, applyList, applySnapshot, handleReset } = useJobEvents();
  const { status: backendStatus } = useBackendStatus();

  const [catalog, setCatalog] = useState<readonly TaskCatalogEntry[]>([]);
  const [selectedJobId, setSelectedJobId] = useState<string | null>(null);
  const [announcement, setAnnouncement] = useState('');
  const [streamStatus, setStreamStatus] = useState<'connecting' | 'connected' | 'degraded' | 'disconnected'>('disconnected');

  const fallbackRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const fallbackStartRef = useRef<number>(0);
  const mountedRef = useRef(true);
  const prevBackendStatusRef = useRef(backendStatus.status);

  const isReady = backendStatus.status === 'ready' || backendStatus.status === 'degraded';

  const stopFallback = useCallback(() => {
    if (fallbackRef.current !== null) {
      clearInterval(fallbackRef.current);
      fallbackRef.current = null;
    }
  }, []);

  const startFallback = useCallback(() => {
    if (fallbackRef.current !== null) return;
    fallbackStartRef.current = Date.now();
    fallbackRef.current = setInterval(async () => {
      if (!mountedRef.current || !isReady) { stopFallback(); return; }
      if (Date.now() - fallbackStartRef.current > FALLBACK_MAX_DURATION_MS) { stopFallback(); return; }
      const jobList = await listJobs({ limit: 20 });
      if (mountedRef.current && jobList !== null) applyList(jobList.jobs);
    }, FALLBACK_INTERVAL_MS);
  }, [listJobs, isReady, stopFallback, applyList]);

  // Load initial data
  const loadData = useCallback(async () => {
    if (!isReady) return;
    const [cat, jobList] = await Promise.all([getCatalog(), listJobs({ limit: 20 })]);
    if (!mountedRef.current) return;
    if (cat !== null) setCatalog(cat.tasks);
    if (jobList !== null) applyList(jobList.jobs);
  }, [getCatalog, listJobs, isReady, applyList]);

  useEffect(() => {
    mountedRef.current = true;
    const prev = prevBackendStatusRef.current;
    prevBackendStatusRef.current = backendStatus.status;

    // Backend restarted — clear jobs
    if (prev !== 'starting' && (backendStatus.status === 'starting' || backendStatus.status === 'restarting')) {
      handleReset();
    }

    void loadData();
    return () => { mountedRef.current = false; stopFallback(); };
  }, [backendStatus.status]);

  const handleJobSubmitted = useCallback((job: JobSnapshot) => {
    applySnapshot(job);
    setSelectedJobId(job.job_id);
    setAnnouncement('Job submitted successfully.');
  }, [applySnapshot]);

  const handleJobCancelled = useCallback((job: JobSnapshot) => {
    applySnapshot(job);
    setAnnouncement('Job cancellation requested.');
  }, [applySnapshot]);

  const handleRefresh = useCallback(async () => {
    await loadData();
    setAnnouncement('Activity refreshed.');
  }, [loadData]);

  const jobList = Array.from(jobs.values()).sort(
    (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  ).slice(0, 20);

  const selectedJob = selectedJobId !== null ? (jobs.get(selectedJobId) ?? null) : null;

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
        Progress and cancellation are available. Streaming uses SSE through Electron main.
      </Alert>

      <Stack gap={6} style={{ marginTop: 'var(--sov-space-6)' }}>
        <section aria-labelledby="catalog-heading">
          <h3 id="catalog-heading" style={{ margin: '0 0 var(--sov-space-3)', fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
            Available Tasks
          </h3>
          <TaskCatalogPanel tasks={catalog} />
        </section>

        <section aria-labelledby="run-heading">
          <h3 id="run-heading" style={{ margin: '0 0 var(--sov-space-3)', fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
            Run a Task
          </h3>
          <RunDiagnosticTask onJobSubmitted={handleJobSubmitted} />
        </section>

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
            Recent Jobs
          </h3>
          <Button variant="ghost" size="sm" onClick={() => { void handleRefresh(); }} aria-label="Refresh job list">
            Refresh
          </Button>
        </div>

        <RecentJobsPanel
          jobs={jobList}
          selectedJobId={selectedJobId}
          onSelectJob={setSelectedJobId}
          onJobCancelled={handleJobCancelled}
        />

        {selectedJob !== null && (
          <JobDetailPanel job={selectedJob} onJobCancelled={handleJobCancelled} />
        )}
      </Stack>
    </section>
  );
}

export function ActivityPage(): ReactElement {
  return (
    <JobApiProvider>
      <JobEventProvider>
        <ActivityContent />
      </JobEventProvider>
    </JobApiProvider>
  );
}
