# Scope and Stop Conditions

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9

---

## 1. Purpose

This document defines the mandatory stop conditions for all AI coding agents working on
Sovereign AI Studio, and the required format for stop reports.

---

## 2. Scope Rules

Every agent must work only within the current approved step.

**Permitted:**
- Create files explicitly listed in the current step prompt
- Modify files explicitly listed in the current step prompt
- Run tests and verification commands listed in the current step prompt
- Produce reports required by the current step

**Not permitted without explicit approval:**
- Creating files not listed in the approved scope
- Modifying files not listed in the approved scope
- Adding or upgrading dependencies
- Changing schemas or data formats
- Moving or copying ForgeMind source
- Implementing any feature assigned to a later step
- Scaffolding or preparing for the next step

---

## 3. Mandatory Stop Conditions

An agent **must stop immediately** when any of the following conditions are detected:

### 3.1 Prerequisites

- A required prerequisite document, commit, or approval is missing.
- A prior step is not confirmed complete.
- Step 9 agent instructions require Step 8 completion — stop if Step 8 is not confirmed.

### 3.2 Repository State

- The working tree contains unexplained changes (files modified that are not in scope).
- The current branch is wrong for the task.
- A merge, rebase, revert, or cherry-pick is in progress.
- Target files contain unrelated work from a previous incomplete step.

### 3.3 Instruction Conflicts

- Instructions conflict at the same precedence level.
- A provider compatibility file attempts to override `AGENTS.md`.
- The step prompt contradicts an approved architecture decision without a documented resolution.
- Architecture is ambiguous for the current implementation task.

### 3.4 Dependency and Schema

- A dependency must be added without approval.
- A schema must be changed without migration approval.
- A breaking compatibility change is required without an approved ADR.

### 3.5 Security and Privacy

- A secret, credential, or API key is found in staged or committed files.
- Private data may be exposed through a log, error message, or test artifact.
- A security control appears to require weakening to complete the task.
- Remote access is required but not approved.
- A cloud provider call is required but not approved.

### 3.6 Testing

- A baseline test fails in a new, unexplained way.
- Test results cannot be reproduced on a second run.
- A test appears to be modifying the repository state unexpectedly.
- A test artifact is created in an unexpected location.

### 3.7 UI/UX

- A visible UI regression appears that was not described in the step scope.
- Screenshots cannot be captured for a visible UI change.
- A dark-theme surface becomes unexpectedly light.
- A navigation path becomes unreachable.

### 3.8 Data and Artifacts

- A legacy artifact (tokenizer, shard, checkpoint, dataset) would be overwritten.
- A migration cannot be rolled back.
- Token IDs would change without version bump and approval.
- Checkpoint deserialization would proceed without `weights_only=True`.

### 3.9 Scope Creep

- The task cannot be completed within the approved scope.
- The requested work belongs to a later roadmap step.
- Completing the task would require guessing at unapproved architecture decisions.

---

## 4. Stop Report Format

When stopping, the agent must produce a stop report:

```markdown
## Stop Report

**Agent role:** <role>
**Branch:** <branch>
**Commit:** <current HEAD hash>
**Step:** <step name>
**Stop time:** <timestamp if available>

### Stop Condition

<Which condition triggered the stop — be specific>

### Evidence

<File paths, commands run, output observed, diff excerpts>

### Files Involved

<List of relevant files>

### Commands Run Before Stop

<Exact commands and their outputs>

### Current Repository State

<git status --short output>
<git diff --stat output if relevant>

### Safe Next Decision Required

<What the project owner needs to decide or provide>

### Work Completed Before Stop

<List of completed items>

### Work NOT Completed

<List of items not yet done>
```

**Do not conceal a stop condition.** Concealing a stop condition is a violation of the
agent operating rules.

---

## 5. After Stopping

When a stop condition is triggered:

1. Do not make any further file changes.
2. Do not stage or commit partial work unless explicitly instructed.
3. Do not attempt to work around the stop condition autonomously.
4. Produce the stop report.
5. Present the stop report to the project owner.
6. Wait for explicit direction before resuming.

If partial work was staged before the stop was detected, unstage it:

```bash
git reset HEAD -- <files>
```

Leave the working tree in a safe, understandable state.
