import type { TerminalOutputEventRecord } from "../../shared/terminal-event-contracts.js";

const MAX_EVENTS = 250;

export class TerminalEventStore {
  private readonly eventsByExec = new Map<string, TerminalOutputEventRecord[]>();

  append(ev: TerminalOutputEventRecord): void {
    const arr = this.eventsByExec.get(ev.execution_id) ?? [];
    arr.push(ev);
    if (arr.length > MAX_EVENTS) {
      arr.splice(0, arr.length - MAX_EVENTS);
    }
    this.eventsByExec.set(ev.execution_id, arr);
  }

  list(executionId: string): TerminalOutputEventRecord[] {
    return [...(this.eventsByExec.get(executionId) ?? [])];
  }
}
