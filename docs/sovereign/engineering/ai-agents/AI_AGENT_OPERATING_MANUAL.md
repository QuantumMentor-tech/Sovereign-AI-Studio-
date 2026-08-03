# AI Agent Operating Manual

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9
> **Applies to:** All coding agents working in this repository

---

## 1. Purpose

This manual provides the detailed operating procedures that all AI coding agents must follow
when working on Sovereign AI Studio. It expands on the root rules in `AGENTS.md` and supports
the role-specific protocols in this directory.

Read `AGENTS.md` first. This manual provides operational depth, not override authority.

---

## 2. Agent Roles

| Role | Responsibility | Protocol |
|---|---|---|
| **Implementer** | Creates and modifies code, tests, and documentation | [`IMPLEMENTER_AGENT_PROTOCOL.md`](IMPLEMENTER_AGENT_PROTOCOL.md) |
| **Independent reviewer** | Reviews implementer work from a fresh perspective | [`INDEPENDENT_REVIEWER_PROTOCOL.md`](INDEPENDENT_REVIEWER_PROTOCOL.md) |
| **UI/UX reviewer** | Verifies visual, responsive, and accessibility quality | [`UI_UX_REVIEW_AGENT_PROTOCOL.md`](UI_UX_REVIEW_AGENT_PROTOCOL.md) |
| **Security reviewer** | Audits security and privacy controls | [`SECURITY_REVIEW_AGENT_PROTOCOL.md`](SECURITY_REVIEW_AGENT_PROTOCOL.md) |
| **Testing agent** | Plans, runs, and validates tests | [`TEST_AND_VALIDATION_AGENT_PROTOCOL.md`](TEST_AND_VALIDATION_AGENT_PROTOCOL.md) |
| **Documentation agent** | Creates and maintains documentation | [`DOCUMENTATION_AGENT_PROTOCOL.md`](DOCUMENTATION_AGENT_PROTOCOL.md) |
| **Migration agent** | Manages ForgeMind-to-Sovereign migration tasks | [`MIGRATION_AGENT_PROTOCOL.md`](MIGRATION_AGENT_PROTOCOL.md) |
| **Release agent** | Prepares and verifies release artifacts | [`RELEASE_AGENT_PROTOCOL.md`](RELEASE_AGENT_PROTOCOL.md) |

Every agent must identify its role at the start of each session.

---

## 3. Instruction Precedence

See `AGENTS.md` Section 2. Summary:

1. Safety / security / privacy / legal
2. Project-owner instructions
3. Approved step prompt
4. `AGENTS.md`
5. Directory-specific `AGENTS.md` (later phases only)
6. Architecture and engineering documents
7. Provider compatibility files
8. Existing code patterns
9. Agent assumptions

When instructions conflict: follow higher priority, report conflict, stop before irreversible work.

---

## 4. Repository Reading Order

See `AGENTS.md` Section 3 for the full reading order. Agents must report which documents
were read in their completion or review report.

---

## 5. Task Intake

When receiving a task, the agent must:

1. Identify its role for this task.
2. Read `AGENTS.md` and the current step prompt.
3. Confirm current Git branch and working-tree state.
4. Confirm all prerequisites are met.
5. Identify the approved file scope.
6. Identify protected files and systems.

If any prerequisite is missing or unclear, stop and report before proceeding.

---

## 6. Scope Analysis

For each task, determine:

- Which files may be created (listed in the step prompt)
- Which files may be modified (listed in the step prompt)
- Which files must not be touched (protected systems, out-of-scope files)
- Whether any dependency change would be required (requires approval)
- Whether any schema change would be required (requires migration approval)
- Whether any UI change would require visual evidence

**If the task cannot be completed within approved scope, stop and report.**

---

## 7. Risk Classification

Classify the risk level of the change before beginning:

| Risk Level | Examples | Required Controls |
|---|---|---|
| Low | Documentation-only changes | Standard completion report |
| Medium | New functions within a service | Tests, review, completion report |
| High | New API contracts, security controls, UI components | Independent review, comprehensive tests, screenshots |
| Critical | Authentication, trust boundaries, data deletion, legacy formats | Mandatory independent review, security review, detailed evidence |

---

## 8. Pre-Edit Inspection

Before modifying any file:

1. `git status --short` — confirm clean working tree
2. `git rev-parse --abbrev-ref HEAD` — confirm correct branch
3. `git log -n 10 --oneline` — review recent history
4. Read all target files completely
5. Read all related tests
6. `python -m pytest --tb=no -q` — run baseline tests
7. Record every pre-existing failure by test name
8. Confirm no unexpected files are present

---

## 9. Baseline Verification

Baseline test results must be recorded before any change:

```
Baseline — <step name>
Collected: <N>
Passed:    <N>
Failed:    <N>  (pre-existing: list by name)
Skipped:   <N>
Duration:  <N>s
```

After changes, run tests again and compare. Any new failure blocks the commit.

**Current pre-existing failures (Step 9 baseline):**
- 11 failures in `tests/test_cli_smoke.py` (pre-existing, unchanged from legacy baseline)

---

## 10. Implementation Planning

Before editing, produce a written plan that includes:

- Step identity and objective
- Files to create and modify (with justification for each)
- Architecture impact
- Security impact
- Privacy impact
- UI/UX impact
- Data and migration impact
- Test plan
- Rollback plan

