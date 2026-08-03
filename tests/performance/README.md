# tests/performance/

> **Purpose:** Performance and resource benchmarks across Sovereign AI Studio components
> **Status:** Test Boundary Reserved
> **Owner Phase:** Phase 15-17 (benchmarking and hardening)

---

## Purpose

Performance tests in this directory measure and track resource use, latency, and
throughput across Sovereign AI Studio components. These benchmarks establish baselines
for regression detection and hardware-tier targeting.

## Planned Benchmark Categories

- Desktop application cold and warm startup time
- Local Python backend startup and readiness time
- Local model load time (by model size tier)
- Time to first token (by model and hardware tier)
- Token generation throughput (tokens per second)
- Application memory use at idle and under load
- GPU memory use during active generation
- Idle CPU use with no active tasks
- SQLite database query latency (typical operations)
- Knowledge search latency (RAG query on moderate collection)
- Agent planning latency (task submission to first action)
- Tool startup latency
- ForgeMind adapter overhead (vs. direct ForgeMind call)

## Current State

No performance benchmarks exist. Test boundary reserved in Phase 2 Step 7.
