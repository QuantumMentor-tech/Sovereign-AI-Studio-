export interface ExtensionPermissionGrantRecord {
  grant_id: string;
  subject_kind: string;
  subject_id: string;
  permission_name: string;
  scope: Record<string, unknown>;
  granted: boolean;
  expires_at: string | null;
  revoked_at: string | null;
  created_at: string;
}
