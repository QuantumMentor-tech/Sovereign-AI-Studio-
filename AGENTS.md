# Sovereign AI Studio Repository Instructions

> **Authority:** This file is the universal root AI-agent instruction file for this repository.
> **Status:** Phase 2 Step 9 — Active. All coding agents must read this file before any repository work.
> **Supersedes:** All provider-specific files, assumed defaults, and cached session knowledge.

---

## 1. Project Identity

### Future Platform

| Field | Value |
|---|---|
| **Project Name** | Sovereign AI Studio |
| **Short Name** | Sovereign |
| **Type** | Local-First Desktop AI Platform / Multi-Agent AI Workforce / SLM Development Environment |
| **Primary Form** | Cross-platform desktop application (Windows, macOS, Linux) |
| **Advanced Interface** | Local CLI and Model Lab CLI |
| **Status** | Planning and engineering foundation phase — no application code exists yet |

### Existing Foundation

| Field | Value |
|---|---|
| **Legacy Project** | ForgeMind Studio |
| **Research Engine** | NanoText-Core |
| **Active Location** | Repository root (`main.py`, `src/`, `tests/`, `config/`) |
| **Future Role** | Sovereign Model Lab and scratch-model research foundation |
| **Protection Status** | **Protected — see Section 7** |

### Current Engineering State

| Milestone | Status |
|---|---|
| Phase 1 Steps 1–6 (planning, architecture, migration roadmap) | ✅ Complete |
| Phase 2 Step 7 — Monorepo directory skeleton | ✅ Complete |
| Phase 2 Step 8 — Coding standards and architecture conventions | ✅ Complete |
| Phase 2 Step 9 — AI agent instruction files | ✅ Complete |
| Phase 2–4 Steps 10–24 — Toolchain, desktop shell, backend, job system, observability | ✅ Complete |
| Phase 5 Step 25 — SQLite database architecture | ✅ Complete |
| Phase 5 Step 26 — User profile and preferences persistence | ✅ Complete |
| Phase 5 Step 27 — Project and workspace manager | ✅ Complete |
| Phase 5 Step 28 — Model, dataset, and artifact registry | ✅ Complete |
| Phase 5 Step 29 — Schema migration governance | ✅ Complete |
| Phase 5 Step 30 — Backup, import, export, and recovery | ✅ Complete |
| Phase 6 Step 31 — Hardware capability detection | ✅ Complete |
| Phase 6 Step 32 — Local model registry and discovery | ✅ Complete |
| Phase 6 Step 33 — Local inference runtime adapters | ✅ Complete |
| Phase 6 Step 34 — Quantization and model profile management | ✅ Complete |
| Phase 6 Step 35 — Prompt, context, and session management | ✅ Complete |
| Phase 6 Step 36 — Streaming generation and cancellation controls | ✅ Complete |
| Phase 6 Step 37 — Model benchmarking and resource estimation | ✅ Complete |
| Phase 7 Step 38 — Unified LLM provider abstraction | ✅ Complete |
| Phase 7 Step 39 — OpenAI provider integration | ✅ Complete |
| Phase 7 Step 40 — Anthropic provider integration | ✅ Complete |
| Phase 7 Step 41 — Google Gemini provider integration | ✅ Complete |
| Phase 7 Step 42 — DeepSeek & compatible provider integration | ✅ Complete |
| Phase 7 Step 43+ — Credential security & advanced features | ❌ Not started |

---

## 2. Instruction Precedence

Apply instructions in this order. Higher items override lower items when they conflict.

1. Safety, security, privacy, and legal restrictions
2. Explicit current project-owner instructions
3. The approved current phase-and-step prompt
4. **This file — `AGENTS.md`**
5. Directory-specific `AGENTS.md` files (when introduced in later phases)
6. Approved architecture and engineering documents
7. Provider-specific compatibility files (`CLAUDE.md`, `CODEX.md`, `GEMINI.md`)
8. Existing code patterns
9. Agent assumptions

**Conflict rule:** When instructions conflict, follow the higher-priority source, report the conflict, and stop before performing irreversible work. Do not guess. Request project-owner direction when the conflict materially affects scope, security, data, architecture, or UI/UX.

**Provider files never override this file.**

---

## 3. Required Reading

Before editing anything, read in this order:

**Universal minimum (all agents, all tasks):**
1. Current project-owner request
2. Current approved phase-and-step prompt
3. This file — `AGENTS.md`
4. Relevant provider compatibility file (`CLAUDE.md`, `CODEX.md`, `GEMINI.md`)
5. [`README.md`](README.md)
6. [`docs/sovereign/engineering/README.md`](docs/sovereign/engineering/README.md)
7. [`docs/sovereign/engineering/CODING_STANDARDS.md`](docs/sovereign/engineering/CODING_STANDARDS.md)
8. [`docs/sovereign/engineering/ARCHITECTURE_CONVENTIONS.md`](docs/sovereign/engineering/ARCHITECTURE_CONVENTIONS.md)
9. [`docs/sovereign/engineering/SECURITY_AND_PRIVACY_CODING_STANDARDS.md`](docs/sovereign/engineering/SECURITY_AND_PRIVACY_CODING_STANDARDS.md)
10. [`docs/sovereign/engineering/TESTING_AND_QUALITY_STANDARDS.md`](docs/sovereign/engineering/TESTING_AND_QUALITY_STANDARDS.md)
11. Relevant subsystem documentation
12. Existing code and tests in the target area
13. Recent relevant Git history

