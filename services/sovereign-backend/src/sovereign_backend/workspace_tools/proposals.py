"""
Two-phase change proposal and atomic application engine for Step 52.
Phase 1 (Propose) performs zero workspace mutations.
Phase 2 (Apply) requires approved, non-expired proposal + exact authorization grant.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.workspace_tools.atomic_writes import atomic_write_utf8
from sovereign_backend.workspace_tools.diffing import build_unified_diff
from sovereign_backend.workspace_tools.file_type_policy import assert_regular_file_or_dir
from sovereign_backend.workspace_tools.models import (
    MAX_TEXT_WRITE_BYTES,
    PROPOSAL_EXPIRATION_MINUTES,
    ChangeOperationRecord,
    ChangeProposalItemRecord,
    ChangeProposalRecord,
    utc_now_iso,
)
from sovereign_backend.workspace_tools.move_copy import copy_within_root, move_within_root
from sovereign_backend.workspace_tools.patch_parser import apply_parsed_hunks, parse_unified_patch
from sovereign_backend.workspace_tools.path_policy import resolve_confined_path
from sovereign_backend.workspace_tools.protected_files import (
    contains_secret_signature,
    is_protected_relative_path,
)
from sovereign_backend.workspace_tools.quarantine import move_to_quarantine
from sovereign_backend.workspace_tools.repository import WorkspaceToolsRepository
from sovereign_backend.workspace_tools.root_registry import WorkspaceRootRegistry
from sovereign_backend.workspace_tools.snapshots import create_bounded_snapshot
from sovereign_backend.workspace_tools.symlink_policy import assert_not_symlink_or_reparse
from sovereign_backend.workspace_tools.text_detection import (
    compute_bytes_digest,
    decode_utf8_text,
)


def _expires_iso() -> str:
    return (datetime.now(timezone.utc) + timedelta(minutes=PROPOSAL_EXPIRATION_MINUTES)).isoformat()


class ProposalEngine:
    def __init__(
        self,
        *,
        repo: WorkspaceToolsRepository,
        roots: WorkspaceRootRegistry,
        quarantine_dir: Path,
    ) -> None:
        self.repo = repo
        self.roots = roots
        self.quarantine_dir = quarantine_dir

    def propose_create_text(
        self,
        *,
        workspace_root_id: str,
        relative_path: str,
        content: str,
    ) -> ChangeProposalRecord:
        root = self.roots.require_active_root(workspace_root_id)
        norm_rel, target = resolve_confined_path(root.private_canonical_path, relative_path)
        if is_protected_relative_path(norm_rel):
            raise PermissionError("Protected filenames cannot be created.")
        if contains_secret_signature(content):
            raise PermissionError("Secret signatures cannot be written by tools.")
        if target.exists():
            raise FileExistsError(f"Target '{norm_rel}' already exists.")
        if not target.parent.exists() or not target.parent.is_dir():
            raise FileNotFoundError("Parent directory does not exist.")
        assert_not_symlink_or_reparse(target.parent)
        encoded = content.encode("utf-8")
        if len(encoded) > MAX_TEXT_WRITE_BYTES:
            raise ValueError("Content exceeds 2 MiB text write limit.")

        new_digest = compute_bytes_digest(encoded)
        diff_text, changed = build_unified_diff(relative_path=norm_rel, old_text="", new_text=content)
        pid = f"wsprop_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()
        prop = ChangeProposalRecord(
            change_proposal_id=pid,
            workspace_root_id=workspace_root_id,
            operation_kind="create-text",
            state="awaiting-approval",
            safe_summary=f"Create text file {norm_rel}",
            risk_level="high",
            required_permissions_json=json.dumps(["workspace.file.write", "tool.invoke"]),
            expected_revisions_json=json.dumps({norm_rel: None}),
            preview_json=json.dumps({"changed_line_count": changed}),
            expires_at=_expires_iso(),
            revision=1,
            created_at=now,
            updated_at=now,
            items=[
                ChangeProposalItemRecord(
                    item_id=f"wsitem_{uuid.uuid4().hex[:12]}",
                    change_proposal_id=pid,
                    relative_path=norm_rel,
                    destination_relative_path=None,
                    item_action="create-text",
                    old_digest=None,
                    new_digest=new_digest,
                    unified_diff=diff_text,
                    new_content_text=content,
                    changed_line_count=changed,
                )
            ],
        )
        self.repo.create_proposal(prop)
        return prop

    def propose_replace_text(
        self,
        *,
        workspace_root_id: str,
        relative_path: str,
        new_content: str,
        expected_revision_digest: str,
    ) -> ChangeProposalRecord:
        root = self.roots.require_active_root(workspace_root_id)
        norm_rel, target = resolve_confined_path(root.private_canonical_path, relative_path)
        if is_protected_relative_path(norm_rel):
            raise PermissionError("Protected files cannot be modified.")
        if contains_secret_signature(new_content):
            raise PermissionError("Secret signatures cannot be written by tools.")
        if not target.exists():
            raise FileNotFoundError(f"Target '{norm_rel}' does not exist.")
        if assert_regular_file_or_dir(target) != "file":
            raise IsADirectoryError("Target is a directory.")

        old_bytes = target.read_bytes()
        old_digest = compute_bytes_digest(old_bytes)
        if old_digest != expected_revision_digest:
            raise ValueError("workspace-change-conflict: expected_revision_digest mismatch.")
        old_text = decode_utf8_text(old_bytes)

        encoded_new = new_content.encode("utf-8")
        if len(encoded_new) > MAX_TEXT_WRITE_BYTES:
            raise ValueError("New content exceeds 2 MiB text write limit.")
        new_digest = compute_bytes_digest(encoded_new)
        diff_text, changed = build_unified_diff(relative_path=norm_rel, old_text=old_text, new_text=new_content)
        pid = f"wsprop_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()
        prop = ChangeProposalRecord(
            change_proposal_id=pid,
            workspace_root_id=workspace_root_id,
            operation_kind="replace-text",
            state="awaiting-approval",
            safe_summary=f"Replace text in {norm_rel} ({changed} changed lines)",
            risk_level="high",
            required_permissions_json=json.dumps(["workspace.file.write", "tool.invoke"]),
            expected_revisions_json=json.dumps({norm_rel: old_digest}),
            preview_json=json.dumps({"changed_line_count": changed, "old_digest": old_digest[:12], "new_digest": new_digest[:12]}),
            expires_at=_expires_iso(),
            revision=1,
            created_at=now,
            updated_at=now,
            items=[
                ChangeProposalItemRecord(
                    item_id=f"wsitem_{uuid.uuid4().hex[:12]}",
                    change_proposal_id=pid,
                    relative_path=norm_rel,
                    destination_relative_path=None,
                    item_action="replace-text",
                    old_digest=old_digest,
                    new_digest=new_digest,
                    unified_diff=diff_text,
                    new_content_text=new_content,
                    changed_line_count=changed,
                )
            ],
        )
        self.repo.create_proposal(prop)
        return prop

    def propose_apply_patch(
        self,
        *,
        workspace_root_id: str,
        patch_text: str,
    ) -> ChangeProposalRecord:
        root = self.roots.require_active_root(workspace_root_id)
        parsed_files = parse_unified_patch(patch_text)
        pid = f"wsprop_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()
        items: list[ChangeProposalItemRecord] = []
        expected_revs: dict[str, str] = {}

        for pf in parsed_files:
            norm_rel, target = resolve_confined_path(root.private_canonical_path, pf.relative_path)
            if is_protected_relative_path(norm_rel):
                raise PermissionError(f"Protected file '{norm_rel}' cannot be patched.")
            if not target.exists():
                raise FileNotFoundError(f"Patch target '{norm_rel}' does not exist.")
            if assert_regular_file_or_dir(target) != "file":
                raise IsADirectoryError(f"Patch target '{norm_rel}' is not a regular file.")
            old_bytes = target.read_bytes()
            old_digest = compute_bytes_digest(old_bytes)
            old_text = decode_utf8_text(old_bytes)
            new_text = apply_parsed_hunks(old_text, pf.hunks)
            if contains_secret_signature(new_text):
                raise PermissionError("Patched content contains secret signature.")
            new_bytes = new_text.encode("utf-8")
            if len(new_bytes) > MAX_TEXT_WRITE_BYTES:
                raise ValueError(f"Patched file '{norm_rel}' exceeds 2 MiB limit.")
            new_digest = compute_bytes_digest(new_bytes)
            diff_text, changed = build_unified_diff(relative_path=norm_rel, old_text=old_text, new_text=new_text)
            expected_revs[norm_rel] = old_digest
            items.append(
                ChangeProposalItemRecord(
                    item_id=f"wsitem_{uuid.uuid4().hex[:12]}",
                    change_proposal_id=pid,
                    relative_path=norm_rel,
                    destination_relative_path=None,
                    item_action="replace-text",
                    old_digest=old_digest,
                    new_digest=new_digest,
                    unified_diff=diff_text,
                    new_content_text=new_text,
                    changed_line_count=changed,
                )
            )

        prop = ChangeProposalRecord(
            change_proposal_id=pid,
            workspace_root_id=workspace_root_id,
            operation_kind="apply-patch",
            state="awaiting-approval",
            safe_summary=f"Apply unified patch across {len(items)} file(s)",
            risk_level="high",
            required_permissions_json=json.dumps(["workspace.file.write", "tool.invoke"]),
            expected_revisions_json=json.dumps(expected_revs),
            preview_json=json.dumps({"file_count": len(items)}),
            expires_at=_expires_iso(),
            revision=1,
            created_at=now,
            updated_at=now,
            items=items,
        )
        self.repo.create_proposal(prop)
        return prop

    def propose_simple_fs_op(
        self,
        *,
        workspace_root_id: str,
        operation_kind: str,  # create-directory | move | copy | quarantine
        relative_path: str,
        destination_relative_path: str | None = None,
    ) -> ChangeProposalRecord:
        root = self.roots.require_active_root(workspace_root_id)
        norm_rel, src_path = resolve_confined_path(root.private_canonical_path, relative_path)
        if is_protected_relative_path(norm_rel):
            raise PermissionError("Protected paths are blocked.")
        norm_dst: str | None = None
        if destination_relative_path is not None:
            norm_dst, dst_path = resolve_confined_path(root.private_canonical_path, destination_relative_path)
            if is_protected_relative_path(norm_dst):
                raise PermissionError("Protected destination path is blocked.")
        if operation_kind == "create-directory":
            if src_path.exists():
                raise FileExistsError(f"Directory '{norm_rel}' already exists.")
            if not src_path.parent.exists():
                raise FileNotFoundError("Parent directory does not exist.")
            perm = ["workspace.file.write", "tool.invoke"]
        elif operation_kind in {"move", "copy"}:
            if not src_path.exists():
                raise FileNotFoundError(f"Source '{norm_rel}' does not exist.")
            assert_regular_file_or_dir(src_path)
            if norm_dst is None:
                raise ValueError("destination_relative_path is required.")
            perm = [f"workspace.file.{operation_kind}", "tool.invoke"]
        elif operation_kind == "quarantine":
            if not src_path.exists():
                raise FileNotFoundError(f"Target '{norm_rel}' does not exist.")
            assert_regular_file_or_dir(src_path)
            perm = ["workspace.file.trash", "tool.invoke"]
        else:
            raise ValueError(f"Unsupported operation_kind '{operation_kind}'.")

        pid = f"wsprop_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()
        prop = ChangeProposalRecord(
            change_proposal_id=pid,
            workspace_root_id=workspace_root_id,
            operation_kind=operation_kind,
            state="awaiting-approval",
            safe_summary=f"{operation_kind}: {norm_rel}" + (f" -> {norm_dst}" if norm_dst else ""),
            risk_level="high",
            required_permissions_json=json.dumps(perm),
            expected_revisions_json=json.dumps({}),
            preview_json=json.dumps({"operation_kind": operation_kind}),
            expires_at=_expires_iso(),
            revision=1,
            created_at=now,
            updated_at=now,
            items=[
                ChangeProposalItemRecord(
                    item_id=f"wsitem_{uuid.uuid4().hex[:12]}",
                    change_proposal_id=pid,
                    relative_path=norm_rel,
                    destination_relative_path=norm_dst,
                    item_action=operation_kind,
                    old_digest=None,
                    new_digest=None,
                    unified_diff=None,
                    new_content_text=None,
                    changed_line_count=0,
                )
            ],
        )
        self.repo.create_proposal(prop)
        return prop

    def approve_proposal(self, proposal_id: str, *, expected_revision: int) -> ChangeProposalRecord:
        prop = self.repo.get_proposal(proposal_id)
        if prop is None:
            raise LookupError(f"Proposal '{proposal_id}' not found.")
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

    def reject_proposal(self, proposal_id: str, *, expected_revision: int) -> ChangeProposalRecord:
        prop = self.repo.get_proposal(proposal_id)
        if prop is None:
            raise LookupError(f"Proposal '{proposal_id}' not found.")
        if prop.state != "awaiting-approval":
            raise ValueError(f"Proposal '{proposal_id}' cannot be rejected from state '{prop.state}'.")
        return self.repo.update_proposal_state(
            proposal_id,
            state="rejected",
            expected_revision=expected_revision,
            updated_at=utc_now_iso(),
        )

    def apply_proposal(
        self,
        *,
        proposal_id: str,
        expected_revision: int,
        authorization_grant_id: str,
    ) -> list[ChangeOperationRecord]:
        prop = self.repo.get_proposal(proposal_id)
        if prop is None:
            raise LookupError(f"Proposal '{proposal_id}' not found.")
        if prop.state != "approved":
            raise ValueError(f"Proposal '{proposal_id}' must be approved before apply (state={prop.state}).")
        if prop.revision != expected_revision:
            raise ValueError("Change proposal revision mismatch.")
        if datetime.fromisoformat(prop.expires_at) < datetime.now(timezone.utc):
            self.repo.update_proposal_state(proposal_id, state="expired", expected_revision=prop.revision, updated_at=utc_now_iso())
            raise ValueError(f"Proposal '{proposal_id}' has expired.")

        root = self.roots.require_active_root(prop.workspace_root_id)
        ops: list[ChangeOperationRecord] = []

        for item in prop.items:
            started = utc_now_iso()
            op_id = f"wsop_{uuid.uuid4().hex[:12]}"
            snap_id: str | None = None
            pre_digest = item.old_digest
            post_digest = item.new_digest

            if item.item_action in {"create-text", "replace-text"}:
                _, target = resolve_confined_path(root.private_canonical_path, item.relative_path)
                prior_bytes = target.read_bytes() if target.exists() else None
                if item.item_action == "create-text" and target.exists():
                    raise ValueError("workspace-change-conflict: file already exists.")
                post_digest = atomic_write_utf8(
                    target,
                    item.new_content_text or "",
                    expected_pre_digest=item.old_digest,
                )
                snap = create_bounded_snapshot(
                    self.repo,
                    workspace_root_id=root.workspace_root_id,
                    operation_kind=item.item_action,
                    original_relative_path=item.relative_path,
                    prior_bytes=prior_bytes,
                    post_digest=post_digest,
                )
                snap_id = snap.snapshot_id
            elif item.item_action == "create-directory":
                _, target = resolve_confined_path(root.private_canonical_path, item.relative_path)
                target.mkdir(parents=False, exist_ok=False)
                snap = create_bounded_snapshot(
                    self.repo,
                    workspace_root_id=root.workspace_root_id,
                    operation_kind="create-directory",
                    original_relative_path=item.relative_path,
                    prior_bytes=None,
                )
                snap_id = snap.snapshot_id
            elif item.item_action == "move":
                move_within_root(
                    root.private_canonical_path,
                    source_rel=item.relative_path,
                    dest_rel=item.destination_relative_path or "",
                )
                snap = create_bounded_snapshot(
                    self.repo,
                    workspace_root_id=root.workspace_root_id,
                    operation_kind="move",
                    original_relative_path=item.relative_path,
                    destination_relative_path=item.destination_relative_path,
                    prior_bytes=None,
                )
                snap_id = snap.snapshot_id
            elif item.item_action == "copy":
                copy_within_root(
                    root.private_canonical_path,
                    source_rel=item.relative_path,
                    dest_rel=item.destination_relative_path or "",
                )
            elif item.item_action == "quarantine":
                move_to_quarantine(
                    self.repo,
                    quarantine_dir=self.quarantine_dir,
                    workspace_root_id=root.workspace_root_id,
                    root_canonical_path=root.private_canonical_path,
                    relative_path=item.relative_path,
                )

            done = utc_now_iso()
            op = ChangeOperationRecord(
                change_operation_id=op_id,
                change_proposal_id=prop.change_proposal_id,
                workspace_root_id=root.workspace_root_id,
                operation_kind=item.item_action,
                relative_path=item.relative_path,
                state="applied",
                authorization_grant_id=authorization_grant_id,
                snapshot_id=snap_id,
                pre_digest=pre_digest,
                post_digest=post_digest,
                started_at=started,
                completed_at=done,
                failure_code=None,
                trace_id=None,
                span_id=None,
                created_at=done,
            )
            self.repo.record_operation(op)
            ops.append(op)

        self.repo.update_proposal_state(
            prop.change_proposal_id,
            state="applied",
            expected_revision=prop.revision,
            updated_at=utc_now_iso(),
        )
        return ops
