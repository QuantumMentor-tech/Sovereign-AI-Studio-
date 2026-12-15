export interface ExtensionAuditEventRecord {
  audit_event_id: string;
  event_type: string;
  subject_kind: string;
  subject_id: string;
  metadata: Record<string, unknown>;
  created_at: string;
}

export interface ExtensionQuarantineRecord {
  quarantine_id: string;
  subject_kind: string;
  subject_id: string;
  display_name: string;
  reason: string;
  signature_state: string;
  validation_failures: string[];
  requested_permissions: string[];
  package_checksum: string;
  status: string;
  created_at: string;
}