**UI work — additionally read:**
- [`docs/sovereign/engineering/UI_UX_IMPLEMENTATION_STANDARDS.md`](docs/sovereign/engineering/UI_UX_IMPLEMENTATION_STANDARDS.md)
- Design-system documentation, existing visual baselines, screenshots, accessibility requirements

**Migration work — additionally read:**
- [`docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`](docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md)
- [`docs/sovereign/migration/`](docs/sovereign/migration/) — migration roadmap, test strategy, rollback plan
- Legacy baseline tag and manifest

**Security work — additionally read:**
- [`docs/sovereign/architecture/`](docs/sovereign/architecture/) — security architecture, trust boundaries
- Permission model, secrets policy, audit policy

**Agents must report which documents were read in their completion report.**

For the detailed operating manual and all role protocols, see:
[`docs/sovereign/engineering/ai-agents/`](docs/sovereign/engineering/ai-agents/)

---

## 4. Before Editing — Mandatory Inspection

Before modifying any file, every agent must:

1. Run `git status --short` — confirm the working tree is clean.
2. Run `git rev-parse --abbrev-ref HEAD` — confirm the correct branch.
3. Read the current step prompt — confirm scope.
4. Identify all protected files and systems (see Section 8).
5. Read the target source files and related tests.
6. Run `python -m pytest --tb=no -q` — record the baseline result.
7. Record every pre-existing failure by name.
8. Present an implementation plan before making changes.

**Do not modify files before completing steps 1–8.**

---

## 5. Scope Control

Every agent must work only within the current approved step.

**Required:**
- Only create or modify files explicitly listed in the current step prompt.
- Only implement work described in the current step.

**Prohibited:**
- Unrelated cleanup or style changes.
- Opportunistic refactoring not in scope.
- Implementing any part of the next roadmap step.
- Hidden dependency changes.
- Modifying files not listed in the approved scope.
- Preparing scaffolding for future steps unless explicitly requested.

**If the requested work belongs to a later step, stop and report it.**

---

## 6. Architecture Protection

All agents must comply with these architecture rules at all times:

| Rule | Severity |
|---|---|
| Domain logic must not depend on FastAPI, Electron, React, SQLite, or provider SDKs | Critical |
| Renderer must not have `nodeIntegration` enabled | Critical |
| Renderer must not hold provider API keys or session tokens | Critical |
| Backend must bind to loopback only (127.0.0.1) | Critical |
| All renderer-to-backend communication goes through a typed preload bridge | Critical |
| Applications may not import service internals | High |
| Circular dependencies are forbidden at every level | High |
| Tooling code must not be imported by production runtime code | Medium |

Reference: [`docs/sovereign/engineering/ARCHITECTURE_CONVENTIONS.md`](docs/sovereign/engineering/ARCHITECTURE_CONVENTIONS.md)

---

## 7. ForgeMind Protection

ForgeMind Studio is the active legacy foundation. It must never be broken.

**Rules:**
- ForgeMind Studio remains at the repository root. **Do not move or copy it.**
- Do not change `main.py`, `src/`, `tests/`, `config/`, `data/`, or `docs/` ForgeMind content without explicit approval.
- Do not change CLI command names or behavior without approval.
- Do not change tokenizer format, shard format, checkpoint schema, config schemas, or model architecture silently.
- Do not change ForgeMind Python imports or module structure.
- **New Sovereign code may not import ForgeMind internals directly without an approved adapter boundary.**
- The compatibility contract is binding: [`docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`](docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md)

**Baseline tag:** `forgemind-legacy-v0.1.0` on commit `d7bfc4b`

---

## 8. Protected Systems

The following systems are protected. Changes require explicit approval, a migration plan, or an approved architecture decision record.

| System | Location | Protection Level |
|---|---|---|
| ForgeMind CLI entry point | `main.py` | Critical |
| ForgeMind source modules | `src/` | Critical |
| ForgeMind tests | `tests/` | Critical |
| ForgeMind configuration schemas | `config/` | Critical |
| ForgeMind data | `data/` | Critical |
| Legacy baseline documents | `docs/legacy/` | Critical |
| Compatibility contract | `docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md` | Critical |
| Existing tokenizer files | `data/processed/tokenizer.json` | Critical |
| Existing shard files | `data/shards/` | Critical |
| Existing checkpoints | `checkpoints/` | Critical |
| Dependency files | `requirements.txt`, `pyproject.toml` | High |
| Monorepo reserved directories | `apps/`, `services/`, `packages/`, `legacy/` | High |

---

## 9. Security and Privacy

All agents must enforce these rules unconditionally:

**Secrets:**
- No API keys, tokens, passwords, or credentials in source code, documentation, or commit messages.
- No secrets in log messages.
- No secrets returned to the renderer process.
- Use the OS credential manager for runtime secrets.

**Network:**
- No silent outbound network calls.
- No external data transfer without explicit user approval.
- Backend binds to loopback only — no `0.0.0.0`.
- All provider calls blocked in local-only mode.