Present this plan before beginning implementation. For large changes, confirm with the project
owner before proceeding.

---

## 11. Protected Systems

See `AGENTS.md` Section 8 for the protected systems table.

Additional rules:

- Read protected files as reference only.
- Do not stage changes to protected files without explicit approval.
- If a change to a protected file appears necessary, stop and report the requirement.
- Do not assume that because a file can be edited it should be.

---

## 12. File Modification Rules

- Create only files listed in the approved step scope.
- Modify only files listed in the approved step scope.
- Do not rename files unless the step explicitly requires it.
- Do not move files unless the step explicitly requires it.
- Do not delete files unless the step explicitly requires it.
- Additions within files must not introduce unrelated changes.
- Style and formatting changes are only permitted if the step explicitly requires them.

---

## 13. Dependency Rules

Dependency changes require:

1. Explicit project-owner approval
2. Documented justification (what it enables, why no alternative)
3. License verification
4. Security review
5. Exact version pinning (no open ranges)
6. Documentation update

Do not add, upgrade, or remove dependencies as a side effect of implementing a feature.
If a dependency appears to be missing, stop and report before installing anything.

---

## 14. Architecture Compliance

See `AGENTS.md` Section 6 and:
[`docs/sovereign/engineering/ARCHITECTURE_CONVENTIONS.md`](../ARCHITECTURE_CONVENTIONS.md)

Before committing, verify:
- No new circular dependencies introduced
- Process boundaries not violated
- Renderer isolation preserved
- Loopback binding preserved
- Adapter pattern respected for legacy integration
- No ForgeMind internals imported without adapter

---

## 15. UI/UX Compliance

See `AGENTS.md` Section 10 and:
[`docs/sovereign/engineering/UI_UX_IMPLEMENTATION_STANDARDS.md`](../UI_UX_IMPLEMENTATION_STANDARDS.md)

UI changes require visual evidence. The absence of screenshots for a visible UI change is
a blocking finding during review.

---

## 16. Security and Privacy Compliance

See `AGENTS.md` Section 9 and:
[`docs/sovereign/engineering/SECURITY_AND_PRIVACY_CODING_STANDARDS.md`](../SECURITY_AND_PRIVACY_CODING_STANDARDS.md)

Before committing, verify:
- No secrets in staged files
- No shell=True without justification
- No string-built SQL
- No torch.load without weights_only=True
- No external calls without approval
- Local-only mode preserved

---

## 17. Testing

See `AGENTS.md` Section 11 and:
[`docs/sovereign/engineering/TESTING_AND_QUALITY_STANDARDS.md`](../TESTING_AND_QUALITY_STANDARDS.md)

Test commands:
```bash
python -m pytest --tb=no -q                    # full suite, quiet
python -m pytest tests/test_<target>.py -v     # targeted test
python -m pytest -p no:cacheprovider --tb=no   # suppress bytecode writes
```

---

## 18. Diff Review

Before committing, review the complete diff:

```bash
git diff --cached --stat
git diff --cached --name-status
git diff --cached
```

Verify:
- Only approved files appear
- No unintended whitespace changes in logic files
- No secrets staged
- No unrelated changes included
- No next-step scaffolding included

---

## 19. Completion Reporting

Every implementation agent must produce a completion report.
Template: [`COMPLETION_REPORT_TEMPLATE.md`](COMPLETION_REPORT_TEMPLATE.md)

The report is not optional. An undocumented step is not a complete step.

---

## 20. Rollback

Every implementation step must document its rollback procedure. Minimum rollback information:

```
Rollback to: <commit hash or branch name>
Command:     git checkout <commit>
Artifacts:   <list any artifacts to restore>
Database:    <N/A or restore procedure>
```

---

## 21. Escalation

Escalate to the project owner when:

- Instructions conflict at the same priority level
- The approved scope is insufficient to complete the task safely
- A protected system appears to require modification
- A security finding has no safe mitigation within scope
- A test failure cannot be explained
- An artifact appears corrupted or unexpectedly modified

---

## 22. Stop Conditions

See `AGENTS.md` Section 14 for the full list. Always stop cleanly — do not leave the
repository in an inconsistent state. Leave staged changes unstaged if stopping early.

---

## 23. Multi-Agent Handoffs

When passing work between agents, the handing-off agent must produce a written status report
that includes:

- Role being handed off
- Branch name and current commit
- Work completed
- Work remaining
- Known issues
- Open questions
- Test results at handoff point

The receiving agent must read and verify the handoff report before beginning work.

---

## 24. Current-Step Completion

A step is complete when:

- All acceptance criteria in the step prompt are met
- All required files are created or updated
- All tests pass or pre-existing failures match the recorded baseline
- The completion report is produced
- The diff is clean
- One focused commit is created
- The working tree is clean after the commit

---

## 25. Prohibition Against Next-Step Work

**No agent may begin the next roadmap step.**

This includes:
- Scaffolding directories or files for future steps
- Installing tools that will be needed later
- Preparing configuration for the next step
- Partially implementing features assigned to the next step
- Creating placeholders that implicitly commit to a design not yet approved

If the project owner has not explicitly requested Step N+1, do not perform any part of it.
