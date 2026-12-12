# Git Proposal and Approval Workflow

Local Git mutations follow a strict two-phase lifecycle:
1. **Propose (`awaiting-approval`)**: Captures `expected_head`, `expected_branch`, `expected_repo_revision`, validated payload, and sanitized preview. Expires after 10 minutes.
2. **Approve / Reject**: Requires explicit human action with optimistic revision check (`expected_revision`).
3. **Apply (`applied` | `conflicted` | `invalid`)**:
   - Verifies `state == "approved"` and non-expired `expires_at`.
   - Requires a non-empty Step 48 `authorization_grant_id`.
   - Acquires an exclusive `sovereign_git_operation_locks` row for the repository.
   - Verifies HEAD and branch match `expected_head` / `expected_branch` (marks `conflicted` if drifted).
   - Executes the fixed-argument local Git command and updates repository metadata + revision.
