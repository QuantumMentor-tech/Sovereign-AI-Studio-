/**
 * Job API context — Step 22.
 * Provides typed preload methods to the Activity page.
 * Never calls backend directly. Uses preload bridge only.
 */
import {
  createContext, useCallback, useContext, useState,
  type ReactElement, type ReactNode,
} from 'react';
import type {
  TaskCatalogResponse, JobSnapshot, JobSubmitRequest,
  JobListQuery, JobListResponse,
} from '../../shared/task-contracts.js';

interface JobApiContextValue {
  getCatalog: () => Promise<TaskCatalogResponse | null>;
  submitJob: (req: JobSubmitRequest) => Promise<JobSnapshot | null>;
  getJob: (jobId: string) => Promise<JobSnapshot | null>;
  listJobs: (query?: JobListQuery) => Promise<JobListResponse | null>;
}

const JobApiContext = createContext<JobApiContextValue | null>(null);

export function JobApiProvider({ children }: { children: ReactNode }): ReactElement {
  const getCatalog = useCallback(async () => {
    try { return await window.sovereign?.tasks?.getCatalog() ?? null; }
    catch { return null; }
  }, []);

  const submitJob = useCallback(async (req: JobSubmitRequest) => {
    try { return await window.sovereign?.jobs?.submit(req) ?? null; }
    catch { return null; }
  }, []);

  const getJob = useCallback(async (jobId: string) => {
    try { return await window.sovereign?.jobs?.get(jobId) ?? null; }
    catch { return null; }
  }, []);

  const listJobs = useCallback(async (query: JobListQuery = {}) => {
    try { return await window.sovereign?.jobs?.list(query) ?? null; }
    catch { return null; }
  }, []);

  return (
    <JobApiContext.Provider value={{ getCatalog, submitJob, getJob, listJobs }}>
      {children}
    </JobApiContext.Provider>
  );
}

export function useJobApi(): JobApiContextValue {
  const ctx = useContext(JobApiContext);
  if (ctx === null) throw new Error('useJobApi must be used within JobApiProvider');
  return ctx;
}
