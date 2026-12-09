"""Prompt template validation, revisions, archive/restore, and ownership tests — Step 35."""
import asyncio
import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.models import ProjectCreateRequest
from sovereign_backend.projects.service import ProjectService
from sovereign_backend.prompts.models import PromptTemplateCreate, PromptTemplateUpdate
from sovereign_backend.prompts.service import PromptTemplateService


@pytest.fixture
def env_db(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    proj_svc = ProjectService(cfg.db_path, cfg.busy_timeout_ms)
    proj, _ = asyncio.run(proj_svc.create_project(ProjectCreateRequest(name="Prompt Project")))
    tpl_svc = PromptTemplateService(cfg.db_path, cfg.busy_timeout_ms)
    return tpl_svc, proj.project_id


def test_create_update_revision_archive_restore(env_db):
    svc, project_id = env_db
    created = svc.create_template(PromptTemplateCreate(
        project_id=project_id,
        name="Code Reviewer",
        template_kind="system",
        content="Review code carefully and concisely.",
    ))
    assert created.revision == 1
    assert created.status == "active"

    updated = svc.update_template(
        created.template_id,
        PromptTemplateUpdate(expected_revision=1, name="Strict Reviewer"),
    )
    assert updated is not None
    assert updated.revision == 2
    assert updated.name == "Strict Reviewer"

    with pytest.raises(ValueError, match="Revision conflict"):
        svc.update_template(
            created.template_id,
            PromptTemplateUpdate(expected_revision=1, name="Stale"),
        )

    archived = svc.archive_template(created.template_id, expected_revision=2)
    assert archived is not None and archived.status == "archived" and archived.revision == 3

    restored = svc.restore_template(created.template_id, expected_revision=3)
    assert restored is not None and restored.status == "active" and restored.revision == 4


def test_rejects_control_chars_and_executable_expressions():
    with pytest.raises(ValueError):
        PromptTemplateCreate(
            project_id="p1",
            name="Bad NUL",
            template_kind="user",
            content="hello\x00world",
        )
    with pytest.raises(ValueError):
        PromptTemplateCreate(
            project_id="p1",
            name="Bad Expr",
            template_kind="instruction",
            content="Run {{ os.system('id') }}",
        )
    with pytest.raises(ValueError):
        PromptTemplateCreate(
            project_id="p1",
            name="Bad Kind",
            template_kind="tool",  # type: ignore[arg-type]
            content="hello",
        )
