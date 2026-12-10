# Model Benchmark Architecture

## Overview
- **Backend package**: `services/sovereign-backend/src/sovereign_backend/benchmarking/`
- **Production task**: `models.benchmark-profile` (v1.0)
- **Migration**: `v0012_model_benchmarking.py` (Schema Version 12)
- **Concurrency**: `MAX_CONCURRENT_BENCHMARKS = 1`, reserving `RuntimeCoordinator` so interactive generation and benchmarking never collide.
- **IPC Boundary**: Electron main (`BackendBenchmarkClient`) communicates with FastAPI over loopback using the main-only Bearer token; preload exposes `window.sovereign.benchmarks`.
