"""
Step 54: Git and Repository Management Tools — unit, adversarial, policy,
sanitization, two-phase proposal, locking, and recovery tests.
"""
from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.git_tools import (
    BLOCKED_GIT_SUBCOMMANDS,
    BranchValidationError,
    CustomFilterBlockedError,
    GitInvocationPolicyError,
    GitToolsService,
    RepositoryLockError,
    assert_no_custom_filters,
    discover_trusted_git,
    run_safe_git,
    validate_local_branch_name,
    validate_local_repository,
)
from sovereign_backend.git_tools.models import GitOperationRecord, utc_now_iso
from sovereign_backend.workspace_tools import WorkspaceToolsService


def _init_real_git_repo(repo_dir: Path) -> None:
    subprocess.run(["git", "-c", "core.autocrlf=false", "init", "-b", "main"], cwd=str(repo_dir), check=True, capture_output=True)
    subprocess.run(["git", "-c", "core.autocrlf=false", "config", "user.name", "Local Tester"], cwd=str(repo_dir), check=True, capture_output=True)
    subprocess.run(["git", "-c", "core.autocrlf=false", "config", "user.email", "tester@example.invalid"], cwd=str(repo_dir), check=True, capture_output=True)
    (repo_dir / "README.md").write_text("# Sovereign Test Repo\n", encoding="utf-8", newline="\n")
    subprocess.run(["git", "-c", "core.autocrlf=false", "add", "README.md"], cwd=str(repo_dir), check=True, capture_output=True)
    subprocess.run(["git", "-c", "core.autocrlf=false", "commit", "-m", "Initial commit"], cwd=str(repo_dir), check=True, capture_output=True)


@pytest.fixture
def git_env(tmp_path):
    data_dir = tmp_path / "app_data"
    data_dir.mkdir()
    cfg = DatabaseConfig(data_dir=data_dir)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())

    ws_dir = tmp_path / "proj"
    ws_dir.mkdir()
    _init_real_git_repo(ws_dir)

    ws_svc = WorkspaceToolsService(cfg.db_path, sovereign_data_dir=data_dir)
    root = ws_svc.roots.register_root(project_id="p1", workspace_id="w1", safe_name="proj", raw_path=str(ws_dir))
    git_svc = GitToolsService(cfg.db_path, workspace_tools_service=ws_svc)
    return cfg, ws_dir, ws_svc, root, git_svc


def test_migration_v26_tables_exist(git_env):
    cfg, *_ = git_env
    assert LATEST_VERSION >= 26
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        names = {r["name"] for r in rows}
    expected = {
        "sovereign_git_repositories",
        "sovereign_git_repository_validations",
        "sovereign_git_change_snapshots",
        "sovereign_git_operation_proposals",
        "sovereign_git_operations",
        "sovereign_git_operation_locks",
    }
    assert expected.issubset(names)


def test_discover_trusted_git(git_env):
    _, ws_dir, *_ = git_env
    info = discover_trusted_git(workspace_root_path=ws_dir)
    assert info.available is True
    assert info.version is not None
    assert info._private_path is not None


def test_rejects_bare_and_gitfile_repositories(tmp_path):
    ws_dir = tmp_path / "ws"
    ws_dir.mkdir()

    bare = ws_dir / "bare_repo"
    bare.mkdir()
    subprocess.run(["git", "init", "--bare"], cwd=str(bare), check=True, capture_output=True)
    res_bare = validate_local_repository(bare, workspace_root=ws_dir)
    assert res_bare.valid is False
    assert res_bare.state == "unsupported"

    linked = ws_dir / "linked_wt"
    linked.mkdir()
    (linked / ".git").write_text("gitdir: ../elsewhere/.git/worktrees/wt1\n", encoding="utf-8")
    res_linked = validate_local_repository(linked, workspace_root=ws_dir)
    assert res_linked.valid is False
    assert res_linked.state == "unsupported"


def test_blocks_custom_filters_in_gitattributes(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".gitattributes").write_text("*.secret filter=evil_clean_smudge\n", encoding="utf-8")
    with pytest.raises(CustomFilterBlockedError):
        assert_no_custom_filters(repo)


