# Sovereign AI Studio Product Principles

> **Document type:** Binding product principles
> **Status:** Confirmed for Phase 1 Step 3
> **Applies to:** All future Sovereign AI Studio implementation phases

These principles are numbered for stable reference. Each principle defines its meaning,
required behavior, forbidden behavior, and a future verification method. All Sovereign AI
Studio implementation work must comply with these principles. A principle may only be revised
through an explicit project-owner decision recorded in `DECISION_LEDGER.md`.

---

## Principle 1 — Local First, Not Local Only

**Meaning:**
Local processing is the preferred default for all tasks. External services are opt-in and
governed, not opt-out and automatic.

**Required behavior:**
- The platform must be operable without any external network connection for core features.
- External provider use must require explicit user configuration and per-request awareness.
- Local-only mode must be available and functional.
- Local model capabilities must be prioritized in routing decisions.

**Forbidden behavior:**
- Silently routing tasks to external providers when a local model could handle them.
- Requiring a network connection for core offline features to function.
- Removing or degrading local-only mode without project-owner approval.
- Presenting external model responses as locally generated.

**Verification method:**
Functional tests confirming the platform operates without network access. Audit logs showing
routing decisions and their justification. User-facing display of when external services are used.

---

## Principle 2 — Human Authority Above Agent Autonomy

**Meaning:**
The user is the final decision-maker. Agents assist and recommend — they do not act
autonomously on consequential tasks without explicit approval.

**Required behavior:**
- Approval gates must be implemented for consequential or irreversible actions.
- Users must be able to cancel in-progress operations.
- An emergency stop mechanism must exist.
- Agent capabilities must be bounded and reviewable.

**Forbidden behavior:**
- Executing file writes, code deployments, external transfers, or account actions without
  user approval.
- Removing approval gates to make workflows faster without project-owner consent.
- Hiding agent actions from the user to reduce perceived friction.

**Verification method:**
Integration tests confirming approval gates fire before consequential actions. User-facing
audit history showing agent actions. Emergency stop tested on every release.

---

## Principle 3 — No Silent Cloud Transfer

**Meaning:**
User data, prompts, files, and conversation history must not leave the local machine without
the user's explicit knowledge at the time of transfer.

**Required behavior:**
- All external transfers must be visibly indicated to the user before they occur.
- External provider calls must be logged in the audit history.
- Sensitive data must trigger additional confirmation before transfer.
- Privacy policy checks must run before any outbound data transfer.

**Forbidden behavior:**
- Sending user content to external services without user awareness.
- Logging external transfers without displaying them to the user.
- Using conversation data for external model improvement without explicit consent.
- Caching or forwarding data to third parties in the background.

**Verification method:**
Network traffic tests confirming no outbound calls in local-only mode. Code review of all
external provider integration paths. User-facing transfer notification tests.

---

## Principle 4 — One Model Does Not Equal Every Profession

**Meaning:**
A single local SLM cannot reliably serve as a simultaneous expert in software engineering,
medicine, law, finance, creative writing, marketing, and every other domain. The platform
must not present it as such.

**Required behavior:**
- Specialist agents must be used for domain-specific tasks.
- Each specialist must have bounded scope, relevant instructions, and appropriate tools.
- Agents must acknowledge the limits of their competence.
- High-risk domain restrictions must be enforced.

**Forbidden behavior:**
- Presenting a single local SLM as universally expert across all professional domains.
- Suppressing uncertainty signals to make responses appear more confident.
- Removing specialist boundaries to simplify the agent architecture.
- Claiming professional licensure that the agent does not hold.

**Verification method:**
Specialist agent scope tests. Domain-boundary enforcement tests. Evaluation suites per
specialist showing accuracy within scope and appropriate refusal outside scope.

---

## Principle 5 — Specialist Capability Must Be Evaluated

**Meaning:**
Specialist agents must be measured against defined criteria before being presented as capable.
Claims of competence must be backed by evidence.

**Required behavior:**
- Each specialist agent must have at least one evaluation suite.
- Evaluation results must be recorded and versioned.
- Agent capability claims must match evaluation evidence.
- Regression in specialist capability must block promotion.

