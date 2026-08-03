# Multi-Agent Collaboration Rules

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9

---

## 1. Purpose

These rules govern how multiple AI coding agents collaborate on the same repository without
creating conflicts, overwriting each other's work, or producing inconsistent outcomes.

---

## 2. Required Rules

### 2.1 Branch and Worktree Isolation

- One primary implementer agent per branch or worktree.
- Multiple agents must not edit the same branch simultaneously.
- Each agent must identify its working branch at the start of every session.
- If two agents need to work concurrently, they must use separate branches or worktrees
  and reconcile through a project-owner-directed merge or rebase.

### 2.2 Role Identification

Every agent must declare at the start of each session:

```
Role:     <Implementer | Reviewer | UI/UX Reviewer | Security Reviewer | Testing Agent | Documentation Agent | Migration Agent | Release Agent>
Branch:   <branch name>
Commit:   <current HEAD commit hash>
Scope:    <current step name and number>
```

### 2.3 Review Agent Start Mode

- Review agents begin in **read-only mode**.
- A review agent must not modify files during its initial review pass.
- Review findings must be reported first.
- The review agent may only make fixes after the project owner explicitly requests it.

### 2.4 Implementer and Reviewer Separation

- The agent that implemented a change must not also be the independent reviewer.
- Self-review is not independent review.
- For high-risk changes, independent review is mandatory before the project owner accepts the work.

### 2.5 Handoff Protocol

When passing work between agents, the handing-off agent must produce a written status report:

```markdown
## Handoff Report

**From role:** <role>
**To role:** <role>
**Branch:** <branch>
**Commit at handoff:** <hash>
**Step:** <step name>

### Work Completed
<list>

### Work Remaining
<list>

### Known Issues
<list>

### Open Questions
<list>

### Test Results at Handoff
Collected: <N> | Passed: <N> | Failed: <N> | Skipped: <N>

### Files Changed
<list>
```

The receiving agent must read and verify the handoff report before beginning work.

### 2.6 Conflict Resolution

If two agents produce conflicting changes:

- Neither agent may merge or resolve the conflict autonomously.
- Both agents must report the conflict to the project owner.
- The project owner designates which changes to keep.
- The resolution must be documented.

### 2.7 Merge and Push Restrictions

- No agent may merge its own work to the main branch or a shared branch without approval.
- No agent may push to a remote without explicit project-owner approval.
- No agent may create a pull request without explicit instruction.
- No agent may force-push under any circumstances.

### 2.8 No Automatic Next-Step Transition

No agent may continue into the next roadmap step automatically after completing the current step.
Transition to the next step requires an explicit project-owner instruction.

### 2.9 Unverified Work

Agents must not assume another agent completed work unless they can verify it through:

- A written completion report
- The committed file state in the repository
- Test results recorded in the report

If evidence is absent, treat the work as incomplete and report the gap.

---

## 3. Recommended Role Assignments by Risk Level

| Change Type | Required Roles |
|---|---|
| Documentation-only | Implementer |
| New function in an existing service | Implementer + optional reviewer |
| New API contract or IPC message | Implementer + independent reviewer |
| New UI component or screen | Implementer + UI/UX reviewer |
| Security control or auth change | Implementer + independent reviewer + security reviewer |
| Migration wave | Implementer + independent reviewer + migration evidence |
| Release candidate | Implementer + independent reviewer + security reviewer + release agent |

Not every small change requires all roles. Apply proportionate oversight.

---

## 4. Communication Standards

- All inter-agent communication happens through written documents in the repository.
- No agent relies on chat memory from a previous session as the source of truth.
- Repository state, committed documents, and test results are authoritative.
- Verbal or informal agreements between agents are not binding without written record.
