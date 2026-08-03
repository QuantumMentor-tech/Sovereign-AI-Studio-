# ADR-006: Agent Orchestration

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

Sovereign AI Studio requires a central orchestration layer (Sovereign Core) to classify
user intent, plan tasks, enforce policies, route to agents and models, execute plans, and
handle recovery. The orchestration must be testable, replaceable at each stage, and avoid
becoming a monolithic class.

## Decision

Implement **Sovereign Core as a group of decomposed, replaceable services**: Request Intake,
Intent Classifier, Planner, Policy Engine, Router, Confidence Evaluator, Executor, Validator,
Recovery Manager, and Audit Recorder. Each service has a defined contract and can be tested
and replaced independently.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Monolithic orchestrator class | Hard to test individual behaviors; becomes God Object over time |
| LangChain / LangGraph | Opinionated framework that would conflict with Sovereign's specific policy, approval, and audit requirements |
| LlamaIndex | Focused on RAG; doesn't cover full orchestration, policy, and approval model |
| Event-driven choreography (no central coordinator) | Approval gates and sequential task plans require a coordinator |

## Benefits

- Each service independently testable
- Service boundaries enable future replacement or upgrade of individual components
- Policy enforcement is its own service — not embedded in business logic
- Audit recording is decoupled from execution
- Recovery is handled separately from execution
- Approval gates can be inserted at the Planner level without changing Executor

## Agent Manifest Strategy

Every agent is a versioned manifest package, not a monolithic agent class. This means:
- Agent behavior is declarative (intents, tools, policies, instructions)
- Agents can be updated by replacing their manifest and instruction files
- Evaluation suites are associated with manifests, not with code
- Manifests are versioned and compatible with the agent registry schema

## Validation Plan

- Phase 6: Each Sovereign Core service has its own unit test suite
- Phase 6: Integration tests verify the full request → response flow
- Phase 10: End-to-end tests verify approval gates fire on configured risk actions
- Phase 10: Agent isolation test confirms one agent cannot access another's memory

## Revisit Conditions

- Service decomposition causes unnecessary overhead for simple chat requests
  (consider lightweight fast-path for simple, low-risk requests)
- A future standard for agent orchestration (e.g., A2A protocol) requires architectural alignment
