# Compatible Provider Network Security

- HTTPS only, no userinfo, no query strings, no fragments, no paths, no wildcards, no numeric IPs, no `localhost`/`*.local`.
- Pre-connection DNS resolution via `CompatibleNetworkGuard` validates every returned IP against loopback, private IPv4/IPv6, link-local, metadata (`169.254.169.254`, `fd00:ec2::254`), benchmark, documentation, multicast, and reserved ranges.
- TLS certificate and hostname verification always enabled.
- Redirects disabled (`provider-redirect-rejected`).
