# ADR-005: Model Runtime Abstraction

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

Sovereign AI Studio must support multiple local model formats (GGUF, SafeTensors, PyTorch),
multiple runtime backends (llama.cpp-compatible, Transformers-compatible, NanoText-Core via
ForgeMind), and optional external LLMs — all through a single consistent interface. No
agent should depend on a specific runtime.

## Decision

Use a **provider-neutral model runtime adapter interface**. Every model runtime — local or
external — implements the same contract. Sovereign Core routes to runtimes without knowing
their implementation details.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Direct llama.cpp calls in agent code | Couples agent to runtime; breaks when runtime changes |
| HuggingFace-only local models | Excludes GGUF/quantized models; requires full precision |
| Single bundled runtime | Limits hardware compatibility; makes runtime updates coupled to platform updates |
| LangChain or similar orchestration framework | Adds an opinionated dependency that may conflict with Sovereign Core's design |

## Benefits

- Model runtimes are independently replaceable
- Agents and orchestration code never change when a new runtime is added
- Enables A/B testing between runtimes without code changes
- Supports phased rollout of new runtime implementations
- Enables quarantine and rollback of individual models without affecting the platform

## Model Types Supported

- Local text-generation models (GGUF, SafeTensors, PyTorch)
- Local embedding models
- Local rerankers
- NanoText-Core scratch models (via ForgeMind compatibility adapter)
- External text models (via provider gateway)
- Fine-tuned specialist models
- Adapter-based models (LoRA, QLoRA — future)

## Interface Contract

See `MODEL_AND_PROVIDER_ARCHITECTURE.md` for the full interface specification including
discover, register, validate, load, unload, generate, stream, cancel, count_tokens,
estimate_context_use, report_capabilities, report_resources, report_health, benchmark,
quarantine, and deregister.

## Security Implications

Model files must be hash-verified before loading. Quarantine must prevent loading of
flagged models. `weights_only=True` must be used for PyTorch checkpoints to prevent
arbitrary code execution via pickle deserialization (addresses ARCH-RISK-011).

## Validation Plan

- Phase 5: Verify at least one local runtime passes the model adapter contract tests
- Phase 5: Verify model load/unload cycle works without memory leaks
- Phase 5: Verify cancellation of active generation works
- Phase 14: Verify NanoText-Core runtime works via ForgeMind adapter

## Revisit Conditions

- A new model format or runtime emerges that cannot be adapted to the existing interface
- Interface version must be bumped with backward-compatible migration
