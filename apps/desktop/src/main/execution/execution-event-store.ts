import type { ExecutionEventRecord } from "../../shared/execution-event-contracts.js";

const MAX_EVENTS_PER_RUN = 200;

export class ExecutionEventStore {
  private readonly eventsByRun = new Map<string, ExecutionEventRecord[]>();

  append(event: ExecutionEventRecord): void {
    const existing = this.eventsByRun.get(event.execution_run_id) ?? [];
    existing.push(event);
    if (existing.length > MAX_EVENTS_PER_RUN) {
      existing.splice(0, existing.length - MAX_EVENTS_PER_RUN);
    }
    this.eventsByRun.set(event.execution_run_id, existing);
  }

  list(executionRunId: string): ExecutionEventRecord[] {
    return [...(this.eventsByRun.get(executionRunId) ?? [])];
  }

  clear(executionRunId: string): void {
    this.eventsByRun.delete(executionRunId);
  }
}
