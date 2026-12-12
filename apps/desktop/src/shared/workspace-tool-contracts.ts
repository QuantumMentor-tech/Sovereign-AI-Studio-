export interface WorkspaceQuarantineItemRecord {
  quarantine_id: string;
  workspace_root_id: string;
  original_relative_path: string;
  item_kind: string;
  content_sha256: string;
  byte_size: number;
  state: string;
  quarantined_at: string;
  restored_at: string | null;
}
