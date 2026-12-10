# Generation Cancellation Policy

**Phase 6, Step 36**

## 1. States & Transitions

States: `queued`, `preparing`, `streaming`, `cancelling`, `completed`, `cancelled`, `failed`, `timed-out`.
A `completed` generation never transitions to `cancelled`. Cancellation is idempotent for terminal states.

## 2. Cancellation Behavior

- `queued`: removed logically, marked `cancelled` without starting runtime preparation.
- `preparing` / `streaming`: transitions to `cancelling`, signals `GenerationCancellationContext`, terminates owned `llama.cpp` child or interrupts `Transformers` stopping criteria, disposes resources, and marks `cancelled`.
- Cancelled partial output is never persisted as a committed assistant message; temporary UI output is labelled `Not saved`.
