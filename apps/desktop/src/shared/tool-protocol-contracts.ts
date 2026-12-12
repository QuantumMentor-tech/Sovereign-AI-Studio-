export interface ToolProtocolInfo {
  tool_protocol_version: string;
  supported_major: number;
  active_executor_kinds: string[];
  active_permissions: string[];
}
