export type BrowserMode = "static-fetch" | "rendered-browser";

export type BrowserSessionState =
  | "created"
  | "validating"
  | "active"
  | "cancelling"
  | "cancelled"
  | "completed"
  | "failed"
  | "timed-out";

export interface UrlInspectionResult {
  valid: boolean;
  normalized_url: string | null;
  display_url: string | null;
  hostname: string | null;
  scheme: string | null;
  port: number | null;
  http_warning: boolean;
  blocked_reason: string | null;
  policy_version: string;
  cookie_policy: string;
  download_policy: string;
  javascript_policy: string;
  max_redirects: number;
}

export interface BrowserSessionRecord {
  browser_session_id: string;
  mode: BrowserMode;
  trace_id: string | null;
  execution_run_id: string | null;
  authorization_grant_id: string;
  state: BrowserSessionState;
  request_count: number;
  origin_count: number;
  max_pages: number;
  max_origins: number;
  started_at: string;
  updated_at: string;
  completed_at: string | null;
  revision: number;
}
