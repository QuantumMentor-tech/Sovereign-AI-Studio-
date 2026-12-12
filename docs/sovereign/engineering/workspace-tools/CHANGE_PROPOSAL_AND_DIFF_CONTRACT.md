# Change Proposal and Diff Contract

- Two-phase mutations: `Propose` (validates paths, digests, generates unified diff, expires in 15m, zero disk mutations) -> `Approve` -> `Apply`.
- Internal bounded patch parser (`<= 20` files, `<= 512 KiB` patch, no binary/rename/mode-change headers).
