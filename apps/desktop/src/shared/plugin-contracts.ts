export interface PluginPackageRecord {
  plugin_id: string;
  display_name: string;
  description: string;
  publisher: string;
  license: string;
  runtime_type: string;
  signature_state: string;
  state: string;
  package_checksum: string;
  manifest_checksum: string;
  current_version: string;
  risk_level: string;
  permissions: string[];
  sandbox_profile: string;
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface PluginVersionRecord {
  plugin_version_id: string;
  plugin_id: string;
  implementation_version: string;
  package_checksum: string;
  manifest_checksum: string;
  permissions: string[];
  installed_at: string;
}
