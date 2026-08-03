# Migration Risk Register

> **Status:** Confirmed for Phase 1 Step 6

Risk IDs: `MIG-RISK-<NUMBER>`
Severity: Critical / High / Medium / Low
Likelihood: High / Medium / Low

---

| Risk ID | Risk | Severity | Likelihood | Impact | Prevention | Detection | Rollback | Owner Phase |
|---|---|---|---|---|---|---|---|---|
| MIG-RISK-001 | Loss of Git history | High | Low | Permanent loss of change provenance | Create monorepo structure without `git filter-repo` rewrites; preserve existing repo in `legacy/` | Check `git log` after any restructuring | Restore from archived original | Phase 2 |
| MIG-RISK-002 | Accidental source rewrite | Critical | Medium | ForgeMind behavior silently changed | Adapter-first principle; no modifications to files under `src/`; code review required | Diff `src/` against `forgemind-legacy-v0.1.0` after every commit | `git switch forgemind-legacy-v0.1.0` | Phase 2 |
| MIG-RISK-003 | CLI incompatibility | High | High | Existing workflows break; users unable to use learned commands | Golden output tests; CLI compatibility test suite; semantic preservation rule | Golden test regression | Rollback to previous wave commit | Phase 2 |
| MIG-RISK-004 | Configuration drift | High | Medium | Legacy configs no longer valid; training jobs fail | Unknown-field preservation; schema version tracking; round-trip tests | Config round-trip test failures | Restore original config files from git | Phase 4/5 |
| MIG-RISK-005 | Tokenizer mismatch | Critical | Low | Model produces wrong outputs; checkpoints unusable | Token ID immutability rule; round-trip tests; mismatch blocks model loading | Tokenizer compatibility tests | Use original tokenizer file | Phase 15 |
| MIG-RISK-006 | Shard incompatibility | High | Low | Training data unloadable; training fails | Immutability rule; dtype and count verification; shard adapter tests | Shard compatibility tests | Use original shard files | Phase 15 |
| MIG-RISK-007 | Checkpoint corruption | Critical | Low | Training history unrecoverable; models unusable | Immutability rule; hash recording; `weights_only=True` enforcement | Checkpoint load tests; hash verification | Use original checkpoint file | Phase 14/15 |
| MIG-RISK-008 | Resume-training incompatibility | High | Medium | Training cannot resume from existing checkpoints | Preserve optimizer state loading; verify `next_iteration` logic; resume compatibility tests | Resume test showing step count mismatch | Roll back adapter code | Phase 15 |
| MIG-RISK-009 | Inference output regression | High | Medium | Generated text quality or stop behavior changes | Golden inference tests with controlled seed; dual-run comparison | Output comparison tests | Roll back inference adapter | Phase 15 |
| MIG-RISK-010 | Device-behavior regression | Medium | Medium | CUDA/MPS/CPU differences emerge after migration | Preserve `src/device.py` behavior; test on each device type | Device-specific test failures | Roll back device detection adapter | Phase 6 |
| MIG-RISK-011 | Test weakening | Critical | Medium | Regressions hidden by weakened assertions; compatibility breaks go undetected | Prohibition on deleting or weakening test assertions; test count monitoring | Test count decrease alert | Restore deleted/modified tests from git | All phases |
| MIG-RISK-012 | Hidden cloud dependency | High | Low | Local-only mode violated; private data sent to external service | Local-only mode enforcement in Policy Engine; network audit in CI | Network traffic test in local-only mode | Roll back network-affected changes | Phase 7/8 |
| MIG-RISK-013 | Secret exposure | Critical | Low | API keys or session tokens in logs or source code | Secret scanning in CI; no plaintext secrets in source; OS credential manager | Secret scan CI gate | Rotate credential; remove from logs/source | All phases |
| MIG-RISK-014 | Private data copying | Critical | Low | User corpus or training data copied without consent | No-automatic-copy rule; registration-first strategy; approval required | Artifact path audit | Delete unauthorized copy; restore original location | Phase 2/5 |
| MIG-RISK-015 | Database corruption | High | Low | All registered metadata lost or inconsistent | WAL mode; transactional migrations; backup before every migration; rollback tested | Migration test failures | Restore from pre-migration backup | Phase 5 |
| MIG-RISK-016 | Artifact-path breakage | High | High | Models, checkpoints, tokenizers no longer findable | Registration-first (no relocation before Path 5); path audit tests | Artifact registry integrity tests | Update registry paths; do not move files | Phase 5 |
| MIG-RISK-017 | Adapter duplication | Medium | High | Business logic copied into adapter; divergence over time | Adapter-first rule: adapters call, not copy; code review | Diff between adapter and original module | Remove duplicated logic; revert to calling original | Phase 15 |
| MIG-RISK-018 | Permanent feature flags | Medium | High | Flags never expire; hidden architecture decisions accumulate | Flag expiration criteria documented; flags removed after cutover | Flag age audit | Force-remove flag; document the architectural state | Phase 2+ |
| MIG-RISK-019 | Incomplete rollback | High | Medium | Cannot restore previous state after failed cutover | Rollback tested before every Gate E; non-destructive rollback only | Rollback test failures | Use git reference + artifact restore | Per wave |
| MIG-RISK-020 | Legacy removal too early | Critical | Medium | Working feature removed before replacement is verified | Removal policy requires verified replacement + support period + owner approval | Regression reports after removal | Restore from git tag | Any phase |
| MIG-RISK-021 | Cross-platform divergence | High | High | Feature works on Windows but fails on macOS or Linux | Platform-specific tests in CI; path portability; `PYTHONUTF8=1` enforced | Cross-platform CI failures | Fix platform adapter; not legacy code | Phase 2+ |
| MIG-RISK-022 | Packaging path changes | Medium | Medium | Installation paths break existing user setups | Packaging design preserves user-data paths; upgrade path documented | Install and upgrade tests | Rollback to previous package version | Phase 18 |
| MIG-RISK-023 | Plugin incompatibility | Medium | Low | Future plugins break when ForgeMind Model Lab interface changes | Plugin capability manifests; adapter interface version contracts | Plugin compatibility tests | Use adapter version rollback | Phase 13 |
| MIG-RISK-024 | Model Lab UI and CLI disagreement | High | Medium | Desktop shows different state than CLI; user confusion | Dual-run comparison; shared data source (registry); both UI and CLI read same adapter | Disagreement detection in dual-run | Roll back UI or CLI to adapter mode | Phase 15 |
| MIG-RISK-025 | Performance degradation | Medium | High | Adapter overhead makes Model Lab operations unacceptably slow | Performance tests per adapter; threshold defined before cutover | Performance regression in CI | Roll back to legacy mode; optimize adapter | Phase 13/15 |
| MIG-RISK-026 | torch.load() unsafe deserialization | Critical | Medium | Malicious checkpoint executes arbitrary code | `weights_only=True` mandatory in all adapter code; hash verification before load | Security test for weights_only enforcement | Block loading; quarantine checkpoint | Phase 14/15 |
| MIG-RISK-027 | Windows charmap encoding failure | High | High | All Rich emoji output fails silently; commands return exit code 1 | Set `PYTHONUTF8=1` in backend environment; fix in Wave 2 | CLI compatibility tests on Windows | Set environment variable; rerun test | Phase 2 |
| MIG-RISK-028 | Monorepo creation breaks ForgeMind import paths | Critical | High | `import src.model` fails after restructuring | Update import paths in Wave 2; run ForgeMind test suite after every structural change | ForgeMind test suite run | Restore original directory structure | Phase 2 |
