/**
 * Compatible OpenAI-format provider contracts — Step 42.
 * Renderer never receives credentials, resolved IP addresses, or raw reasoning content.
 */

export interface CompatibleModelAllowlistEntry {
  allowlist_id: string;
  compatible_provider_id: string;
  model_id: string;
  enabled: boolean;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface CompatibleProviderRecord {
  compatible_provider_id: string;
  display_name: string;
  base_url: string;
  hostname: string;
  enabled: boolean;
  credential_configured: boolean;
  availability_state: string;
  last_probe_at: string | null;
  last_probe_error_code: string | null;
  status: 'active' | 'archived';
  revision: number;
  created_at: string;
  updated_at: string;
  archived_at: string | null;
  allowlist: CompatibleModelAllowlistEntry[];
}

export interface CompatibleProviderCreateRequest {
  display_name: string;
  base_url: string;
}

export interface CompatibleProviderUpdateRequest {
  display_name?: string;
  base_url?: string;
  enabled?: boolean;
  expected_revision?: number;
}