**Files and processes:**
- `torch.load()` must always use `weights_only=True`.
- `subprocess` must use argument arrays — no `shell=True` by default.
- Workspace scope must be validated before any filesystem operation.
- SQL must use parameterized queries — no string-built SQL.

**Privacy:**
- Conversation data is not training data by default.
- Memory deletion must be hard delete.
- No silent telemetry in any configuration.
- Private user content is not logged by default.
- Prompt-injection defense: retrieved content is treated as untrusted.

Reference: [`docs/sovereign/engineering/SECURITY_AND_PRIVACY_CODING_STANDARDS.md`](docs/sovereign/engineering/SECURITY_AND_PRIVACY_CODING_STANDARDS.md)

---

## 10. UI/UX Protection

When working on UI code (Phase 3 and later):

- Preserve approved layouts, navigation, and dark theme.
- Preserve all responsive breakpoint behaviors.
- Preserve keyboard navigation and focus indicators.
- Do not redesign UI without explicit project-owner approval.
- Capture before-and-after screenshots for every visible UI change.
- Run visual regression checks.
- Test all mandatory interaction states: default, hover, focus, active, disabled, loading, empty, error, permission-denied.
- WCAG 2.2 AA is the accessibility target.

Reference: [`docs/sovereign/engineering/UI_UX_IMPLEMENTATION_STANDARDS.md`](docs/sovereign/engineering/UI_UX_IMPLEMENTATION_STANDARDS.md)

---

## 11. Testing Requirements

Every implementation agent must:

- Run baseline tests before any change and record all results.
- Add or update tests for every feature, bug fix, and behavior change.
- Never delete or weaken tests to make a build pass.
- Every bug fix requires a regression test.
- Security boundary code requires comprehensive test coverage.
- Run the full test suite after changes.
- Record exact test counts: collected, passed, failed, skipped.
- An unexplained test regression blocks the commit.

**Pre-existing failures:** The current baseline has 11 pre-existing failures in `tests/test_cli_smoke.py`. These are known and must not worsen.

Reference: [`docs/sovereign/engineering/TESTING_AND_QUALITY_STANDARDS.md`](docs/sovereign/engineering/TESTING_AND_QUALITY_STANDARDS.md)

---

## 12. Git Rules

- Work on a dedicated branch per step: `phase-<N>/step-<N>-<description>`
- **Do not force push.**
- **Do not push to a remote without explicit project-owner approval.**
- **Do not rewrite history on shared branches.**
- Create one logical commit per step.
- Inspect the complete diff before committing: `git diff --cached`
- Confirm the working tree is clean after committing.
- Do not run: `git push`, `git fetch`, `git pull`, `git merge`, `git rebase`, `git reset --hard`, `git clean`, `git stash`, `git tag -f`

---

## 13. Completion Report

Every implementation agent must produce a completion report before stopping. The report must include:

- Step identity and objective
- Prerequisites verified
- Branch and source commit
- Current commit hash
- Files created and modified
- Architecture, security, privacy, UI/UX impacts
- Tests run with exact counts
- Manual verification performed
- Screenshots (if UI work)
- Known limitations and warnings
- Rollback instructions
- Git integrity confirmation
- Remote status confirmation
- Final readiness decision

Template: [`docs/sovereign/engineering/ai-agents/COMPLETION_REPORT_TEMPLATE.md`](docs/sovereign/engineering/ai-agents/COMPLETION_REPORT_TEMPLATE.md)

---

## 14. Stop Conditions

An agent **must stop immediately** when:

- Required prerequisite is missing or unverified.
- Working tree contains unexplained changes.
- Current branch is wrong.
- Target files contain unrelated work.
- Instructions conflict at the same precedence level.
- A dependency must be added without approval.
- A schema must change without migration approval.
- A secret or credential is found in staged files.
- Private data may be exposed.
- Baseline tests fail in a new, unexplained way.
- UI regressions appear.
- Data, tokenizer, shard, model, or checkpoint changes are unexpected.
- A migration cannot be rolled back.
- Remote access is required but not approved.
- A cloud provider call is required but not approved.
- The requested work belongs to a later roadmap step.
- The task cannot be completed without guessing.

**Stop report must include:** what blocked work, evidence, files involved, commands run, current repository state, and the safe next decision required.

**Do not conceal a stop condition.**

---

## 15. Final Rule

> **Complete only the approved current step. Do not start, partially implement, scaffold, or prepare the next roadmap step unless the project owner explicitly requests it.**

---

## 16. Configuration Safety Rules (Phase 2 Step 10+)

All AI coding agents must follow these configuration rules:

- **Never commit a real `.env` file.** Real environment files are ignored by `.gitignore` and must never be staged.
- **Never commit API keys, tokens, passwords, or credentials** in any file — documentation, configuration, tests, or source code.
- **Read `config/environment-variables.json`** before adding new environment variables.
- **Use the `SOVEREIGN_` prefix** for all Sovereign-owned environment variables.
- **Update schemas and documentation** when adding new configuration keys or variables.
- **Preserve configuration precedence** as documented in `CONFIGURATION_PRECEDENCE_AND_OVERRIDES.md`.
- **Preserve local-only safe defaults** — `local_only: true`, `network_enabled: false`, `telemetry_enabled: false`.
- **Do not add machine-specific absolute paths** to any tracked configuration file.
- **Do not log or expose secret values** in any log message, test output, or diagnostic export.
- **Obtain project-owner approval** before changing any security-critical default.
- **Do not modify ForgeMind configuration files** (`config/data_config.json`, `config/model_config.json`, etc.) without explicit migration approval.

