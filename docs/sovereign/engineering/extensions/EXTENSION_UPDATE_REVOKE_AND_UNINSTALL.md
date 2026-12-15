# Extension Update, Revoke, and Uninstall

- **Manual Local Update**: Diffs old vs. new permissions; any added permission requires explicit `approve_permission_expansion=True`. Updated versions install `disabled`.
- **Disable & Revoke**: Immediately revokes all active extension permissions and marks the extension `disabled` or `revoked`.
- **Uninstall**: Revokes permissions, marks `uninstalled`, and preserves metadata-only audit history.
