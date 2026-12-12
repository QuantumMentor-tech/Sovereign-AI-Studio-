# Execution Architecture (Step 49)

Sovereign Core executes only approved plans (`state == "approved"`) whose steps have current Step 47 selection decisions, enabled Step 46 agents/skills, and active single-use Step 48 authorization grants.

## Runtime Boundary
1. `run_preflight` validates plan approval, topological dependency ordering, supported execution kinds (`local-model`, `external-provider`, `deterministic`, `human-checkpoint`), and active grants.
2. `consume_grant_for_step` atomically marks each single-use grant `consumed` before any step runs.
3. Steps execute sequentially via `ExecutionCoordinator`.
4. Unsupported kinds (`shell`, `file-write`, `web-research`, `agent-delegation`, `parallel-agent`, etc.) are rejected in preflight.
