# URL, DNS, IP, and Redirect Policy

1. **URL Normalization**: Max 4,096 chars; strips fragments; rejects NUL/control characters and `user:pass@` credentials; normalizes scheme, IDNA hostname, dot segments, and empty path (`/`).
2. **Hostname Policy**: Rejects `localhost`, `localhost.localdomain`, `*.local`, `*.internal`, single-label hostnames, wildcards, and direct numeric/obfuscated IP URLs.
3. **IP Policy**: Rejects loopback, RFC1918 private IPv4, unique-local IPv6 (`fc00::/7`), link-local (`169.254.0.0/16`, `fe80::/10`), cloud metadata (`169.254.169.254`), CGNAT (`100.64.0.0/10`), documentation/benchmark/multicast/reserved ranges, and IPv4-mapped IPv6 (`::ffff:127.0.0.1`).
4. **DNS Rebinding**: Resolves bounded answers, rejects mixed public+private sets, caches briefly (30s) with revalidation, and connects directly to the validated IP.
5. **Redirects**: Maximum 5 hops; every hop re-runs full URL, scheme, hostname, DNS, IP, and port validation.
