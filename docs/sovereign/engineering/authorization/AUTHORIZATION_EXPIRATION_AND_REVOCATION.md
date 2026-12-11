# Authorization Expiration and Revocation (Step 48)

- **Default TTLs**: Low-risk local: 15 min (`900s`); External: 10 min (`600s`); High-risk: 5 min (`300s`).
- **Invalidation**: Expiration, Emergency Stop, disabled agent, or policy version change immediately invalidates active unused grants.
- **Revocation**: Preserves historical records in `sovereign_authorization_revocations`.
