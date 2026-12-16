export interface RetrievalIndexEvent {
  job_id: string;
  collection_id: string;
  state: string;
  stage: string;
  timestamp: string;
}

export class RetrievalIndexEventStore {
  private readonly events: RetrievalIndexEvent[] = [];

  record(evt: RetrievalIndexEvent): void {
    this.events.push(evt);
    if (this.events.length > 200) {
      this.events.shift();
    }
  }

  list(): RetrievalIndexEvent[] {
    return [...this.events];
  }
}
