# Sovereign AI Studio — Local Git and Repository Management (Step 54)

Step 54 introduces a dedicated, local-only Git adapter and repository-management tool suite (`sovereign_backend.git_tools`) bound to Step 52 approved workspace roots, Step 48 single-use authorization grants, and Step 51 static tool manifests.

## Key Guarantees
- **Local-only**: Remote operations (`clone`, `fetch`, `pull`, `push`, `remote`, `lfs`, `submodule`) are unconditionally blocked.
- **No free-form shell**: Every Git invocation uses `subprocess.run(..., shell=False)` with fixed executable and argument arrays.
- **Hook, filter, and external-helper isolation**: `core.hooksPath` is pinned to an empty sandbox directory, `core.fsmonitor=false`, `core.pager=cat`, and custom `.gitattributes` filters (`filter=`, `diff=`, `merge=`, `clean=`, `smudge=`) are rejected before inspection or mutation.
- **Two-phase mutation**: `stage`, `unstage`, `create-branch`, `switch-branch`, `commit`, and `revert-commit` require a validated proposal, human approval, single-use authorization grant, and repository lock.
- **ForgeMind preservation**: Repositories outside approved workspace roots (including the host ForgeMind repository) cannot be discovered or modified.

## Documents
- [GIT_ADAPTER_SECURITY_ARCHITECTURE.md](./GIT_ADAPTER_SECURITY_ARCHITECTURE.md)
- [REPOSITORY_BOUNDARY_POLICY.md](./REPOSITORY_BOUNDARY_POLICY.md)
- [GIT_ENVIRONMENT_AND_CONFIG_ISOLATION.md](./GIT_ENVIRONMENT_AND_CONFIG_ISOLATION.md)
- [GIT_HOOK_FILTER_AND_EXTERNAL_PROCESS_POLICY.md](./GIT_HOOK_FILTER_AND_EXTERNAL_PROCESS_POLICY.md)
- [LOCAL_GIT_TOOL_CONTRACTS.md](./LOCAL_GIT_TOOL_CONTRACTS.md)
- [GIT_PROPOSAL_AND_APPROVAL_WORKFLOW.md](./GIT_PROPOSAL_AND_APPROVAL_WORKFLOW.md)
- [GIT_CONFLICT_AND_RECOVERY_POLICY.md](./GIT_CONFLICT_AND_RECOVERY_POLICY.md)
- [GIT_ADVERSARIAL_TEST_BASELINE.md](./GIT_ADVERSARIAL_TEST_BASELINE.md)
- [GIT_TOOL_MANIFEST.json](./GIT_TOOL_MANIFEST.json)
