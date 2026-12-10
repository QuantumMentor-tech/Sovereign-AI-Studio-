# Gemini Error Mapping

Maps HTTP status codes and Gemini `error.status` / `details[].reason` to the 13 canonical `ProviderErrorCategory` values (`provider-authentication-failed`, `provider-permission-denied`, `provider-model-not-found`, `provider-rate-limited`, `provider-quota-exhausted`, `provider-content-blocked`, `provider-invalid-request`, `provider-timeout`, `provider-unavailable`, `provider-protocol-error`, `provider-response-too-large`, `provider-stream-interrupted`, `provider-internal-error`) without exposing raw response bodies or credentials.
