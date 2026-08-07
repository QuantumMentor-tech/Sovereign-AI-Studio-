/**
 * Authenticated backend SSE client for Electron main — Step 23.
 * One stream per lifecycle generation. Bounded reconnects.
 * Never uses browser EventSource. Never exposes to renderer.
 * Publishes sanitized events to approved windows via IPC.
 */
import * as http from 'node:http';
import * as crypto from 'node:crypto';
import { EventEmitter } from 'node:events';
import { SseLineParser, parseSseEvent } from './job-event-parser.js';
import { JobEventStore } from './job-event-store.js';
import type { JobEventEnvelope } from '../../shared/job-event-contracts.js';

const MAX_RECONNECT_ATTEMPTS = 3;
const RECONNECT_DELAYS_MS = [250, 500, 1000];
const SSE_PATH = '/api/v1/jobs/events';
const STREAM_TIMEOUT_MS = 60_000; // Reset if no data for 60s

export type StreamEvent = 'event' | 'reset' | 'status-change' | 'error';

export class BackendJobEventStream extends EventEmitter {
  private readonly _port: number;
  private readonly _token: string;
  private readonly _generation: number;
  private readonly _store = new JobEventStore();
  private _req: http.ClientRequest | null = null;
  private _reconnectCount = 0;
  private _disposed = false;
  private _reconnectTimer: ReturnType<typeof setTimeout> | null = null;

  constructor(port: number, token: string, generation: number) {
    super();
    this._port = port;
    this._token = token;
    this._generation = generation;
  }

  get streamStatus() { return this._store.streamStatus; }

  start(): void {
    if (this._disposed) return;
    this._connect();
  }

  dispose(): void {
    this._disposed = true;
    this._clearReconnectTimer();
    this._req?.destroy();
    this._req = null;
    this._store.reset();
    this.removeAllListeners();
  }

  private _connect(): void {
    if (this._disposed) return;

    const headers: Record<string, string> = {
      'Authorization': `Bearer ${this._token}`,
      'Accept': 'text/event-stream',
      'Host': `127.0.0.1:${this._port}`,
      'Cache-Control': 'no-store',
      'X-Request-ID': crypto.randomUUID(),
    };

    if (this._store.lastEventId !== null) {
      headers['Last-Event-ID'] = String(this._store.lastEventId);
    }
    if (this._store.sessionId !== null) {
      headers['X-Backend-Session-Id'] = this._store.sessionId;
    }

    this._store.setStatus('connecting');
    this.emit('status-change', 'connecting');

    const parser = new SseLineParser();

    const req = http.request(
      { hostname: '127.0.0.1', port: this._port, path: SSE_PATH, method: 'GET', headers },
      (res) => {
        if (this._disposed) { res.destroy(); return; }

        if (res.statusCode !== 200) {
          res.destroy();
          this._scheduleReconnect();
          return;
        }

        this._store.setStatus('connected');
        this.emit('status-change', 'connected');
        this._reconnectCount = 0;

        res.setEncoding('utf8');

        let noDataTimer: ReturnType<typeof setTimeout> | null = null;
        const resetNoDataTimer = () => {
          if (noDataTimer) clearTimeout(noDataTimer);
          noDataTimer = setTimeout(() => {
            if (!this._disposed) {
              res.destroy();
              this._scheduleReconnect();
            }
          }, STREAM_TIMEOUT_MS);
        };
        resetNoDataTimer();

        res.on('data', (chunk: string) => {
          if (this._disposed) return;
          resetNoDataTimer();

          const events = parser.feed(chunk);
          for (const evt of events) {
            if (evt === 'heartbeat') continue;
            const envelope = parseSseEvent(evt);
            if (envelope === null) continue;

            if (envelope.event_type === 'stream.reset') {
              this._store.reset();
              this.emit('reset');
              return;
            }

            if (evt.id) {
              try {
                const id = parseInt(evt.id, 10);
                this._store.applyEvent(id, envelope.backend_session_id);
              } catch { /* ignore */ }
            }

            this.emit('event', envelope);
          }
        });

        res.on('end', () => {
          if (noDataTimer) clearTimeout(noDataTimer);
          if (!this._disposed) this._scheduleReconnect();
        });

        res.on('error', () => {
          if (noDataTimer) clearTimeout(noDataTimer);
          if (!this._disposed) this._scheduleReconnect();
        });
      }
    );

    req.on('error', () => {
      if (!this._disposed) this._scheduleReconnect();
    });

    req.end();
    this._req = req;
  }

  private _scheduleReconnect(): void {
    if (this._disposed) return;
    if (this._reconnectCount >= MAX_RECONNECT_ATTEMPTS) {
      this._store.setStatus('degraded');
      this.emit('status-change', 'degraded');
      return;
    }

    const delay = RECONNECT_DELAYS_MS[this._reconnectCount] ?? 1000;
    this._reconnectCount++;

    this._reconnectTimer = setTimeout(() => {
      if (!this._disposed) this._connect();
    }, delay);
  }

  private _clearReconnectTimer(): void {
    if (this._reconnectTimer !== null) {
      clearTimeout(this._reconnectTimer);
      this._reconnectTimer = null;
    }
  }
}
