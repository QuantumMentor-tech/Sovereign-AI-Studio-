# Extension Audit and Quarantine

- **Audit (`sovereign_extension_audit_events`)**: Records metadata-only lifecycle events (registration, validation, connection, installation, enablement, disablement, revocation, crash, quarantine, update, uninstall). Never stores raw credentials, full inputs/outputs, or private paths.
- **Quarantine (`sovereign_extension_quarantine_records`)**: Isolates unsigned/invalid packages and repeatedly crashing plugins so they cannot be enabled or executed.
