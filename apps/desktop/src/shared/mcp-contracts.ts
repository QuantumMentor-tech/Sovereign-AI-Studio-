export type McpTransportType = "stdio-sandboxed" | "https-remote" | "test-in-memory";

export interface McpServerRecord {
  mcp_server_id: string;
  display_name: string;
  description: string;
  protocol_version: string;
  transport_type: McpTransportType;
  trust_state: string;
  lifecycle_state: string;
  capabilities: Record<string, unknown>;
  tool_count: number;
  resource_count: number;
  prompt_count: number;
  permission_profile: string[];
  sandbox_profile: string;
  remote_origin: string | null;
  revision: number;
  created_at: string;
  updated_at: string;
  last_connected_at: string | null;
}

export interface McpNormalizedToolRecord {
  normalized_tool_id: string;
  mcp_server_id: string;
  remote_tool_name: string;
  description: string;
  input_schema: Record<string, unknown>;
  risk_level: string;
  required_permissions: string[];
  enabled: boolean;
  created_at: string;
}

export interface McpNormalizedResourceRecord {
  resource_id: string;
  mcp_server_id: string;
  uri: string;
  name: string;
  resource_class: string;
  mime_type: string | null;
  created_at: string;
}

export interface McpNormalizedPromptRecord {
  prompt_id: string;
  mcp_server_id: string;
  name: string;
  description: string;
  arguments: Array<Record<string, unknown>>;
  untrusted_external: boolean;
  created_at: string;
}