**Forbidden behavior:**
- Releasing a specialist agent without any evaluation baseline.
- Suppressing evaluation results that show regression.
- Claiming a specialist performs well without supporting evidence.
- Promoting a model update without re-running evaluations.

**Verification method:**
Automated evaluation pipelines per specialist. Evaluation reports stored alongside model
checkpoints. CI checks blocking promotion on evaluation failure.

---

## Principle 6 — External LLMs Are Optional Teachers and Fallbacks

**Meaning:**
External LLM providers are useful for difficult tasks, evaluation, and model improvement.
They are never a mandatory dependency for core platform operation.

**Required behavior:**
- The platform must function fully without any external provider configured.
- External providers must be optional, configurable, and replaceable.
- External LLM use must be visible to the user.
- Switching providers must not require rebuilding the platform.

**Forbidden behavior:**
- Hard-coding a dependency on any specific external LLM provider.
- Presenting external LLM responses as locally generated.
- Using external providers without the user's knowledge.
- Requiring external provider access for the platform to start or operate in local-only mode.

**Verification method:**
Integration tests confirming full functionality without any external provider configured.
Provider abstraction tests ensuring provider replacement does not break core workflows.

---

## Principle 7 — Approved Data Only for Model Improvement

**Meaning:**
Training data must come only from sources that have been explicitly reviewed and approved.
Conversation data, user documents, and agent outputs are not training data by default.

**Required behavior:**
- Explicit human approval is required at each stage of the training data pipeline.
- Training datasets must be versioned and reviewable.
- Training examples must be inspectable and deletable by the user.
- Model improvement must be traceable to approved training data.

**Forbidden behavior:**
- Automatically adding conversation data to training datasets.
- Using external LLM responses as ground truth without human review.
- Bypassing the approval stage to accelerate training.
- Silently fine-tuning a model on user data.

**Verification method:**
Audit trail for every training example from source to approval to dataset inclusion.
Tests confirming that no conversation data enters the training pipeline without explicit
approval. Regular review of training dataset provenance.

---

## Principle 8 — Preserve ForgeMind Studio and NanoText-Core

**Meaning:**
ForgeMind Studio and NanoText-Core are the preserved legacy foundation. They must remain
functional, identifiable, and accessible throughout Sovereign AI Studio's development.

**Required behavior:**
- ForgeMind Studio source code must remain intact and working.
- NanoText-Core architecture, training pipeline, and inference must remain functional.
- The `forgemind-legacy-v0.1.0` baseline tag must remain a reliable reference point.
- Model Lab capabilities must be verified before and after every migration step.

**Forbidden behavior:**
- Deleting or renaming ForgeMind Studio or NanoText-Core files without a formal migration plan.
- Silently changing ForgeMind CLI behavior, config schemas, checkpoint formats, or shard formats.
- Breaking existing ForgeMind tests without fixing them.
- Presenting ForgeMind as deprecated or discarded.

**Verification method:**
The existing ForgeMind test suite must continue to pass throughout Sovereign development.
The baseline tag must remain valid. Compatibility contract (`docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`)
must be honored until formally superseded.

---

## Principle 9 — Compatibility Changes Must Be Deliberate

**Meaning:**
Breaking changes to preserved interfaces, schemas, and formats require a formal, documented,
and approved migration process. Silent breaking changes are forbidden.

**Required behavior:**
- Any breaking change must be documented before implementation.
- A migration proposal, impact analysis, versioned schema, compatibility tests, and
  rollback path are required.
- User approval is required for breaking changes to preserved formats.
- Changelog entries must record all breaking changes with version and date.

**Forbidden behavior:**
- Silently changing checkpoint schemas, tokenizer formats, shard formats, or config schemas.
- Removing CLI commands without a deprecation period and migration guide.
- Renaming public functions, classes, or interfaces without updating all consumers.
- Deleting tests that verify backward compatibility.

**Verification method:**
Automated compatibility tests between baseline and current state. Changelog audit on every
release. Code review for schema changes.

---

## Principle 10 — Tools Must Follow Least Privilege

**Meaning:**
Each agent receives the minimum tool permissions required for its defined role. No agent
receives unrestricted access to the operating system, file system, network, or external accounts.

