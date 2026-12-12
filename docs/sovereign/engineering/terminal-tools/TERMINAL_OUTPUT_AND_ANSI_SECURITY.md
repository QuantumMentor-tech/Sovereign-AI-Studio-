# Terminal Output and ANSI Security

- Strips OSC, DCS, CSI, and control characters before display/persistence.
- Redacts high-confidence credential patterns (`sk-...`, `AIza...`, `Bearer ...`).
- Retained output bounds: `1 MiB` stdout, `512 KiB` stderr.
