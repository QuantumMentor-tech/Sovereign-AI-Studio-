export interface ExtensionPoliciesSummary {
  framework_version: string;
  supported_mcp_versions: string[];
  available_plugin_runtimes: string[];
  sampling_enabled: boolean;
  automatic_resource_ingestion: boolean;
  renderer_plugin_injection: boolean;
  in_process_plugins: boolean;
  plugins_enabled_by_default: boolean;
}

export interface PluginPackageSelection {
  selection_token: string;
  safe_filename: string;
  size_bytes: number;
  expires_at: string;
}
