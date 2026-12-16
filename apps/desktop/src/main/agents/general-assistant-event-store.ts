export interface GeneralAssistantEventEntry {
  event_id: string;
  event_type: string;
  session_id?: string;
  timestamp: string;
}

export class GeneralAssistantEventStore {
  private readonly entries: GeneralAssistantEventEntry[] = [];
  private readonly maxEntries = 100;

  record(event_type: string, session_id?: string): void {
    this.entries.push({
      event_id: `gaevt-${Date.now()}-${this.entries.length + 1}`,
      event_type,
      session_id,
      timestamp: new Date().toISOString(),
    });
    if (this.entries.length > this.maxEntries) {
      this.entries.shift();
    }
  }

  list(): GeneralAssistantEventEntry[] {
    return [...this.entries];
  }
}