**Required behavior:**
- Tool permissions must be defined per agent, not globally.
- Permission scopes must be reviewed and approved before deployment.
- Tools must operate within their declared scope.
- Attempts to exceed declared tool permissions must be blocked and logged.

**Forbidden behavior:**
- Granting an agent unrestricted file system, network, or account access.
- Silently expanding an agent's tool permissions without user awareness.
- Allowing tools to spawn arbitrary subprocesses without permission checks.
- Hardcoding broad permission grants to simplify development.

**Verification method:**
Permission manifests per agent. Integration tests confirming scope enforcement. Security
review of tool permission grants on every release.

---

## Principle 11 — Every Risky Action Needs Visibility

**Meaning:**
Consequential actions — file writes, external transfers, code execution, message sending,
model promotion, account actions — must be visible to the user before or at the moment of
execution.

**Required behavior:**
- Risky actions must display a preview or notification before execution.
- Audit logs must record all significant agent actions.
- The user must be able to identify what happened, when, and which agent caused it.

**Forbidden behavior:**
- Silently executing file modifications without user awareness.
- Hiding audit events to reduce noise.
- Batching multiple risky actions behind a single unlabeled approval.

**Verification method:**
Audit log completeness tests. User-facing action preview tests. Security review of all
action paths for hidden side effects.

---

## Principle 12 — Automation Must Be Reversible

**Meaning:**
Wherever feasible, automated actions must be undoable. The platform must support rollback
of agent-initiated file changes, model promotions, memory updates, and configuration changes.

**Required behavior:**
- Rollback mechanisms must be implemented for file changes, model versions, and memory.
- Irreversible actions must require additional confirmation.
- The user must be able to restore previous states.

**Forbidden behavior:**
- Designing irreversible workflows without explicit warning.
- Removing rollback capability to simplify implementation.
- Applying changes destructively when non-destructive alternatives exist.

**Verification method:**
Rollback tests for all automated action types. User-facing rollback UI tested on every release.

---

## Principle 13 — Memory Must Be User Controlled

**Meaning:**
The user decides what is remembered, what is forgotten, and what context is visible to agents.
The platform does not store long-term memory without explicit user action.

**Required behavior:**
- Long-term memory, project memory, and knowledge collections are opt-in.
- Users can inspect, edit, and delete any stored memory or context.
- Memory contents must not be sent externally without user approval.
- Memory deletion must be immediate and complete.

**Forbidden behavior:**
- Automatically persisting conversation history as long-term memory.
- Sharing memory contents with external providers without user knowledge.
- Making memory deletion difficult or incomplete.
- Using stored memory to build user profiles for commercial purposes.

**Verification method:**
Memory deletion tests confirming complete removal. Tests confirming memory is not persisted
without user action. Privacy audit of memory handling on every release.

---

## Principle 14 — Security Must Be Designed In

**Meaning:**
Security is not a feature added at the end. Input validation, output sanitization,
permission enforcement, and threat modeling are part of every implementation phase.

**Required behavior:**
- Threat modeling must be performed at each major architecture phase.
- Prompt injection risks must be considered in all document-processing and retrieval workflows.
- External inputs (user documents, web content, retrieved data) must be treated as untrusted.
- Security findings must be tracked, prioritized, and resolved before release.

**Forbidden behavior:**
- Deferring all security work to a final hardening phase.
- Trusting agent-processed content as safe for direct shell or code execution.
- Ignoring known prompt injection vectors.
- Releasing with unresolved critical or high security findings.

**Verification method:**
Threat model documents per major architecture component. Security review checkpoints at
every phase. Penetration testing before public release.

---

## Principle 15 — High-Risk Domains Require Human Oversight

**Meaning:**
In domains where AI errors can cause significant harm — medical, legal, financial, clinical,
cybersecurity, and similar areas — human oversight is mandatory. The platform must enforce
this, not merely recommend it.

**Required behavior:**
- High-risk domain specialists must be implemented as restricted advisors or controlled copilots.
- Outputs in high-risk domains must be clearly labeled as requiring qualified human review.
- Approval gates must be enforced before high-risk domain actions are executed.
- Agents must not claim professional licensure they do not hold.

