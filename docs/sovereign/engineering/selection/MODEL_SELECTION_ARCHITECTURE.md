# Model Selection Architecture (Step 47)

1. Validate approved plan, current plan revision, enabled agent, and assigned compatible skill.
2. Discover local model profiles and external provider metadata (never loading models or activating credentials).
3. Evaluate capability match, context fit, resource fit, provider fit, privacy fit, and cost fit.
4. Score eligible candidates (`0–100`) and build a bounded ordered fallback route (`<= 4` targets).
5. Transition decision to `awaiting-permission-review` / `approved-for-gating` with 15-minute TTL.
