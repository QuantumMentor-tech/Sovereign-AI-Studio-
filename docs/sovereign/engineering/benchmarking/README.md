# Model Benchmarking and Resource Estimation — Step 37

This directory documents the Phase 6, Step 37 local benchmarking, resource observation, calibration, and comparison architecture for Sovereign AI Studio.

## Key Guarantees
- **Operational performance only**: Measures responsiveness, throughput, startup cost, resource use, and cancellation responsiveness.
- **No quality scoring**: Never scores intelligence, truthfulness, reasoning, alignment, or subjective quality.
- **Zero prompt/output persistence**: Fixed local prompts are stored in code; generated outputs are validated structurally and discarded immediately.
- **Hardware privacy**: Stores only coarse core/memory buckets and resource tiers — never hardware serials, GPU UUIDs, or machine GUIDs.
- **Local-only**: No result uploads, no public leaderboards, no external network calls.
