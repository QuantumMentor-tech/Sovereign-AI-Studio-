# Migration Test Strategy

> **Status:** Confirmed for Phase 1 Step 6

---

## 1. Test Layers

### Layer 1: Baseline Tests

**Definition:** The original ForgeMind test suite. Must pass throughout the entire migration.

**Current state:** 123 tests, 103 passing, 11 pre-existing failures (documented in Step 1 audit).

**Rule:** No migration wave may cause new failures in the baseline test suite.
Pre-existing failures are documented and tracked; they do not block waves but must be fixed in Wave 2.

**Wave:** All waves (continuous)

---

### Layer 2: Contract Tests

**Definition:** Tests that verify adapter inputs and outputs conform to their declared schemas.

**Examples:**
- `ForgeMindConfigAdapter` receives a path and returns a dict with expected keys
- `ForgeMindTrainingAdapter.run_training_job()` accepts a `TrainingJobRequest` and returns `TrainingJobResult`
- ForgeMind exceptions are correctly mapped to Sovereign error types

**Wave:** Wave 13 (adapter implementation)

---

### Layer 3: Compatibility Tests

**Definition:** Tests that verify legacy artifacts (tokenizers, shards, checkpoints, configs) remain loadable and produce expected results.

**Examples:**
- Legacy tokenizer loads and produces same token IDs as baseline
- Legacy shard loads with `numpy.memmap` and correct token count
- Legacy checkpoint loads and model produces correct output shape
- Legacy config JSON loads and produces correct `LocalForgeConfig` fields

**Wave:** Wave 2 (harness established), Wave 13 (full validation)

---

### Layer 4: Golden Tests

**Definition:** Tests that compare actual outputs to pre-approved expected outputs.

**Examples:**
- `python main.py --version` produces exactly the expected output (minus date-specific fields)
- `python main.py --help` produces exactly the expected argument list
- CLI exit codes match expected values per command
- Model forward pass on fixed input produces expected logits shape

**Wave:** Wave 2 (snapshots captured), maintained through all waves

---

### Layer 5: Round-Trip Tests

**Definition:** Tests for configuration and artifact conversion: original → converted → back-to-original = identical.

**Examples:**
- Load legacy config → produce Sovereign config object → serialize back to equivalent JSON → compare
- Load tokenizer → encode test strings → compare IDs to baseline encoding
- Load checkpoint → inspect all required fields → confirm all present and correctly typed

**Wave:** Wave 2 (config round-trips), Wave 13 (full artifact round-trips)

---

### Layer 6: Dual-Run Tests

**Definition:** Tests that run both the legacy path and the new path on the same input and compare outputs.

**Examples:**
- ForgeMind training adapter vs. direct `train.run_training_loop()`: same loss after N iterations
- ForgeMind tokenizer adapter vs. direct `src/tokenizer_io.encode_text()`: same token IDs
- ForgeMind diagnostics adapter vs. direct `diagnostics.run_unified_dashboard()`: same status fields

**Wave:** Wave 13 (before any adapter cutover)

---

### Layer 7: Rollback Tests

**Definition:** Tests that verify restoration procedures work correctly.

**Examples:**
- Git rollback to previous wave branch: ForgeMind tests still pass
- Feature flag rollback from `"native"` to `"adapter"`: adapter produces same output as before
- Database rollback from backup: all previous records accessible

**Wave:** Verified before each Gate E cutover

---

### Layer 8: Security Tests

**Definition:** Tests that verify no permission or trust-boundary regression was introduced.

**Examples:**
- Session token does not appear in log output after any migration change
- Backend still rejects non-loopback requests after any change
- Tool workspace scope enforcement still blocks out-of-scope file access
- Local-only mode still produces zero external network calls

**Wave:** Wave 14 (comprehensive), but critical rules verified from Wave 4

---

### Layer 9: Privacy Tests

**Definition:** Tests that verify no unapproved data transfer or retention was introduced.

**Examples:**
- No ForgeMind training data automatically moved to new location
- No corpus text appears in audit logs without user opt-in
- Local-only mode produces no external requests after Wave 8

**Wave:** Wave 14 (comprehensive), privacy gates from Wave 8

---

### Layer 10: Performance Tests

**Definition:** Tests that compare resource and latency changes between legacy and migrated paths.

**Examples:**
- Adapter-mode training vs. legacy-mode training: within 10% of legacy wall-clock time
- Checkpoint load latency through adapter vs. direct: within defined threshold
- Model forward pass through adapter vs. direct: within 5% latency

**Wave:** Wave 13 (per adapter), Wave 14 (comprehensive benchmarks)

---

### Layer 11: Cross-Platform Tests

**Definition:** Tests that verify migration behavior on Windows, macOS, and Linux.

**Examples:**
- Path resolution produces correct results on all three platforms
- `PYTHONUTF8=1` fix resolves charmap issue on Windows
- Adapter process spawning works on all three platforms

**Wave:** Wave 2 (baseline), Wave 10 (comprehensive CI), Wave 14 (hardening)

---

## 2. Test Wave Assignment

| Test Layer | Wave First Required | Continuous Through |
|---|---|---|
| Baseline tests | Wave 0 | All waves |
| Contract tests | Wave 13 | Wave 14+ |
| Compatibility tests | Wave 2 | All waves |
| Golden tests | Wave 2 | All waves |
| Round-trip tests | Wave 2 | Wave 13+ |
| Dual-run tests | Wave 13 | Wave 13 |
| Rollback tests | Before each Gate E | Per wave |
| Security tests | Wave 4 (critical) | Wave 14 (comprehensive) |
| Privacy tests | Wave 8 (critical) | Wave 14 (comprehensive) |
| Performance tests | Wave 13 (per adapter) | Wave 14 (comprehensive) |
| Cross-platform tests | Wave 2 (baseline) | Wave 10 (CI), Wave 14 |

---

## 3. Migration Evidence Requirements

Every completed wave must produce:

| Evidence Item | Required For |
|---|---|
| Source commit and target commit | All waves |
| Compatibility report (test results) | All waves |
| Artifact hash before and after | Waves involving artifact operations |
| Known differences list | Waves involving dual-run |
| Security review sign-off | Waves 4, 8, 13, 14 |
| Privacy review sign-off | Waves 8, 13, 14 |
| Performance comparison | Wave 13, 14 |
| Rollback test confirmation | Before every Gate E |
| Project owner approval record | Gate E |

No wave is complete without its evidence package.
