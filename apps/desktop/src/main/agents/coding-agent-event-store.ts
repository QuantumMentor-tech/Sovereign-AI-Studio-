export interface CodingAgentEventEntry {
  event_id: string;
  event_type: string;
  task_id?: string;
  timestamp: string;
}

export class CodingAgentEventStore {
  private readonly entries: CodingAgentEventEntry[] = [];
  private readonly maxEntries = 100;

  record(event_type: string, task_id?: string): void {
    this.entries.push({
      event_id: `caevt-${Date.now()}-${this.entries.length + 1}`,
      event_type,
      task_id,
      timestamp: new Date().toISOString(),
    });
    if (this.entries.length > this.maxEntries) {
      this.entries.shift();
    }
  }

  list(): CodingAgentEventEntry[] {
    return [...this.entries];
  }
}