Reference: [`docs/sovereign/engineering/CONFIGURATION_AND_ENVIRONMENT_MANAGEMENT.md`](docs/sovereign/engineering/CONFIGURATION_AND_ENVIRONMENT_MANAGEMENT.md)

---

## 17. Dependency Safety Rules (Phase 2 Step 11+)

- **Read the dependency strategy** before adding any package: [`docs/sovereign/engineering/dependencies/`](docs/sovereign/engineering/dependencies/)
- **Use only the approved package manager** for the owning ecosystem (pnpm for Node, uv for Python).
- **Modify only the owning manifest** — do not add the same dependency to multiple manifests.
- **Update the appropriate lockfile** every time you change a manifest.
- **Never use `*` or `latest`** as version specifiers.
- **Never add a dependency** without purpose, ownership, and approval.
- **Review license and provenance** before adopting any new package.
- **Review security and transitive impact** before adopting any new package.
- **Avoid Git and direct-URL dependencies** — prohibited by default.
- **Avoid unapproved install scripts** — review all `preinstall`/`postinstall`/`install` scripts.
- **Do not add dependency changes during unrelated feature work** — dependency changes get their own focused commit.
- **Preserve ForgeMind dependency files** (`requirements.txt`, `pyproject.toml`) unless a migration is explicitly approved.
- **Report every dependency and version change** in the completion report.
- **Never contact registries when network access is not approved.**
- **Never add or execute remote installation scripts casually.**

Reference: [`docs/sovereign/engineering/dependencies/DEPENDENCY_CHANGE_WORKFLOW.md`](docs/sovereign/engineering/dependencies/DEPENDENCY_CHANGE_WORKFLOW.md)

---

## 18. Bootstrap Rules (Phase 2 Step 12+)

All AI coding agents must follow these bootstrap rules:

- **Run `python scripts/bootstrap.py check`** before beginning implementation work.
- **Verify exact tool versions** match: Node 26.6.0, pnpm 11.20.0, Python 3.14.6, uv 0.12.1.
- **Use pnpm only through the pinned workspace version** — do not use npm or yarn for Node packages.
- **Use uv for Python dependency management** — do not use pip directly for Sovereign backend packages.
- **Use frozen lockfile modes** — `pnpm install --frozen-lockfile` and `uv sync --frozen` after Step 12.
- **Never regenerate lockfiles during unrelated work** — lockfile changes need their own focused change.
- **Never change `.node-version` or `.python-version` casually** — toolchain version changes require a toolchain update process.
- **Run foundation tests after changing governance files** — `uv run --project services/sovereign-backend pytest -p no:cacheprovider tests/foundation`
- **Run legacy tests after changing shared repository behavior** — `python -m pytest -p no:cacheprovider`
- **Report all network-backed dependency operations** in the completion report.
- **Never execute remote installation scripts automatically.**

Reference: [`docs/sovereign/engineering/bootstrap/LOCAL_DEVELOPMENT_BOOTSTRAP.md`](docs/sovereign/engineering/bootstrap/LOCAL_DEVELOPMENT_BOOTSTRAP.md)

---

*For detailed operating manuals, role protocols, templates, and the agent-instructions manifest, see [`docs/sovereign/engineering/ai-agents/`](docs/sovereign/engineering/ai-agents/)*

---

## 19. Phase 3 Quality Rules (Step 18+)

All agents must follow these quality rules after Phase 3 Step 18:

- **Run accessibility audit after changing visible interfaces:** `pnpm audit:desktop:accessibility`
- **Run responsive audit after changing layout:** `pnpm audit:desktop:responsive`
- **Run visual verification after changing styling:** `pnpm visual:desktop:verify`
- **Never update visual baselines silently.** Always use `pnpm visual:desktop:update` with explicit flag.
- **Baseline updates require explicit approval** — manual review of every image before staging.
- **Do not raise visual thresholds to hide regressions.** Threshold changes require documentation.
- **Preserve route announcements.** The `RouteAnnouncer` must remain in the app shell.
- **Preserve keyboard focus.** No positive tabindex. Focus rings must remain visible.
- **Preserve forced-colors support.** CSS `@media (forced-colors: active)` blocks must not be removed.
- **Preserve 200% zoom usability.** Main content must scroll. Essential controls must be reachable.
- **Do not add positive tabindex.** `tabIndex={-1}` is allowed for programmatic focus targets only.
- **Do not remove accessible names.** Every button, form control, and dialog must remain labelled.
- **Do not weaken contrast.** Dark theme contrast ratios must not decrease.
- **Do not hide scrollbars globally.** Scrollbars may be styled but must not be removed globally.
- **Visual reports must remain local.** Do not upload screenshots or reports.
- **Do not begin Phase 4 Step 19 automatically.** Phase 4 requires explicit project-owner instruction.

---

## 20. Phase 4 Backend Rules (Step 19+)

All agents must follow these backend rules:

