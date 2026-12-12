"""
Terminal process supervisor for Step 53.
Coordinates proposal validation, ephemeral snapshot creation, sanitized env,
shell=False execution, bounded output normalization, change detection, and cleanup.
"""
from __future__ import annotations

import json
import uuid
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.terminal_tools.argument_validation import validate_and_build_argv
from sovereign_backend.terminal_tools.change_detection import detect_sandbox_changes
from sovereign_backend.terminal_tools.cleanup import cleanup_sandbox_directory
from sovereign_backend.terminal_tools.command_profiles import BUILTIN_COMMAND_PROFILES
from sovereign_backend.terminal_tools.environment_policy import build_sanitized_environment
from sovereign_backend.terminal_tools.executable_discovery import resolve_approved_executable
from sovereign_backend.terminal_tools.models import (
    PROPOSAL_EXPIRATION_MINUTES,
    CommandProposalRecord,
    SandboxChangeSetRecord,
    TerminalExecutionRecord,
    utc_now_iso,
)
from sovereign_backend.terminal_tools.output_streaming import normalize_and_bound_output
from sovereign_backend.terminal_tools.repository import TerminalToolsRepository
from sovereign_backend.terminal_tools.resource_limits import ResourceLimits
from sovereign_backend.terminal_tools.sandbox_registry import SandboxBackendRegistry
from sovereign_backend.terminal_tools.workspace_snapshot import create_ephemeral_workspace_snapshot


