# Private Delta Retention Policy

**Phase 6, Step 36**

- Retention is memory-only and resets on backend restart.
- Limits: max `4` active streams, max `512` delta events per generation, max `1 MiB` delta bytes per generation, `5`-minute post-completion recovery lifetime.
- Oldest private delta events are evicted first; delta text is never written to logs, generic job-event history, or SQLite.