- **The backend binds only to 127.0.0.1.** Never bind to 0.0.0.0, localhost, or any LAN address.
- **Port 0 is the default.** The OS assigns the production port. Do not hardcode a shared fixed port.
- **Protected endpoints require bearer authentication.** The liveness endpoint (`/-/live`) is the only unauthenticated endpoint.
- **Tokens must never be logged or returned.** The `observability/redaction.py` module enforces this. Never bypass it.
- **Tokens must never be accepted through CLI arguments.** Environment variable only.
- **Renderer access to the backend is prohibited.** The renderer must never call the backend directly. All backend access goes through Electron main (Step 20+).
- **Desktop integration belongs to Step 20.** Do not add backend spawning, connection, or discovery to desktop source in Step 19.
- **FastAPI application imports must have no side effects.** No server startup, no socket binding, no settings loading on module import.
- **API documentation remains disabled by default.** Only enable when `SOVEREIGN_BACKEND_ENABLE_API_DOCS=true` is explicitly set for development.
- **CORS remains disabled by default.** No CORSMiddleware registration without explicit architecture approval.
- **Errors use the standard envelope.** `{"error": {"code": "...", "message": "...", "request_id": "..."}}`. No stack traces. No raw exception names.
- **Request IDs must be preserved.** Every response must carry `X-Request-ID`.
- **Logs must remain structured and redacted.** JSON to stderr only. Never log request bodies, query strings, auth headers, or environment values.
- **Backend source may not import desktop or ForgeMind code.** Package boundary tests enforce this.
- **Database, models, providers, agents, tools, and memory remain deferred.** Do not implement these in Step 19.
- **Do not begin Step 20 automatically.** Step 20 requires explicit project-owner instruction.

---

## 21. Phase 4 Desktop-Backend Integration Rules (Step 20+)

All agents must follow these desktop-backend integration rules:

- **Electron main exclusively owns backend processes.** No other process may start, stop, or restart the backend.
- **Electron main exclusively owns backend tokens.** Tokens are generated in main, stored in main memory, and cleared after shutdown.
- **Renderer direct backend access is prohibited.** The renderer must never call the backend via fetch, XMLHttpRequest, WebSocket, or any HTTP API.
- **Preload may expose only approved typed operations** — `getStatus`, `restart`, `onStatusChanged`. No generic IPC.
- **Backend host, port, PID, token, command, and logs are secret or internal.** They must never appear in IPC payloads, preload API, or renderer source.
- **Child processes must use `shell: false`.** Never shell-wrap the backend launch.
- **Child environments must be sanitized.** Remove proxy variables, Python interpreter variables, and unrelated secrets.
- **Startup descriptors must be strictly validated.** Service name, host, port, PID, and protocol versions must all match.
- **Readiness requires authenticated verification.** A valid descriptor alone is insufficient.
- **Automatic restart is limited to one attempt per session.** No infinite restart loops.
- **Shutdown must prevent orphan processes.** Always wait for backend exit and escalate if needed.
- **IPC senders must be validated.** Reject unapproved origins on every IPC handler.
- **No generic backend proxy may be created.** No `backend:request` or `backend:fetch` IPC channels.
- **Integration changes require real-process tests.** Unit tests with fakes are necessary but not sufficient.
- **Secret-leak tests are mandatory.** Run them after any change to IPC, preload, or renderer.
- **Do not begin Step 21 automatically.** Step 21 requires explicit project-owner instruction.

---

## 22. Phase 4 Lifecycle Manager Rules (Step 21+)

All agents must follow these lifecycle rules:

- **Maintain exactly one canonical backend lifecycle manager.** Never create a second.
- **Every launch must receive a new generation.** `BackendGeneration.next()` is called in `_doStart()`.
- **Every async callback must validate its generation.** Stale callbacks must be silently ignored.
- **Start, stop, restart, and quit must be serialized** via `BackendOperationGate`.
- **Final quit has priority over all other operations.** `markQuitting()` sets the final-quit flag.
- **Status revisions must be monotonic.** `BackendStatusStore` increments revision on every non-duplicate transition.
- **Stale renderer status must be ignored.** Renderer context checks `revision > currentRevision`.
- **Health checks must not overlap.** `BackendHealthScheduler` uses `_currentCheckInFlight` guard.
- **Health monitoring pauses during system suspend.** `BackendPowerEvents` triggers scheduler pause.
- **Resume requires authenticated revalidation.** `healthScheduler.resume()` triggers immediate check.
- **Automatic restart remains limited to one.** `BackendRestartBudget.canAutoRestart()` enforces this.
- **No lifecycle history reaches renderer.** `BackendLifecycleHistory` is main-process-only.
- **No token, host, port, PID, command, or raw logs may be exposed.** Step 20 boundary preserved.
- **No lifecycle state may be persisted.** Memory-only.
- **Lifecycle changes require race and cleanup tests.** See `backend-lifecycle-races.test.ts`.
- **Do not begin Step 22 automatically.** Step 22 requires explicit project-owner instruction.

---

## 23. Phase 4 Job System Rules (Step 22+)

All agents must follow these job-system rules:

