# Documentation and Change Management

> **Status:** Defined — Phase 2 Step 8

---

## 1. Documentation Required for Public Interfaces

Every public function, class, method, and module must be documented with:

| Field | Required | Notes |
|---|---|---|
| Purpose | Yes | What it does (1–2 sentences) |
| Inputs | Yes for non-obvious | Parameter names, types, constraints |
| Outputs | Yes | Return type and meaning |
| Errors | Yes | Which exceptions can be raised and when |
| Side effects | Yes | File writes, network calls, state changes |
| Permissions | If applicable | What permission is required to call this |
| Security notes | If applicable | Injection risks, secret handling |
| Examples | For complex APIs | Show a typical usage pattern |
| Version | If versioned | When added or changed |

---

## 2. Comment Rules

**Write comments to explain:**
- *Why* the code does something (the reasoning, constraint, or tradeoff)
- Non-obvious constraints or backward-compatibility requirements
- Security decisions (why a particular pattern was chosen)
- Known limitations and future work

**Do not write comments that:**
- Restate what the code clearly says
- Describe obvious syntax
- Are outdated descriptions of code that has changed

```python
# Good — explains WHY, not WHAT
# weights_only=True prevents arbitrary code execution via pickle deserialization
# in untrusted checkpoint files (addresses ARCH-RISK-011)
payload = torch.load(path, map_location="cpu", weights_only=True)

# Bad — restates the obvious
# Load the checkpoint payload from the path
payload = torch.load(path, map_location="cpu", weights_only=True)
```

---

## 3. TODO Rules

Every TODO comment must include:

```python
# TODO(issue:SOV-123): Replace this hardcoded timeout with configurable value.
# Risk: Users on slow hardware may hit timeout errors during model loading.
# Exit condition: Phase 5 step where model loading config is introduced.
timeout = 60
```

**Required fields:**
- Owner or issue reference (GitHub issue, ADR, or ticket)
- Reason the TODO exists
- Risk of leaving it unresolved
- Exit condition (when can this TODO be removed)

**Forbidden:**
```python
# TODO: fix later
# TODO: clean this up
# TODO: hacky
```

---

## 4. Breaking Change Requirements

A breaking change (any change that changes the contract visible to another component) requires:

1. **Decision record** — `docs/sovereign/DECISION_LEDGER.md` entry with the decision ID
2. **Migration plan** — documented in `docs/sovereign/migration/` or the relevant ADR
3. **Compatibility analysis** — what breaks, who is affected
4. **Tests** — the new contract is tested, and the old contract behavior is documented
5. **Documentation update** — affected docs updated before the change ships
6. **Changelog entry** — visible in `docs/CHANGELOG.md`
7. **Approval** — project owner written approval

---

## 5. Changelog Rules

The changelog (`docs/CHANGELOG.md`) must record:

**Include:**
- User-visible feature additions
- Bug fixes that users would notice
- Performance improvements that affect user experience
- Breaking changes to APIs, formats, or schemas
- Security fixes
- Deprecations

**Exclude:**
- Trivial formatting changes
- Internal refactors with no user-visible effect
- Test additions
- Documentation-only changes (unless significant)

**Format:**
```markdown
### [Phase X, Step Y] Feature or Fix Name

- Brief description of what changed and why
- Migration note if this is a breaking change
- Reference to ADR or decision ledger if applicable
```

---

## 6. Deprecation Rules

A feature may be deprecated only when:
1. A verified replacement exists
2. Compatibility tests confirm the replacement covers all documented use cases
3. A deprecation warning is emitted when the deprecated interface is used
4. A minimum support period has been announced
5. A migration guide is published
6. Project-owner approval is recorded

**Deprecation warning format (Python):**
```python
import warnings

def old_function():
    warnings.warn(
        "old_function() is deprecated and will be removed in Sovereign v2.0. "
        "Use new_function() instead. See migration guide: docs/sovereign/migration/...",
        DeprecationWarning,
        stacklevel=2,
    )
```

---

## 7. Architecture Decision Records

New ADRs must be created for:
- Technology stack decisions
- Significant architectural changes
- Cross-boundary exception approvals
- Breaking change approvals
- Dependency additions requiring justification
- Security architecture decisions

ADR location: `docs/sovereign/architecture/adr/ADR-<NNN>-<KEBAB-TITLE>.md`
Migration ADR location: `docs/sovereign/migration/adr/ADR-MIG-<NNN>-<TITLE>.md`
