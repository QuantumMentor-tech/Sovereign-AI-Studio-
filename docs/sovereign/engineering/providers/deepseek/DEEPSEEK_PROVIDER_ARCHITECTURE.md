# DeepSeek Provider Architecture

`DeepSeekProviderAdapter` implements `BaseProviderAdapter` and registers in `build_default_provider_registry()`.
Supports dynamic model discovery (15-min cache with stale fallback), thinking-mode mapping (`disabled`, `provider-default`, `enabled` with optional `high`/`maximum` effort), and strict reasoning-content discard.
