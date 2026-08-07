/**
 * Job event reducer — Step 23.
 * Applies events in order. Rejects stale revisions. Handles stream reset.
 */
import type { JobSnapshot } from '../../shared/task-contracts.js';
import type { JobEventEnvelope } from '../../shared/job-event-contracts.js';

export interface JobStoreState {
  jobs: ReadonlyMap<string, JobSnapshot>;
  sessionId: string | null;
}

export type JobReducerAction =
  | { type: 'APPLY_EVENT'; event: JobEventEnvelope }
  | { type: 'APPLY_SNAPSHOT'; snapshot: JobSnapshot }
  | { type: 'APPLY_LIST'; snapshots: readonly JobSnapshot[] }
  | { type: 'STREAM_RESET' };

export function jobStoreReducer(state: JobStoreState, action: JobReducerAction): JobStoreState {
  switch (action.type) {
    case 'STREAM_RESET':
      return { jobs: new Map(), sessionId: null };

    case 'APPLY_LIST': {
      const newMap = new Map(state.jobs);
      for (const snap of action.snapshots) {
        const existing = newMap.get(snap.job_id);
        if (existing === undefined || snap.revision >= existing.revision) {
          newMap.set(snap.job_id, snap);
        }
      }
      return { ...state, jobs: newMap };
    }

    case 'APPLY_SNAPSHOT': {
      const snap = action.snapshot;
      const existing = state.jobs.get(snap.job_id);
      if (existing !== undefined && snap.revision < existing.revision) return state;
      const newMap = new Map(state.jobs);
      newMap.set(snap.job_id, snap);
      return { ...state, jobs: newMap };
    }

    case 'APPLY_EVENT': {
      const ev = action.event;
      if (!ev.job_id) return state;

      // Update session tracking
      const newSessionId = ev.backend_session_id || state.sessionId;
      if (state.sessionId !== null && newSessionId !== state.sessionId) {
        // Session changed — clear
        return { jobs: new Map(), sessionId: newSessionId };
      }

      // For progress events, update progress in existing snapshot
      if (ev.event_type === 'job.progress') {
        const existing = state.jobs.get(ev.job_id);
        if (existing !== undefined) {
          const pct = ev.payload['percentage'];
          const cu = ev.payload['completed_units'];
          const tu = ev.payload['total_units'];
          const progress: JobSnapshot['progress'] = {
            sequence: (ev.payload['sequence'] as number) ?? 0,
            stage: (ev.payload['stage'] as string) ?? '',
            message: (ev.payload['message'] as string) ?? '',
            ...(typeof pct === 'number' ? { percentage: pct } : {}),
            ...(typeof cu === 'number' ? { completed_units: cu } : {}),
            ...(typeof tu === 'number' ? { total_units: tu } : {}),
          };
          const updatedSnap: JobSnapshot = { ...existing, progress };
          const newMap = new Map(state.jobs);
          newMap.set(ev.job_id, updatedSnap);
          return { ...state, sessionId: newSessionId, jobs: newMap };
        }
      }

      return { ...state, sessionId: newSessionId };
    }

    default:
      return state;
  }
}
