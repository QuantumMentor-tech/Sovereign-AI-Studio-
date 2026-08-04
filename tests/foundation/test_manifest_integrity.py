"""
Foundation Test: Manifest Integrity
Verifies all project JSON manifests are consistent and
do not claim implementation beyond what Step 12 delivers.
"""
import json
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent

MANIFEST_FILES = {
    "vision": "docs/sovereign/VISION_MANIFEST.json",
    "product_scope": "docs/sovereign/PRODUCT_SCOPE_MANIFEST.json",
    "architecture": "docs/sovereign/architecture/ARCHITECTURE_MANIFEST.json",
    "migration": "docs/sovereign/migration/MIGRATION_MANIFEST.json",
    "engineering_standards": "docs/sovereign/engineering/ENGINEERING_STANDARDS_MANIFEST.json",
    "monorepo": "docs/sovereign/engineering/MONOREPO_MANIFEST.json",
    "configuration": "docs/sovereign/engineering/CONFIGURATION_MANIFEST.json",
    "dependency_management": "docs/sovereign/engineering/dependencies/DEPENDENCY_MANAGEMENT_MANIFEST.json",
    "ai_agents": "docs/sovereign/engineering/ai-agents/AI_AGENT_INSTRUCTIONS_MANIFEST.json",
}


def load_manifest(key):
    path = REPO_ROOT / MANIFEST_FILES[key]
    return json.loads(path.read_text(encoding="utf-8"))


def test_all_manifests_parse():
    for key, rel_path in MANIFEST_FILES.items():
        p = REPO_ROOT / rel_path
        assert p.exists(), f"Manifest missing: {rel_path}"
        data = json.loads(p.read_text(encoding="utf-8"))
        assert isinstance(data, dict), f"Manifest not a JSON object: {rel_path}"


def test_all_manifests_have_schema_version():
    for key, rel_path in MANIFEST_FILES.items():
        data = json.loads((REPO_ROOT / rel_path).read_text(encoding="utf-8"))
        assert "schema_version" in data, (
            f"Manifest missing schema_version: {rel_path}"
        )
        assert data["schema_version"] == "1.0", (
            f"Manifest schema_version must be '1.0': {rel_path}"
        )


def test_vision_manifest_current_phase():
    data = load_manifest("vision")
    phase = data["roadmap"]["current_phase"]
    assert phase >= 2, f"Vision manifest current_phase must be >=2, got {phase}"


def test_vision_manifest_current_step():
    data = load_manifest("vision")
    step = data["roadmap"]["current_step"]
    assert step >= 12, (
        f"Vision manifest current_step must be >=12, got {step}"
    )


def test_no_manifest_claims_desktop_implemented():
    arch = load_manifest("architecture")
    arch_status = arch.get("architecture_status", {})
    assert arch_status.get("desktop_created", False) is False, (
        "architecture_manifest must not claim desktop is created"
    )


def test_no_manifest_claims_backend_implemented():
    arch = load_manifest("architecture")
    arch_status = arch.get("architecture_status", {})
    assert arch_status.get("backend_created", False) is False, (
        "architecture_manifest must not claim backend is created"
    )


def test_no_manifest_claims_database_exists():
    arch = load_manifest("architecture")
    arch_status = arch.get("architecture_status", {})
    assert arch_status.get("database_created", False) is False


def test_no_manifest_claims_agents_exist():
    arch = load_manifest("architecture")
    arch_status = arch.get("architecture_status", {})
    assert arch_status.get("agents_created", False) is False


def test_no_manifest_claims_forgemind_moved():
    migration = load_manifest("migration")
    migration_status = migration.get("migration_status", {})
    assert migration_status.get("legacy_source_moved", False) is False, (
        "migration manifest must not claim ForgeMind source was moved"
    )


def test_monorepo_manifest_workspace_bootstrapped():
    monorepo = load_manifest("monorepo")
    repo_state = monorepo.get("repository_state", {})
    # workspace should be marked as bootstrapped after Step 12
    assert repo_state.get("structure_created", False) is True, (
        "monorepo manifest must confirm structure was created"
    )