- **Production tasks must be statically registered.** Never use dynamic imports, eval, exec, or plugin loading.
- **Renderer-defined task handlers are prohibited.** The renderer cannot define, name, or reference task handlers.
- **Arbitrary code and shell execution are prohibited.** Tasks may only invoke approved statically-registered handlers.
- **Every task requires strict parameter and result models.** Reject unknown fields. Enforce size limits.
- **Queue capacity must remain bounded.** Maximum 100 queued jobs. Return 429 when full.
- **Worker concurrency must remain bounded.** Maximum 2 workers. Verify in tests.
- **Job results must remain size-limited.** Maximum 256 KiB. Fail job if exceeded.
- **Job history remains memory-only until persistence is approved.** Backend restart clears all jobs.
- **Client request IDs are generated in Electron main.** Renderer cannot supply them.
- **Repeated client request IDs must be idempotent.** Same task+params → same job. Different → 409.
- **Renderer may access jobs only through typed preload methods.** No direct HTTP access.

---

## 24. Phase 4 Streaming and Cancellation Rules (Step 23+)

All agents must follow these streaming and cancellation rules:

- **The renderer must never connect to the backend directly.** All SSE and cancel calls go through Electron main via IPC.
- **The SSE token must only appear in the Authorization header.** Never in URLs, query strings, body, or renderer-visible fields.
- **Job events forwarded to the renderer must pass `isJobEventEnvelope()`.** Reject envelopes containing `token`, `password`, or `auth_token`.
- **`isValidJobIdForCancel()` must be called before forwarding cancel requests.** Enforce UUID v4 format.
- **EventBroker history is bounded to 1,000 events.** Never remove this limit without explicit approval.
- **Subscriber queues are bounded to 256 entries.** Slow subscribers must be removed.
- **Cancellation is cooperative.** Handlers must check `ctx.is_cancellation_requested()` or call `ctx.checkpoint()`. No forced process termination without grace period.
- **`CANCELLABLE_STATES` is `{queued, running}` (backend).** The `cancelling` state means cancellation is already in progress.
- **Terminal jobs return the current snapshot from `cancel_job()` — no error.** Only `cancelling` raises 409.
- **Progress must never crash a job handler.** `ProgressReporter` swallows all exceptions internally.
- **The fallback poll interval is 5 seconds, not 1 second.** Do not reintroduce 1s polling.
- **Do not begin Step 24 automatically.** Step 24 requires explicit project-owner instruction.

---

## 25. Phase 4 Observability Rules (Step 24+)

All agents must follow these observability rules:

- **Never log token, authorization header, request body, response body, job parameters, or job results.** Structured logs may include event, request_id, correlation_id, job_id, error_code, duration_ms, status_code only.
- **Apply redaction before in-memory retention, file serialization, and IPC forwarding.** Never trust that a log line is safe before redacting.
- **Active tokens must be registered for string-level redaction.** Call `register_active_token` after backend startup.
- **Log rotation uses Node stdlib only.** No external packages. Maximum 5 MiB active file, 5 rotated files, 32 KiB per line.
- **Write failures must not crash Electron.** Mark sink degraded. Never retry in a tight loop.
- **Never upload logs.** No telemetry, no remote logging, no crash-report upload.
- **Deep health must be lightweight.** No filesystem scan, no external network, no process enumeration. Target under 250ms.
- **Database remains not-configured.** Do not implement persistence until Step 25+.
- **Health history is memory-only.** Never persist, never expose full history to renderer.
- **Health IPC: health:get, health:refresh, health:changed only.** Renderer cannot supply URL, timeout, or component list.
- **Do not begin Phase 5 Step 25 automatically.** Step 25 requires explicit project-owner instruction.

---

## 26. Phase 5 Database Rules (Step 25+)

All agents must follow these database rules:

- **The Python backend exclusively owns the SQLite database.** Electron main must never open SQLite directly.
- **The renderer cannot select the database path.** The path comes from Electron's approved application data directory only.
- **Database path must never appear in API responses, health responses, or any IPC payload.**
- **Use Python stdlib `sqlite3` only.** No ORM, no Alembic, no SQLAlchemy, no external packages.
- **Every connection must apply required pragmas.** foreign_keys=ON, busy_timeout=5000, synchronous=NORMAL. WAL mode set on initialization.
- **Never edit an already-applied migration.** Add a new migration for any schema change.
- **Fresh database auto-bootstraps. Existing database requires opt-in `SOVEREIGN_BACKEND_AUTO_APPLY_MIGRATIONS=true`.**
- **Future schema version (database newer than app) must always be rejected.**
- **Checksum mismatch must always be rejected.**
- **No domain tables in Step 25.** No jobs, users, projects, workspaces, models, datasets, agents, tools, memory, conversations.
- **Do not begin Step 26 automatically.** Step 26 requires explicit project-owner instruction.

---

## 27. Phase 5 Profile and Preferences Rules (Step 26+)

All agents must follow these profile and preferences rules:

- **Profile is a singleton: exactly one `local-user` row.** Never create multiple user records.
- **Preferences is a singleton: exactly one `local-preferences` row.** Never create multiple preferences records.
- **Every update requires `expected_revision`.** Mismatched revision returns 409. Never silently overwrite.
- **No sensitive profile fields allowed.** No password, email, avatar, location, API key, credentials, or authentication tokens in profile or preferences tables.
- **Preferences fields are strictly enumerated.** No arbitrary keys, no theme selector, no provider config.
- **Motion preference values: system, reduced, full only.** No other values allowed.
- **Approved route IDs come from the navigation registry.** No external URLs, no slashes in route IDs.
- **No browser storage.** No localStorage, sessionStorage, or IndexedDB for profile or preferences.
- **Renderer receives no database path or database ID.** Status travels through health IPC only.
- **Do not begin Step 27 automatically.** Step 27 requires explicit project-owner instruction.