def test_blocks_remote_and_destructive_git_subcommands(git_env):
    _, ws_dir, *_ = git_env
    info = discover_trusted_git(workspace_root_path=ws_dir)
    assert info._private_path is not None
    for sub in ("clone", "fetch", "pull", "push", "remote", "rebase", "merge", "cherry-pick", "stash", "clean", "reset", "submodule", "worktree", "config", "lfs"):
        assert sub in BLOCKED_GIT_SUBCOMMANDS
        with pytest.raises(GitInvocationPolicyError):
            run_safe_git(
                git_executable=info._private_path,
                repo_path=ws_dir,
                subcommand=sub,
                args=[],
                sandbox_home=ws_dir.parent / "sbx_home",
                empty_hooks_dir=ws_dir.parent / "sbx_hooks",
            )


def test_branch_name_validation():
    assert validate_local_branch_name("feature/step-54") == "feature/step-54"
    for bad in ("-evil", "a..b", "foo@{bar}", "name.lock", "a//b", "has space", "HEAD"):
        with pytest.raises(BranchValidationError):
            validate_local_branch_name(bad)


def test_status_diff_protected_hiding_and_history_privacy(git_env):
    _, ws_dir, _, root, git_svc = git_env
    repos = git_svc.discover_repositories(root.workspace_root_id)
    assert len(repos) == 1
    repo = repos[0]
    assert repo.repository_state == "active"
    assert repo.current_branch == "main"

    # Create a normal modified file and a protected .env file
    (ws_dir / "README.md").write_text("# Modified\n", encoding="utf-8")
    (ws_dir / ".env").write_text("API_KEY=secret\n", encoding="utf-8")

    st = git_svc.get_status(repo.repository_id)
    entries = {e["relative_path"]: e for e in st["entries"]}
    assert "README.md" in entries
    assert entries["README.md"]["protected"] is False
    assert ".env" in entries
    assert entries[".env"]["protected"] is True

    diff_readme = git_svc.get_diff(repo.repository_id, relative_path="README.md", staged=False)
    assert "Modified" in diff_readme["diff_text"]

    diff_env = git_svc.get_diff(repo.repository_id, relative_path=".env", staged=False)
    assert diff_env["protected"] is True
    assert "API_KEY" not in diff_env["diff_text"]

    hist = git_svc.list_history(repo.repository_id, limit=10)
    assert len(hist) >= 1
    assert hist[0]["subject"] == "Initial commit"
    assert "tester@example.invalid" not in str(hist[0])


def test_two_phase_stage_commit_branch_and_revert_lifecycle(git_env):
    _, ws_dir, _, root, git_svc = git_env
    repo = git_svc.discover_repositories(root.workspace_root_id)[0]

    # 1. Create branch
    br_prop = git_svc.proposals.propose(
        repository_id=repo.repository_id,
        operation_kind="create-branch",
        payload={"branch_name": "feat/local-test", "switch": True},
    )
    assert br_prop.state == "awaiting-approval"
    br_prop = git_svc.proposals.approve_proposal(br_prop.proposal_id, expected_revision=br_prop.revision)
    res = git_svc.proposals.apply_proposal(
        proposal_id=br_prop.proposal_id,
        expected_revision=br_prop.revision,
        authorization_grant_id="grant_test_1",
    )
    assert res.state == "completed"

    sw_prop = git_svc.proposals.propose(
        repository_id=repo.repository_id,
        operation_kind="switch-branch",
        payload={"branch_name": "feat/local-test"},
    )
    sw_prop = git_svc.proposals.approve_proposal(sw_prop.proposal_id, expected_revision=sw_prop.revision)
    sw_res = git_svc.proposals.apply_proposal(
        proposal_id=sw_prop.proposal_id,
        expected_revision=sw_prop.revision,
        authorization_grant_id="grant_test_1b",
    )
    assert sw_res.state == "completed"
    repo_after_br = git_svc.validate_repository(repo.repository_id)
    assert repo_after_br.current_branch == "feat/local-test"

    # 2. Modify file, stage, commit
    (ws_dir / "notes.txt").write_text("hello local git\n", encoding="utf-8")
    st_prop = git_svc.proposals.propose(
        repository_id=repo.repository_id,
        operation_kind="stage",
        payload={"relative_paths": ["notes.txt"]},
    )
    st_prop = git_svc.proposals.approve_proposal(st_prop.proposal_id, expected_revision=st_prop.revision)
    git_svc.proposals.apply_proposal(
        proposal_id=st_prop.proposal_id,
        expected_revision=st_prop.revision,
        authorization_grant_id="grant_test_2",
    )

    # Commit
    cm_prop = git_svc.proposals.propose(
        repository_id=repo.repository_id,
        operation_kind="commit",
        payload={"commit_subject": "Add notes", "commit_body": "Created via Sovereign Git"},
    )
    cm_prop = git_svc.proposals.approve_proposal(cm_prop.proposal_id, expected_revision=cm_prop.revision)
    cm_res = git_svc.proposals.apply_proposal(
        proposal_id=cm_prop.proposal_id,
        expected_revision=cm_prop.revision,
        authorization_grant_id="grant_test_3",
    )
    new_head = cm_res.post_head
    assert new_head is not None
    assert git_svc.get_status(repo.repository_id)["entries"] == []

    # 3. Revert commit
    rv_prop = git_svc.proposals.propose(
        repository_id=repo.repository_id,
        operation_kind="revert-commit",
        payload={"commit_id": new_head},
    )
    rv_prop = git_svc.proposals.approve_proposal(rv_prop.proposal_id, expected_revision=rv_prop.revision)
    rv_res = git_svc.proposals.apply_proposal(
        proposal_id=rv_prop.proposal_id,
        expected_revision=rv_prop.revision,
        authorization_grant_id="grant_test_4",
    )
    assert rv_res.state == "completed"
    assert not (ws_dir / "notes.txt").exists()