class TerminalProcessSupervisor:
    def __init__(
        self,
        *,
        repo: TerminalToolsRepository,
        sandbox_registry: SandboxBackendRegistry,
        workspace_tools_service: Any,
        sandbox_work_dir: Path,
    ) -> None:
        self.repo = repo
        self.sandbox_registry = sandbox_registry
        self.workspace_tools = workspace_tools_service
        self.sandbox_work_dir = sandbox_work_dir
        self._cancelled_executions: set[str] = set()

    def create_proposal(
        self,
        *,
        workspace_root_id: str,
        command_profile_id: str,
        logical_arguments: dict[str, Any] | None = None,
        working_directory_relative: str = "",
        sandbox_mode: str | None = None,
    ) -> CommandProposalRecord:
        profile = BUILTIN_COMMAND_PROFILES.get(command_profile_id)
        if profile is None:
            raise ValueError(f"Unknown command_profile_id '{command_profile_id}'.")

        root = self.workspace_tools.roots.require_active_root(workspace_root_id)
        root_path = Path(root.private_canonical_path)

        approved_scripts: set[str] | None = None
        if command_profile_id == "terminal.package-script":
            pkg_json = root_path / "package.json"
            if pkg_json.exists():
                pkg_data = json.loads(pkg_json.read_text(encoding="utf-8"))
                approved_scripts = set((pkg_data.get("scripts") or {}).keys())
            else:
                approved_scripts = set()

        argv, display_cmd = validate_and_build_argv(
            command_profile_id,
            logical_arguments or {},
            approved_scripts=approved_scripts,
        )
        exe_path = resolve_approved_executable(
            profile.safe_executable_name,
            workspace_root_path=root_path,
        )
        if exe_path is None:
            raise FileNotFoundError(
                f"Approved executable '{profile.safe_executable_name}' is not installed."
            )

        backend_rec, _ = self.sandbox_registry.select_for_profile(profile.required_security_level)
        chosen_mode = sandbox_mode or profile.default_sandbox_mode
        if chosen_mode not in {"read-only", "ephemeral-write"}:
            raise ValueError(f"Unsupported sandbox_mode '{chosen_mode}'.")

        limits = ResourceLimits().clamp()
        now = utc_now_iso()
        expires = (datetime.now(timezone.utc) + timedelta(minutes=PROPOSAL_EXPIRATION_MINUTES)).isoformat()

        prop = CommandProposalRecord(
            command_proposal_id=f"cmdprop_{uuid.uuid4().hex[:12]}",
            workspace_root_id=workspace_root_id,
            command_profile_id=profile.command_profile_id,
            command_profile_version=profile.version,
            safe_executable_name=profile.safe_executable_name,
            logical_arguments_json=json.dumps(logical_arguments or {}),
            display_command=display_cmd,
            sandbox_backend_id=backend_rec.backend_id,
            sandbox_security_level=backend_rec.security_level,
            sandbox_mode=chosen_mode,
            network_policy="disabled",
            resource_limits_json=json.dumps(asdict(limits)),
            working_directory_relative=working_directory_relative,
            risk_level=profile.risk_level,
            state="awaiting-approval",
            expires_at=expires,
            revision=1,
            created_at=now,
            updated_at=now,
        )
        self.repo.create_proposal(prop)
        return prop

    def approve_proposal(self, proposal_id: str, *, expected_revision: int) -> CommandProposalRecord:
        prop = self.repo.get_proposal(proposal_id)
        if prop is None:
            raise LookupError(f"Command proposal '{proposal_id}' not found.")
        if prop.state != "awaiting-approval":
            raise ValueError(f"Proposal '{proposal_id}' cannot be approved from state '{prop.state}'.")
        if datetime.fromisoformat(prop.expires_at) < datetime.now(timezone.utc):
            self.repo.update_proposal_state(proposal_id, state="expired", expected_revision=prop.revision, updated_at=utc_now_iso())
            raise ValueError(f"Proposal '{proposal_id}' has expired.")
        return self.repo.update_proposal_state(
            proposal_id,
            state="approved",
            expected_revision=expected_revision,
            updated_at=utc_now_iso(),
        )

    def reject_proposal(self, proposal_id: str, *, expected_revision: int) -> CommandProposalRecord:
        prop = self.repo.get_proposal(proposal_id)
        if prop is None:
            raise LookupError(f"Command proposal '{proposal_id}' not found.")
        if prop.state != "awaiting-approval":
            raise ValueError(f"Proposal '{proposal_id}' cannot be rejected from state '{prop.state}'.")
        return self.repo.update_proposal_state(
            proposal_id,
            state="rejected",
            expected_revision=expected_revision,
            updated_at=utc_now_iso(),
        )

    async def execute_approved_proposal(
        self,
        *,
        proposal_id: str,
        authorization_grant_id: str,
    ) -> TerminalExecutionRecord:
        prop = self.repo.get_proposal(proposal_id)
        if prop is None:
            raise LookupError(f"Command proposal '{proposal_id}' not found.")
        if prop.state != "approved":
            raise ValueError(f"Command proposal '{proposal_id}' must be approved before execution (state={prop.state}).")
        if datetime.fromisoformat(prop.expires_at) < datetime.now(timezone.utc):
            raise ValueError(f"Command proposal '{proposal_id}' has expired.")

        root = self.workspace_tools.roots.require_active_root(prop.workspace_root_id)
        root_path = Path(root.private_canonical_path)
        profile = BUILTIN_COMMAND_PROFILES[prop.command_profile_id]

        backend_rec, backend = self.sandbox_registry.select_for_profile(profile.required_security_level)
        if backend_rec.backend_id != prop.sandbox_backend_id:
            raise PermissionError("Approved sandbox backend changed since proposal approval.")

        logical_args = json.loads(prop.logical_arguments_json)
        argv, _ = validate_and_build_argv(prop.command_profile_id, logical_args)
        exe_path = resolve_approved_executable(prop.safe_executable_name, workspace_root_path=root_path)
        if exe_path is None:
            raise FileNotFoundError(f"Executable '{prop.safe_executable_name}' is missing.")

        exec_id = f"termexec_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()
        ex = TerminalExecutionRecord(
            execution_id=exec_id,
            command_proposal_id=prop.command_proposal_id,
            workspace_root_id=prop.workspace_root_id,
            command_profile_id=prop.command_profile_id,
            sandbox_backend_id=backend_rec.backend_id,
            sandbox_security_level=backend_rec.security_level,
            sandbox_mode=prop.sandbox_mode,
            authorization_grant_id=authorization_grant_id,
            state="running",
            exit_code=None,
            failure_code=None,
            stdout_text="",
            stderr_text="",
            stdout_bytes=0,
            stderr_bytes=0,
            truncated=False,
            cleanup_status="pending",
            duration_ms=0,
            started_at=now,
            completed_at=None,
            created_at=now,
        )
        self.repo.create_execution(ex)

        sandbox_base = self.sandbox_work_dir / exec_id
        snapshot_dir = sandbox_base / "workspace"
        sandbox_home = sandbox_base / "home"
        limits_dict = json.loads(prop.resource_limits_json)
        limits = ResourceLimits(**limits_dict).clamp()

        try:
            snap = create_ephemeral_workspace_snapshot(
                workspace_root=root_path,
                snapshot_dir=snapshot_dir,
            )
            env = build_sanitized_environment(sandbox_home=sandbox_home)
            work_dir = snapshot_dir / prop.working_directory_relative if prop.working_directory_relative else snapshot_dir

            if exec_id in self._cancelled_executions:
                ex.state = "cancelled"
                ex.failure_code = "cancelled_by_user"
            else:
                res = await backend.execute(
                    executable_path=exe_path,
                    argv=argv,
                    working_dir=work_dir,
                    env=env,
                    limits=limits,
                    sandbox_mode=prop.sandbox_mode,
                )
                stdout_txt, stdout_b, out_trunc = normalize_and_bound_output(res.stdout_bytes, stream="stdout")
                stderr_txt, stderr_b, err_trunc = normalize_and_bound_output(res.stderr_bytes, stream="stderr")
                ex.stdout_text = stdout_txt
                ex.stderr_text = stderr_txt
                ex.stdout_bytes = stdout_b
                ex.stderr_bytes = stderr_b
                ex.truncated = out_trunc or err_trunc
                ex.exit_code = res.exit_code
                ex.duration_ms = res.duration_ms
                ex.failure_code = res.failure_code
                if res.timed_out:
                    ex.state = "timed-out"
                elif res.cancelled or exec_id in self._cancelled_executions:
                    ex.state = "cancelled"
                elif res.exit_code == 0 and not res.failure_code:
                    ex.state = "completed"
                else:
                    ex.state = "failed"

                if prop.sandbox_mode == "ephemeral-write":
                    changes = detect_sandbox_changes(
                        snapshot_dir=snapshot_dir,
                        pre_manifest=snap.manifest,
                    )
                    self.repo.save_change_set(
                        SandboxChangeSetRecord(
                            change_set_id=f"sbcs_{uuid.uuid4().hex[:12]}",
                            execution_id=exec_id,
                            workspace_root_id=prop.workspace_root_id,
                            changes_json=json.dumps(changes),
                            imported_proposal_id=None,
                            created_at=utc_now_iso(),
                        )
                    )
        finally:
            clean_rec = cleanup_sandbox_directory(
                self.repo,
                execution_id=exec_id,
                sandbox_base_dir=sandbox_base,
            )
            ex.cleanup_status = clean_rec.status
            ex.completed_at = utc_now_iso()
            self.repo.update_execution(ex)

        return ex

    def cancel_execution(self, execution_id: str) -> TerminalExecutionRecord:
        ex = self.repo.get_execution(execution_id)
        if ex is None:
            raise LookupError(f"Terminal execution '{execution_id}' not found.")
        self._cancelled_executions.add(execution_id)
        if ex.state in {"queued", "running"}:
            ex.state = "cancelled"
            ex.failure_code = "cancelled_by_user"
            ex.completed_at = utc_now_iso()
            self.repo.update_execution(ex)
        return ex