---

## 28. Phase 5 Project and Workspace Rules (Step 27+)

All agents must follow these project and workspace rules:

- **Hard deletion is not implemented.** Archive is the only removal operation. Never add DELETE endpoints for projects or workspaces.
- **Archiving a project atomically archives all its active workspaces.** Never archive a project without handling its workspaces in the same transaction.
- **Restoring a project does NOT auto-restore workspaces.** Users must explicitly restore each workspace.
- **Workspace type is descriptive only.** It must never trigger scripts, shell commands, file creation, or agent execution.
- **No filesystem workspaces.** Do not create directories, repositories, or Git remotes based on project or workspace records.
- **Selection persists across restarts.** Never store selection in browser storage.
- **Foreign keys must be enforced.** A workspace must always reference a valid project.
- **Name uniqueness is case-insensitive.** Enforce this within the active status scope.
- **Optimistic concurrency on all updates.** expected_revision is required. Never silently overwrite.
- **Do not begin Step 28 automatically.** Step 28 requires explicit project-owner instruction.

---

## 29. Phase 5 Registry Rules (Step 28+)

All agents must follow these registry rules:

- **The renderer must never receive an absolute file path.** Token-only pattern: main generates token → renderer sends token → main resolves token → backend receives path.
- **Selection tokens are single-use, 5-minute TTL, UUID v4.** Never refresh silently. Never persist.
- **No model loading, no inference, no dataset parsing, no artifact execution.** Registry is metadata-only.
- **Denied extensions must always be rejected:** .exe, .dll, .bat, .cmd, .ps1, .sh, .app, .dmg and others.
- **Symlinks must be rejected.** Check before file existence to prevent TOCTOU.
- **Availability refresh never reads file contents.** Check existence and size only.
- **Source path is never returned in API responses, logs, errors, or health.**
- **No files are copied, moved, or deleted.** Archiving does not affect the underlying file.
- **Do not begin Step 29 automatically.** Step 29 requires explicit project-owner instruction.

---

## 30. Phase 5 Schema Migration Governance Rules (Step 29+)

All agents must follow these schema migration governance rules:

- **Migration v5 (`migration-governance`) is immutable.** Never edit `v0005_migration_governance.py` after release. Its checksum is locked.
- **`sovereign_schema_state` has exactly one row (`state_id = 'local-schema'`).** Never insert additional rows.
- **Schema fingerprint is SHA-256 of ordered migration set.** Truncated to 12 chars for API display. Never expose the full 64-char hash in any UI or API response.
- **`MigrationPlanner` is read-only.** It must never mutate the database under any circumstances.
- **`MigrationRunner` acquires the process-level `_MIGRATION_LOCK` before any application.** Concurrent attempts must raise `database_migration_in_progress` immediately — no queuing.
- **Migration failure always rolls back atomically.** On exception, `ROLLBACK` is attempted before re-raising.
- **Failure codes stored in `sovereign_migration_runs.failure_code` are truncated to 64 chars.** No raw SQL, no paths, no stack traces stored.
- **Destructive migrations (`risk_classification = 'destructive'`) are blocked from auto-apply.** They require explicit operator action.
- **Migrations with `requires_backup = True` are blocked until `verified_backup_available = True`.** The backup gate cannot be bypassed automatically.
- **Schema API endpoints never expose: database path, database ID, raw SQL, full fingerprint, auth token, process ID.** `SchemaStatusResponse` and `MigrationPlanResponse` are safe models only.
- **Migration plan is always read-only via the API.** `GET /api/v1/database/migrations/plan` never applies migrations.
- **`--dry-run` for CLI migrate command must not modify the database.** Report only.
- **Do not begin Step 30 automatically.** Step 30 requires explicit project-owner instruction.

---

## 31. Phase 5 Backup and Recovery Rules (Step 30+)

All agents must follow these backup and recovery rules:

- **Backup files are not encrypted.** The UI must always display the unencrypted warning. Never claim ZIP compression is encryption. Never add password-based encryption.
- **Renderer must never receive a file path, backup path, output path, or archive path.** One-time tokens only. Renderer receives safe_name + token.
- **Path tokens are UUID v4, 5-minute TTL, single-use, kind-scoped.** Never reuse. Never persist. Never log. Never return to renderer.
- **Electron main owns all file dialogs.** Renderer cannot provide default path, extension, multi-select, or dialog properties.
- **Archive extraction is never blind.** Always validate: no traversal (..), no absolute paths, no symlinks, no excessive size, no excessive ratio.
- **Restore always requires a safety backup.** Never apply restore without first creating an automatic safety backup.
- **Atomic swap required for restore.** Stage the restored DB before replacing the active DB. Never delete the old DB before the staged copy is verified.
- **Failed restore must roll back automatically.** If post-restore health check fails, restore previous database. Leave failed restore package for inspection.
- **No cloud storage.** No upload, no remote destination, no sync service.
- **No database reset or hard-delete controls.** Archiving is the only removal operation.
- **Model files and datasets are not included in backups.** The database may reference their paths privately.
- **Do not begin Phase 6 Step 31 automatically.** Step 31 requires explicit project-owner instruction.