def test_commit_fails_cleanly_without_git_identity(git_env):
    _, ws_dir, _, root, git_svc = git_env
    # Remove local user.name/user.email
    subprocess.run(["git", "config", "--unset", "user.name"], cwd=str(ws_dir), check=True, capture_output=True)
    subprocess.run(["git", "config", "--unset", "user.email"], cwd=str(ws_dir), check=True, capture_output=True)

    repo = git_svc.discover_repositories(root.workspace_root_id)[0]
    (ws_dir / "a.txt").write_text("data\n", encoding="utf-8")
    st_prop = git_svc.proposals.propose(
        repository_id=repo.repository_id,
        operation_kind="stage",
        payload={"relative_paths": ["a.txt"]},
    )
    st_prop = git_svc.proposals.approve_proposal(st_prop.proposal_id, expected_revision=st_prop.revision)
    git_svc.proposals.apply_proposal(
        proposal_id=st_prop.proposal_id,
        expected_revision=st_prop.revision,
        authorization_grant_id="grant_id_1",
    )

    with pytest.raises(ValueError, match="user.name"):
        git_svc.proposals.propose(
            repository_id=repo.repository_id,
            operation_kind="commit",
            payload={"commit_subject": "Should fail without identity"},
        )


def test_repository_locking_and_startup_recovery(git_env):
    _, _, _, root, git_svc = git_env
    repo = git_svc.discover_repositories(root.workspace_root_id)[0]

    git_svc.locks.acquire(repo.repository_id, "op_1")
    try:
        with pytest.raises(RepositoryLockError):
            git_svc.locks.acquire(repo.repository_id, "op_2")
    finally:
        git_svc.locks.release(repo.repository_id, "op_1")

    # Simulate crashed running operation + lock
    now = utc_now_iso()
    p = git_svc.proposals.propose(
        repository_id=repo.repository_id,
        operation_kind="stage",
        payload={"relative_paths": ["README.md"]},
    )
    git_svc.repo.create_operation(
        GitOperationRecord(
            operation_id="op_crashed",
            proposal_id=p.proposal_id,
            repository_id=repo.repository_id,
            operation_kind="stage",
            state="running",
            authorization_grant_id="grant_x",
            pre_head=repo.head_commit,
            post_head=None,
            failure_code=None,
            recovery_guidance=None,
            started_at=now,
            completed_at=None,
            created_at=now,
        )
    )
    git_svc.repo.acquire_lock(repo.repository_id, "op_crashed", now)
    recovered = git_svc.recover_on_startup()
    assert recovered >= 1
