# Local Git Tool Contracts

All 17 Git tools are registered as static Step 51 manifests under `services/sovereign-backend/src/sovereign_backend/tools/manifests/git/`:

- **Read-only inspection**:
  - `git.repository.discover`
  - `git.repository.status`
  - `git.repository.diff`
  - `git.repository.commit_diff`
  - `git.repository.branches`
  - `git.repository.history`
  - `git.repository.commit_details`
  - `git.repository.health`
- **Two-phase proposal & execution**:
  - `git.stage.propose` / `git.stage.apply`
  - `git.unstage.propose` / `git.unstage.apply`
  - `git.branch.create.propose` / `git.branch.switch.propose`
  - `git.commit.propose` / `git.commit.apply`
  - `git.revert.propose`

All contracts operate exclusively on opaque `repository_id`, `workspace_root_id`, `proposal_id`, and workspace-relative paths. Raw filesystem paths are never returned to the renderer.