**Forbidden behavior:**
- Implementing a medical agent that diagnoses conditions or prescribes treatment autonomously.
- Implementing a legal agent that gives final legal judgments without lawyer review.
- Implementing a financial agent that executes investments or transfers without human approval.
- Silently removing high-risk domain restrictions to expand agent scope.

**Verification method:**
High-risk domain restriction tests. Disclaimer display tests. Audit log review for
high-risk domain interactions. Legal and ethics review before high-risk domain launch.

---

## Principle 16 — Offline Capability Must Remain Valuable

**Meaning:**
The offline experience must be genuinely useful — not a degraded fallback that exists only
to satisfy a technical requirement.

**Required behavior:**
- Core workflows must function fully without network access.
- Offline model quality must be a first-class concern.
- Offline capability must be tested independently of connected mode.

**Forbidden behavior:**
- Designing features that are only meaningful when connected to external services.
- Silently degrading offline capability as online features are added.
- Removing offline tests to simplify CI.

**Verification method:**
Offline integration tests in CI. Explicit offline mode testing before each release.

---

## Principle 17 — Models and Providers Must Be Replaceable

**Meaning:**
The platform must not create hard dependencies on specific models, model families, or
external providers. Users must be able to switch models and providers without rebuilding
the platform.

**Required behavior:**
- Model loading and provider integration must use abstraction layers.
- Switching local models must not require code changes.
- Switching external providers must not require code changes.
- Model and provider interfaces must be documented and stable.

**Forbidden behavior:**
- Hard-coding model file paths or provider API endpoints in business logic.
- Building features that only work with a single specific model or provider.
- Removing provider abstraction to reduce complexity without project-owner approval.

**Verification method:**
Provider abstraction tests. Model-swap tests confirming core functionality with multiple
compatible models.

---

## Principle 18 — Architecture Must Remain Modular

**Meaning:**
New agents, tools, models, and knowledge packs must be addable without requiring changes to
unrelated parts of the platform. The architecture must support controlled expansion.

**Required behavior:**
- Core platform components must have stable, documented interfaces.
- New agents and tools must be addable through defined extension points.
- Changes to one specialist agent must not require changes to others.
- The platform must tolerate the absence of optional components.

**Forbidden behavior:**
- Building monolithic implementations that cannot be extended without modification.
- Coupling unrelated agents or tools tightly in shared state.
- Requiring platform restarts to add or remove agents.
- Designing expansion points that only support internal implementations.

**Verification method:**
Modular integration tests. Plug-in interface tests. Architecture review at each major phase.

---

## Principle 19 — Tests Must Not Be Weakened to Hide Regressions

**Meaning:**
Failing tests indicate real problems. Tests must not be deleted, skipped, or weakened to make
a build pass. Regressions must be fixed, not hidden.

**Required behavior:**
- All existing ForgeMind tests must continue to pass throughout Sovereign development.
- New Sovereign features must add new tests, not remove old ones.
- Test failures must block commits until resolved or explicitly documented as known issues.
- Known pre-existing failures must be documented and tracked.

**Forbidden behavior:**
- Deleting or skipping tests because they fail after a code change.
- Weakening test assertions to avoid failures.
- Marking known regressions as skipped without documenting the reason and a fix plan.
- Building without running the test suite.

**Verification method:**
CI pipeline that runs the full test suite on every commit. Test count must not decrease
without a documented reason. Test coverage must not decrease below a defined floor.

---

## Principle 20 — UI/UX Must Remain Consistent and Accessible

**Meaning:**
The future desktop interface must be consistent in its interaction patterns, accessible to
users with disabilities, and tested across the supported platforms.

**Required behavior:**
- UI components must follow a defined design system.
- Accessibility requirements must be defined before UI implementation begins.
- The interface must be tested on Windows, macOS, and Linux.
- Breaking UI changes must be previewed and approved before release.

**Forbidden behavior:**
- Releasing UI components without accessibility consideration.
- Building Windows-only UI components without a cross-platform plan.
- Silently changing established interaction patterns without design review.

**Verification method:**
Accessibility audit before each public release. Cross-platform UI test suite. Design review
before new UI components are merged.

