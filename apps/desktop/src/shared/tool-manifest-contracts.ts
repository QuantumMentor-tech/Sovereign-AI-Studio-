export interface ToolVersionRecord {
  tool_version_id: string;
  tool_id: string;
  version: string;
  protocol_version: string;
  manifest_json: string;
  manifest_checksum: string;
  status: string;
  created_at: string;
  superseded_at: string | null;
}
