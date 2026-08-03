# Rollback and Disaster Recovery

> **Status:** Confirmed for Phase 1 Step 6

---

## 1. Rollback Principles

- Every migration wave must define a return point before work begins
- Rollback must be **non-destructive** — the source artifacts are never deleted
- Rollback must be **tested** before any cutover proceeds
- Rollback must be **documented** and owned by a specific phase team
- Rollback must not require destructive operations (`git reset --hard`, data deletion, artifact recreation)

---

## 2. Wave Rollback References

| Wave | Return Point | Schema Version | Artifact Format | Configuration |
|---|---|---|---|---|
| Wave 0 | `forgemind-legacy-v0.1.0` + `8ff7992` | N/A (no schema yet) | Original formats | Original JSON files |
| Wave 1 | Step 6 commit (`phase-1/step-6-migration-roadmap`) | N/A | Original | Original |
| Wave 2 | Wave 1 completion commit | `legacy-0.1.0` | Original | Original |
| Wave 3 | Wave 2 completion commit | `legacy-0.1.0` | Original | Original |
| Wave 4 | Wave 3 completion commit | Backend v1.0 | Original | Original |
| Wave 5 | Wave 4 completion commit | DB schema v1 | Original (not moved) | Original |
| Wave 6 | Wave 5 completion commit | Model runtime v1 | Original | Original |
| Waves 7–12 | Previous wave completion commit | Per-subsystem | Per-subsystem | Per-subsystem |
| Wave 13 | Wave 12 completion commit | Adapter v1 per subsystem | Original + new artifacts | Legacy + Sovereign |
| Waves 14–15 | Previous wave completion commit | Per-subsystem | Per-subsystem | Per-subsystem |

---

## 3. Rollback Triggers

The following conditions trigger a rollback investigation:

| Trigger | Severity | Response |
|---|---|---|
| Data corruption (any artifact overwritten or corrupted) | Critical | Immediate rollback; halt wave |
| Checkpoint load failure after migration | Critical | Rollback to previous wave |
| Tokenizer mismatch (IDs differ from expected) | Critical | Halt; rollback tokenizer adapter |
| CLI regression (existing command changes behavior) | High | Rollback CLI changes |
| Security failure (trust boundary violated) | Critical | Immediate rollback; security review |
| Privacy failure (unauthorized data transfer) | Critical | Immediate rollback |
| Performance collapse (>50% degradation vs. baseline) | High | Rollback; investigate |
| Crash regression (new crashes not in baseline) | High | Rollback; fix |
| Test regression (passing tests become failing without explanation) | High | Halt; rollback if unexplained |
| User-approved rollback request | User-defined | Proceed per rollback procedure |

---

## 4. Rollback Procedures

### Wave-Level Git Rollback

```bash
# Read-only verification — check what changed in the wave
git log <previous-commit>..<current-commit> --oneline

# Switch to the previous commit branch (non-destructive)
git switch <previous-wave-branch>

# Verify ForgeMind tests still pass from previous state
python -m pytest -p no:cacheprovider
```

**Do NOT use:**
- `git reset --hard` — destroys uncommitted work
- `git clean -fd` — deletes untracked files
- Force-push — rewrites remote history

---

### Database Rollback

When a database migration has been applied:

1. Stop the backend process
2. Restore the database from the pre-migration backup (required by migration procedure)
3. Verify the backup hash matches the pre-migration hash
4. Restart with the previous backend version
5. Confirm all previous operations are still accessible

**Database rollback pre-condition:** A backup must exist before every migration is applied.
Migrations without a backup are blocked.

---

### Artifact Rollback

When a converted artifact (tokenizer, checkpoint, shard) needs to be rolled back:

1. Verify the original artifact hash matches the recorded pre-conversion hash
2. Delete or archive the converted artifact
3. Confirm original artifact is accessible at its original path
4. Update artifact registry to remove or revert the converted record
5. Run artifact validation tests against the original

---

### Adapter Mode Rollback

When a subsystem has been cut over to Native Sovereign Mode and needs to roll back:

1. Set the feature flag: `SOVEREIGN_<SUBSYSTEM>_MODE = "adapter"`
2. Verify adapter mode produces expected outputs
3. Log rollback event in the audit store
4. File a regression report
5. Do not delete the native implementation (needed for debugging)

---

## 5. Data Preservation Rules During Rollback

| Data Type | Rule |
|---|---|
| Legacy source files | Never deleted during rollback |
| Original tokenizer files | Preserved at original path |
| Original checkpoint files | Preserved at original path |
| Original shard files | Preserved at original path |
| Converted artifacts | Archived (not deleted) |
| Database | Restored from backup — backup preserved |
| User workspace data | Never automatically modified during rollback |

---

## 6. Recovery Time Objectives

These are targets for migration work — not production SLAs.

| Failure Type | Target Recovery Action | Target Duration |
|---|---|---|
| Git rollback to previous wave | `git switch` + test run | < 30 minutes |
| Artifact rollback (single file) | Hash verification + registry update | < 15 minutes |
| Database rollback | Restore from backup | < 30 minutes |
| Feature flag rollback | Flag change + backend restart | < 5 minutes |
