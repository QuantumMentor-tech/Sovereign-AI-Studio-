# Static Fetch and Rendered Browser Architecture

- **`static-fetch` (Active Default)**: Bounded Python HTTP/HTTPS adapter (`StaticFetchAdapter`) with pinned IP socket connection, strict TLS, non-executing `HTMLParser`, and no JavaScript execution.
- **`rendered-browser` (Unavailable by Default)**: `RenderedBrowserAdapter.probe()` reports `available: false` unless a verified isolated browser engine with disabled downloads, ephemeral profile, and subresource network interception is installed.
