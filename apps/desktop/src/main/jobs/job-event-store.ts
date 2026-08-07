/**
 * Main-process job event store — Step 23.
 * Tracks last event ID for reconnect. Tracks backend session.
 * Never exposed to renderer.
 */
export class JobEventStore {
  private _lastEventId: number | null = null;
  private _sessionId: string | null = null;
  private _streamStatus: 'connecting' | 'connected' | 'degraded' | 'disconnected' = 'disconnected';

  get lastEventId(): number | null { return this._lastEventId; }
  get sessionId(): string | null { return this._sessionId; }
  get streamStatus() { return this._streamStatus; }

  applyEvent(eventId: number, sessionId: string): void {
    this._lastEventId = eventId;
    this._sessionId = sessionId;
    this._streamStatus = 'connected';
  }

  applySessionChange(sessionId: string): void {
    this._sessionId = sessionId;
    this._lastEventId = null;
  }

  setStatus(status: 'connecting' | 'connected' | 'degraded' | 'disconnected'): void {
    this._streamStatus = status;
  }

  reset(): void {
    this._lastEventId = null;
    this._sessionId = null;
    this._streamStatus = 'disconnected';
  }
}
