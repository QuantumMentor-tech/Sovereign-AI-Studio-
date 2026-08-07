/**
 * Job event context — Step 23.
 * Subscribes to backend events via preload. Never calls backend directly.
 */
import {
  createContext, useContext, useEffect, useReducer, useRef,
  type ReactElement, type ReactNode,
} from 'react';
import type { JobSnapshot, JobListResponse } from '../../shared/task-contracts.js';
import type { JobEventEnvelope } from '../../shared/job-event-contracts.js';
import { jobStoreReducer, type JobStoreState } from './job-event-reducer.js';

const INITIAL_STATE: JobStoreState = { jobs: new Map(), sessionId: null };

interface JobEventContextValue {
  readonly jobs: ReadonlyMap<string, JobSnapshot>;
  readonly applyList: (snapshots: readonly JobSnapshot[]) => void;
  readonly applySnapshot: (snapshot: JobSnapshot) => void;
  readonly handleReset: () => void;
}

const JobEventContext = createContext<JobEventContextValue | null>(null);

export function JobEventProvider({ children }: { children: ReactNode }): ReactElement {
  const [state, dispatch] = useReducer(jobStoreReducer, INITIAL_STATE);
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;

    const unsubscribe = window.sovereign?.jobs?.onEvent((event: JobEventEnvelope) => {
      if (!mountedRef.current) return;
      if (event.event_type === 'stream.reset') {
        dispatch({ type: 'STREAM_RESET' });
        return;
      }
      dispatch({ type: 'APPLY_EVENT', event });
    });

    return () => {
      mountedRef.current = false;
      unsubscribe?.();
    };
  }, []);

  const applyList = (snapshots: readonly JobSnapshot[]) => {
    dispatch({ type: 'APPLY_LIST', snapshots });
  };

  const applySnapshot = (snapshot: JobSnapshot) => {
    dispatch({ type: 'APPLY_SNAPSHOT', snapshot });
  };

  const handleReset = () => {
    dispatch({ type: 'STREAM_RESET' });
  };

  return (
    <JobEventContext.Provider value={{ jobs: state.jobs, applyList, applySnapshot, handleReset }}>
      {children}
    </JobEventContext.Provider>
  );
}

export function useJobEvents(): JobEventContextValue {
  const ctx = useContext(JobEventContext);
  if (ctx === null) throw new Error('useJobEvents must be used within JobEventProvider');
  return ctx;
}
