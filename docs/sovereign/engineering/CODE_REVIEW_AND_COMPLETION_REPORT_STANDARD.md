# Code Review and Completion Report Standard

> **Status:** Defined — Phase 2 Step 8 | AI agent protocols linked Phase 2 Step 9

---

## 0. AI Agent Protocols (Phase 2 Step 9)

AI coding agents must use the role-specific protocols and templates in
[`docs/sovereign/engineering/ai-agents/`](ai-agents/):

| Resource | Link |
|---|---|
| Implementer protocol | [`IMPLEMENTER_AGENT_PROTOCOL.md`](ai-agents/IMPLEMENTER_AGENT_PROTOCOL.md) |
| Independent reviewer protocol | [`INDEPENDENT_REVIEWER_PROTOCOL.md`](ai-agents/INDEPENDENT_REVIEWER_PROTOCOL.md) |
| Completion report template | [`COMPLETION_REPORT_TEMPLATE.md`](ai-agents/COMPLETION_REPORT_TEMPLATE.md) |
| Review report template | [`REVIEW_REPORT_TEMPLATE.md`](ai-agents/REVIEW_REPORT_TEMPLATE.md) |
| Multi-agent collaboration rules | [`MULTI_AGENT_COLLABORATION_RULES.md`](ai-agents/MULTI_AGENT_COLLABORATION_RULES.md) |

The sections below remain the authoritative standard. The templates above implement them.

---

## 1. Required Completion Report Structure

Every implementation step must produce a completion report before the step is declared done.

**Required sections:**

| Section | Description |
|---|---|
| Objective | What this step set out to accomplish |
| Scope | Approved files and directories that were changed |
| Files changed | Complete list with change type (A=added, M=modified, D=deleted) |
| Architecture impact | Does this change affect process boundaries, trust zones, or contracts? |
| Security impact | Does this change affect authentication, authorization, secrets, or data access? |
| Privacy impact | Does this change affect data transfer, retention, memory, or telemetry? |
| UI/UX impact | Does this change affect visual output, keyboard navigation, or interaction states? |
| Migration impact | Does this change affect ForgeMind compatibility, schemas, or CLI behavior? |
| Tests added | List of new test files and what they verify |
| Tests run | Exact test totals (collected / passed / failed / skipped) |
| Manual verification | Steps taken to manually verify the change works correctly |
| Known limitations | Anything that does not yet work or was deferred |
| Rollback instructions | How to undo this change if it causes problems |
| Screenshots | Required if any UI changed |
| Final acceptance result | Pass / Pass with warnings / Fail (and reason) |

---

## 2. Reviewer Checklist

A reviewer must verify the following before approving a change:

**Scope compliance:**
- [ ] Change is limited to the approved step scope
- [ ] No unrelated files were changed
- [ ] No future-step work was prematurely implemented

**Architecture compliance:**
- [ ] Dependency directions are preserved (no forbidden imports)
- [ ] Domain logic does not depend on FastAPI, Electron, or React
- [ ] Renderer has no unrestricted Node access
- [ ] Secrets are not passed to renderer
- [ ] Backend binds only to loopback (if network code changed)

**Test quality:**
- [ ] New behavior has new tests
- [ ] Failure paths are tested
- [ ] Cancellation is tested (where applicable)
- [ ] No existing tests were deleted or weakened

**Error handling:**
- [ ] Errors use stable codes
- [ ] Errors have user-safe messages
- [ ] Secrets are not logged or returned in error responses
- [ ] Partial changes are rolled back on failure

**Security:**
- [ ] Input is validated at boundaries
- [ ] Paths are validated for workspace scope
- [ ] Subprocess calls use argument arrays (no shell injection)
- [ ] `weights_only=True` is used for checkpoint loading (where applicable)

**Privacy:**
- [ ] No private user data is logged
- [ ] No unapproved external transfers are introduced
- [ ] Local-only mode is not weakened

**Accessibility (if UI changed):**
- [ ] Keyboard navigation works
- [ ] Focus states are visible
- [ ] ARIA roles and labels are correct
- [ ] Visual regression baselines updated

**Performance:**
- [ ] No synchronous operations added that could block the UI thread
- [ ] No unbounded loops or queries introduced

**Documentation:**
- [ ] Public functions are documented
- [ ] Breaking changes have ADR and migration notes
- [ ] Changelog is updated

**Compatibility:**
- [ ] ForgeMind tests still pass
- [ ] No CLI commands changed silently
- [ ] No schema formats changed silently

**Rollback:**
- [ ] Rollback instructions are provided
- [ ] No irreversible changes without backup/approval

---

## 3. Independent Review Requirement

**High-risk changes require independent review** — a reviewer other than the implementer.

High-risk changes include:
- Security boundary changes
- Permission enforcement logic
- Secret handling
- Database migration scripts
- Checkpoint or tokenizer format changes
- Agent tool permission grants
- External provider integration
- Any change labeled as security-critical in the risk register

---

## 4. No Self-Approval Rule

**An AI coding agent may not declare its own work production-ready.**

The agent must:
1. Complete the implementation
2. Run tests and report exact results
3. Submit the completion report
4. Wait for independent verification

**The agent may NOT:**
- Skip any section of the completion report
- Report test results without running them
- Claim a feature works without evidence
- Proceed to the next step before approval
- Mark its own work as "verified" and "accepted" without review

---

## 5. AI Coding Agent Behavior Standards

Future coding agents working on Sovereign AI Studio must follow these rules:

**Before starting any implementation:**
1. Read the step instructions completely
2. Read `docs/sovereign/engineering/README.md`
3. Inspect the current repository state
4. Run the ForgeMind regression suite to confirm baseline
5. Present a plan identifying which files will be changed and how

**During implementation:**
6. Modify only files within the approved scope
7. Preserve all architecture, security, and UI/UX boundaries
8. Add tests for new behavior
9. Run regression tests after each meaningful change

**Before committing:**
10. Inspect the full diff (`git diff --cached --name-status`)
11. Verify no unapproved files changed
12. Verify no secrets or private data are staged
13. Run the complete test suite

**After committing:**
14. Report every changed file
15. Report exact test results
16. Report assumptions made
17. Report known limitations
18. Provide rollback instructions
19. Submit the completion report
20. Stop at the current step boundary — do not begin the next step

**The agent must never:**
- Guess missing architecture decisions
- Delete or weaken tests
- Replace working modules unnecessarily
- Redesign UI without approval
- Upgrade dependencies without the approved process
- Hide failures or test regressions
- Claim a step is complete without evidence
- Push to remotes without approval
- Begin work assigned to a later step
