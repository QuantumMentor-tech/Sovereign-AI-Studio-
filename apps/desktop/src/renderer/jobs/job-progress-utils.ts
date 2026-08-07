/**
 * Job progress display utilities — Step 23.
 */
import type { JobSnapshot } from '../../shared/task-contracts.js';

export function getProgressPercentage(job: JobSnapshot): number | null {
  if (!job.progress?.percentage) return null;
  return Math.round(job.progress.percentage);
}

export function getProgressStage(job: JobSnapshot): string | null {
  return job.progress?.stage ?? null;
}

export function getProgressMessage(job: JobSnapshot): string | null {
  return job.progress?.message ?? null;
}
