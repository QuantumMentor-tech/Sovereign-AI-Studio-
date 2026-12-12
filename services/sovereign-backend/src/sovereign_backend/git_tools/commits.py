"""
Safe local commit creation (hooks disabled, GPG signing disabled, no amend, no push) for Step 54.
"""
from __future__ import annotations

from pathlib import Path

from sovereign_backend.git_tools.filter_policy import assert_no_custom_filters
from sovereign_backend.git_tools.git_invocation import run_safe_git
from sovereign_backend.git_tools.models import MAX_COMMIT_BODY_CHARS, MAX_COMMIT_SUBJECT_CHARS
from sovereign_backend.git_tools.status import get_git_status


def validate_commit_message(subject: str, body: str = "") -> tuple[str, str]:
    if not isinstance(subject, str) or not subject.strip() or len(subject.strip()) > MAX_COMMIT_SUBJECT_CHARS:
        raise ValueError(f"commit_subject must be 1 to {MAX_COMMIT_SUBJECT_CHARS} characters.")
    if "\x00" in subject or "\n" in subject or "\r" in subject:
        raise ValueError("commit_subject must be a single line without NUL.")
    if not isinstance(body, str) or len(body) > MAX_COMMIT_BODY_CHARS:
        raise ValueError(f"commit_body exceeds {MAX_COMMIT_BODY_CHARS} characters.")
    if "\x00" in body:
        raise ValueError("commit_body cannot contain NUL.")
    return subject.strip(), body


def check_local_author_identity(
    *,
    git_executable: Path,
    repo_path: Path,
    sandbox_home: Path,
    empty_hooks_dir: Path,
) -> tuple[str, str]:
    name_res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="config",
        args=["--local", "--get", "user.name"],
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    email_res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="config",
        args=["--local", "--get", "user.email"],
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    name = name_res.stdout.strip() if name_res.returncode == 0 else ""
    email = email_res.stdout.strip() if email_res.returncode == 0 else ""
    if not name or not email:
        raise ValueError(
            "Repository-local user.name and user.email must be configured before committing."
        )
    return name, email


def execute_commit(
    *,
    git_executable: Path,
    repo_path: Path,
    subject: str,
    body: str,
    sandbox_home: Path,
    empty_hooks_dir: Path,
) -> None:
    assert_no_custom_filters(repo_path)
    clean_subj, clean_body = validate_commit_message(subject, body)
    check_local_author_identity(
        git_executable=git_executable,
        repo_path=repo_path,
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    entries = get_git_status(
        git_executable=git_executable,
        repo_path=repo_path,
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    staged = [e for e in entries if e["index_state"] not in {" ", "?"}]
    if not staged:
        raise ValueError("At least one staged change is required to commit.")

    args = ["--no-verify", "-m", clean_subj]
    if clean_body.strip():
        args.extend(["-m", clean_body])
    res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="commit",
        args=args,
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git commit failed: {res.stderr.strip()}")