---

## 32. Phase 6 Hardware Detection Rules (Step 31+)

All agents must follow these hardware detection rules:

- **No hardware fingerprint.** Never hash the snapshot. Never persist a device identity. snapshot_revision is an in-process monotonic counter.
- **No serial numbers.** Never read or store BIOS, disk, GPU, or motherboard serial numbers.
- **No hostname, username, MAC address, IP address.** These fields must never appear in any snapshot, log, or response.
- **No persistent snapshot storage.** Hardware snapshots are memory-only. Cleared on backend restart.
- **No external network.** Hardware detection makes no network calls.
- **No administrator privileges.** All detection uses standard user permissions.
- **Allowlisted probes only.** Only explicitly allowlisted executables with fixed arguments may be run as subprocesses.
- **shell=False always.** No shell execution in hardware detection.
- **2-second probe timeout.** Every subprocess probe is bounded. Failure is non-fatal.
- **Synthetic device IDs only.** Use gpu-0, gpu-1 etc. Never use hardware UUIDs.
- **Detecting a GPU ≠ runtime available.** Always set runtime_available=False and sovereign_runtime_support=not-yet-supported until a runtime step validates support.
- **model_runtime_installed and local_inference_ready are always False in Step 31.** Future runtime steps set these.
- **Do not begin Step 32 automatically.** Step 32 requires explicit project-owner instruction.

---

## 33. Phase 6 Model Discovery Rules (Step 32+)

All agents must follow these model discovery rules:

- **Never call torch.load.** PyTorch metadata is inferred from filename and size only.
- **Never unpickle.** No Python pickle deserialization of model files.
- **trust_remote_code is always False.** No dynamic code execution from model packages.
- **Never follow symlinks.** Reject symlinks at root and during traversal.
- **Scan boundaries are enforced.** Max depth 4, max entries 10000, max 30s, max candidates 500.
- **Private paths never reach renderer.** Use source tokens (5-min TTL, single-use).
- **No files are copied, moved, or deleted.** Registry is metadata-only.
- **No network access.** No HuggingFace, no model registries, no package downloads.
- **No ForgeMind integration.** Model discovery must not import or call ForgeMind.
- **Detection confidence must be accurate.** verified=GGUF header, reported=JSON config, inferred=filename only.
- **Never claim runtime support without verification.** runtime_available=False until a runtime adapter validates.
- **Do not begin Step 33 automatically.** Step 33 requires explicit project-owner instruction.

---

## 34. Phase 6 Runtime Adapter Rules (Step 33+)

All agents must follow these runtime adapter rules:

- **Never call torch.load on arbitrary files.** The Transformers adapter uses AutoModel.from_pretrained with local_files_only=True. No unsafe pickle loading.
- **trust_remote_code is always False.** No dynamic code execution from model packages.
- **Safetensors-only for Transformers.** .bin/.pt/.pth weights require unsafe pickle — not supported.
- **One active inference at a time.** MAX_SIMULTANEOUS_INFERENCE_JOBS = 1. The coordinator enforces this with a lock.
- **Prompt and output are never logged or persisted.** Log only safe metadata (finish_reason, duration_ms).
- **Fixed smoke-test prompt only.** No general prompt editor. No user-configurable test prompts.
- **llama.cpp executable is allowlisted and verified.** No renderer-supplied paths or flags.
- **No downloading, no installing.** Missing runtimes report not-installed truthfully.
- **No runtime installation.** Step 33 detects and uses existing installed runtimes only.
- **GenerateOnceResult must never echo the prompt.**
- **No chat sessions, no token streaming in Step 33.** Those belong to Steps 35–36.
- **Do not begin Step 34 automatically.** Step 34 requires explicit project-owner instruction.

---

## 35. Phase 6 Model Profile Rules (Step 34+)

All agents must follow these model profile rules:

- **Never quantize model files.** Step 34 detects and records existing quantization — never modifies files.
- **Never convert model formats.** No format conversion tools, no format conversion commands.
- **Quantization confidence must be accurate.** verified=GGUF header, reported=manifest, inferred=filename, unknown=insufficient data.
- **One active default profile per model.** Enforced in a single transaction. Archiving the default requires selecting another first.
- **No hard deletion of profiles.** Archive only. `delete_profile` must not exist.
- **Profile recommendations are advisory only.** User must explicitly approve before applying as a new profile.
- **No hardware fingerprint from recommendations.** Do not hash or persist stable hardware identity.
- **Recommendations expire after 24 hours.** Maximum 5 recommendations per model.
- **Profile fields must not include:** prompt, system_prompt, executable_path, command, env, or shell arguments.
- **Profile test uses fixed smoke-test prompt only.** No user-editable test prompts.
- **No quantization execution tools.** No subprocess calls to quantization binaries.
- **No auto-apply of recommendations.** User must explicitly create profile from recommendation.
- **Do not begin Step 35 automatically.** Step 35 requires explicit project-owner instruction.