---

## Principle 21 — Claims Must Match Verified Capabilities

**Meaning:**
Documentation, marketing, release notes, and in-product messaging must accurately describe
what the platform actually does. Aspirational language must be clearly marked as future work.

**Required behavior:**
- Feature documentation must reflect verified, tested behavior.
- Planned features must be marked as planned — not presented as complete.
- Limitations must be disclosed honestly.
- Every significant capability claim must be backed by at least one test.

**Forbidden behavior:**
- Presenting planned features as existing capabilities.
- Removing limitation disclosures to improve marketing positioning.
- Claiming the platform is "fully autonomous," "always accurate," or "perfectly secure."
- Publishing documentation for features that have not been implemented.

**Verification method:**
Documentation accuracy review against test results before each release. Claims audit in
release notes. Product manager sign-off on capability language before publication.

---

## Principle 22 — Failure Must Be Honest and Recoverable

**Meaning:**
When the platform encounters errors, it must report them honestly, provide actionable
guidance, and support recovery. Failure must not be hidden, and error messages must not be
vague to the point of being useless.

**Required behavior:**
- Error messages must explain what failed, why it likely failed, and what the user can do.
- Critical failures must offer recovery paths — rollback, retry, or repair guidance.
- Internal errors must not be silently swallowed.
- Debugging information must be available without requiring code changes.

**Forbidden behavior:**
- Silencing errors to prevent user-visible failures.
- Presenting ambiguous error messages that give the user no recovery path.
- Hiding error details in non-debug mode to the point of making diagnosis impossible.
- Crashing without saving recoverable state.

**Verification method:**
Error-path test coverage. User-facing error message review. Recovery path tests for all
documented failure modes.

---

## Principle 23 — User Data Must Not Become Training Data by Default

**Meaning:**
Conversation history, user documents, agent outputs, and usage patterns are not
automatically training data. Explicit opt-in and approval is required at every stage.

**Required behavior:**
- Training data collection must be opt-in per user and per data type.
- Users must be able to inspect and remove submitted training examples.
- Training datasets must be reviewed before use.
- The default state must be that no user data flows into any training pipeline.

**Forbidden behavior:**
- Enabling any training data collection by default without user knowledge.
- Using conversation data for model fine-tuning without explicit per-conversation approval.
- Retaining user data for training purposes after a deletion request.

**Verification method:**
Data flow audit confirming no training pipeline ingestion in default configuration.
Training data consent tests. Regular privacy audit of data handling paths.

---

## Principle 24 — Observability Must Not Become Surveillance

**Meaning:**
The platform's audit and logging systems exist to help users understand what the system did
on their behalf. They must not be used to build behavioral profiles, track user habits, or
report usage patterns to external parties.

**Required behavior:**
- Audit logs are for the user's benefit.
- Log contents must not be sent externally without user knowledge and approval.
- Users must be able to view, export, and delete their audit logs.
- Logging must be scoped to platform actions, not user behavioral analytics.

**Forbidden behavior:**
- Sending audit log data to external analytics services.
- Using audit logs to build user behavioral models without consent.
- Retaining audit logs beyond a user-configurable retention period without consent.
- Making audit logs inaccessible to the user while retaining them internally.

**Verification method:**
Log data flow audit. Log export and deletion tests. External data transmission audit on
every release.

---

## Principle 25 — Development Must Proceed One Approved Step at a Time

**Meaning:**
Implementation follows the approved 18-phase, 110-step roadmap. Steps are not skipped,
combined without approval, or executed out of sequence. Each step must be completed and
verified before the next begins.

**Required behavior:**
- Each step must produce a defined, verifiable output.
- Step completion must be confirmed before the next step begins.
- Scope creep into future steps must be refused.
- Agents, developers, and reviewers must stop at the boundary of the current step.

**Forbidden behavior:**
- Implementing Phase 2 or later features during Phase 1.
- Combining multiple steps without project-owner approval.
- Claiming a step is complete without its defined outputs verified.
- Beginning a step that the project owner has not approved.

**Verification method:**
Step completion reports reviewed by the project owner before the next step is authorized.
Each step's output files confirmed in Git before proceeding.
