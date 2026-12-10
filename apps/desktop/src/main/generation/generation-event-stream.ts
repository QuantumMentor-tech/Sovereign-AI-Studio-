/**
 * Electron-main authenticated SSE client for /api/v1/generations/events — Step 36.
 * Loopback 127.0.0.1 only. Bearer token in header only. Reconnects with Last-Event-ID.
 */
import * as http from 'node:http';
import type { GenerationEventEnvelope } from '../../shared/generation-contracts.js';
import { BoundedGenerationSseParser } from './generation-event-parser.js';
import { GenerationEventStore } from './generation-event-store.js';

export interface GenerationStreamConfig {
  readonly port: number;
  readonly token: string;
}

export class GenerationEventStreamClient {
  private readonly parser = new BoundedGenerationSseParser();
  private readonly store = new GenerationEventStore();
  private activeReq: http.ClientRequest | null = null;
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private stopped = false;

  constructor(
    private readonly getConfig: () => GenerationStreamConfig | null,
    private readonly onEvent: (event: GenerationEventEnvelope) => void,
  ) {}

  start(): void {
    this.stopped = false;
    this.connect();
  }

  stop(): void {
    this.stopped = true;
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    if (this.activeReq) {
      this.activeReq.destroy();
      this.activeReq = null;
    }
    this.parser.reset();
    this.store.reset();
  }

  private connect(): void {
    if (this.stopped) return;
    const cfg = this.getConfig();
    if (!cfg) {
      this.scheduleReconnect();
      return;
    }

    const headers: Record<string, string> = {
      Authorization: `Bearer ${cfg.token}`,
      Host: '127.0.0.1',
      Accept: 'text/event-stream',
    };
    const lastId = this.store.getLastEventId();
    if (lastId > 0) headers['Last-Event-ID'] = String(lastId);
    const sessionId = this.store.getBackendSessionId();
    if (sessionId) headers['X-Backend-Session-ID'] = sessionId;

    const req = http.request(
      { hostname: '127.0.0.1', port: cfg.port, path: '/api/v1/generations/events', method: 'GET', headers },
      (res) => {
        if (res.statusCode !== 200) {
          res.resume();
          this.scheduleReconnect();
          return;
        }
        res.setEncoding('utf8');
        res.on('data', (chunk: string) => {
          try {
            const events = this.parser.feed(chunk);
            for (const ev of events) {
              const { forward, flushPending } = this.store.accept(ev);
              if (flushPending) {
                const drained = this.store.drainPending(ev.generation_run_id);
                if (drained) this.onEvent(drained);
              }
              if (forward) this.onEvent(forward);
            }
          } catch {
            this.parser.reset();
            req.destroy();
          }
        });
        res.on('end', () => {
          this.activeReq = null;
          this.scheduleReconnect();
        });
      },
    );
    req.on('error', () => {
      this.activeReq = null;
      this.scheduleReconnect();
    });
    this.activeReq = req;
    req.end();
  }

  private scheduleReconnect(): void {
    if (this.stopped || this.reconnectTimer) return;
    this.reconnectTimer = setTimeout(() => {
      this.reconnectTimer = null;
      this.connect();
    }, 1_000);
  }
}
