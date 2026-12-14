export type FormatCapabilityState =
  | "available"
  | "read-only"
  | "write-proposal"
  | "metadata-only"
  | "unavailable"
  | "invalid"
  | "disabled";

export interface FormatCapabilityRecord {
  format_id: string;
  category: string;
  capability_state: FormatCapabilityState;
  parser_name: string;
  supports_read: boolean;
  supports_write_proposal: boolean;
  policy_version: string;
}

export interface InspectProductivityRequest {
  workspace_root_id: string;
  relative_path: string;
}

export interface TransformationProposalRecord {
  transformation_id: string;
  workspace_root_id: string;
  target_relative_path: string;
  category: string;
  target_format: string;
  operations: Array<Record<string, unknown>>;
  safe_preview: Record<string, unknown>;
  content_digest: string;
  estimated_output_size: number;
  warnings: string[];
  state: string;
  workspace_proposal_id: string | null;
  expires_at: string;
  revision: number;
  created_at: string;
  updated_at: string;
}
