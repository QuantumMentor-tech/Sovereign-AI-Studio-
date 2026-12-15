# Plugin Manifest Contract

- Requires lowercase reverse-domain `plugin_id`, `display_name`, `publisher`, `manifest_version`, `implementation_version`, `runtime_type`, and `permissions`.
- Rejects prohibited keys (`renderer_bundle`, `ui_components`, `electron_preload`, `in_process_module`, `install_hook`).
- Computes canonical SHA-256 `manifest_checksum`.
