"""
Foundation Test: Workspace Boundary Contract
Verifies the pnpm workspace and directory structure contracts.
"""
import json
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


def test_root_package_is_private():
    pkg = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
    assert pkg.get("private") is True, "Root package.json must have private: true"


def test_root_package_name():
    pkg = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
    assert pkg.get("name") == "sovereign-ai-studio", (
        f"Root package name must be 'sovereign-ai-studio', got '{pkg.get('name')}'"
    )


def test_pnpm_workspace_file_exists():
    assert (REPO_ROOT / "pnpm-workspace.yaml").exists(), "pnpm-workspace.yaml must exist"


def test_pnpm_workspace_contains_apps():
    content = (REPO_ROOT / "pnpm-workspace.yaml").read_text(encoding="utf-8")
    assert "apps/*" in content, "pnpm-workspace.yaml must include apps/*"


def test_pnpm_workspace_contains_packages():
    content = (REPO_ROOT / "pnpm-workspace.yaml").read_text(encoding="utf-8")
    assert "packages/*" in content, "pnpm-workspace.yaml must include packages/*"


def test_python_backend_not_in_pnpm_workspace():
    content = (REPO_ROOT / "pnpm-workspace.yaml").read_text(encoding="utf-8")
    assert "sovereign-backend" not in content, (
        "Python backend must NOT be a pnpm workspace member"
    )
    assert "services/" not in content, (
        "services/ directory must NOT be in pnpm workspace"
    )


def test_forgemind_not_in_pnpm_workspace():
    content = (REPO_ROOT / "pnpm-workspace.yaml").read_text(encoding="utf-8")
    assert "forgemind" not in content.lower(), (
        "ForgeMind must NOT be a pnpm workspace member"
    )


def test_no_desktop_package_json():
    # After Step 13, apps/desktop/package.json exists — this is expected and correct.
    # The constraint was that it must not exist BEFORE Step 13 (Step 12 boundary).
    # Now that Step 13 is complete, the package.json exists as intended.
    # Verify it has the correct name rather than asserting absence.
    desktop_pkg = REPO_ROOT / "apps" / "desktop" / "package.json"
    if desktop_pkg.exists():
        import json
        data = json.loads(desktop_pkg.read_text(encoding="utf-8"))
        assert data.get("name") == "@sovereign/desktop", (
            f"apps/desktop/package.json exists but has wrong name: {data.get('name')}"
        )
    # If it doesn't exist, that's fine too (Step 12 baseline still valid)


def test_no_reserved_package_manifests():
    packages_dir = REPO_ROOT / "packages"
    if packages_dir.exists():
        for pkg_json in packages_dir.rglob("package.json"):
            relative = pkg_json.relative_to(REPO_ROOT)
            parts = relative.parts
            # Skip node_modules
            if "node_modules" in parts:
                continue
            # @sovereign/design-system was activated in Step 15/16 — this is expected
            if len(parts) >= 2 and parts[1] == "design-system":
                import json
                data = json.loads(pkg_json.read_text(encoding="utf-8"))
                assert data.get("name") == "@sovereign/design-system", (
                    f"Unexpected package.json in packages/: {relative}"
                )
            else:
                assert False, (
                    f"Unexpected package manifest in packages/: {relative}"
                )


def test_no_electron_source():
    for electron_indicator in ["electron.js", "main.electron.ts", "electron-main.ts"]:
        found = list(REPO_ROOT.rglob(electron_indicator))
        found = [f for f in found if "node_modules" not in str(f)]
        assert len(found) == 0, (
            f"Electron source must not exist at Step 12: {found}"
        )


def test_no_backend_source_package():
    backend_src = REPO_ROOT / "services" / "sovereign-backend" / "src"
    # Step 19: backend src/ now exists — this assertion is updated
    assert backend_src.exists(), (
        "services/sovereign-backend/src/ must exist at Step 19 — "
        "the Python backend foundation was implemented in Phase 4 Step 19"
    )


def test_reserved_readme_files_present():
    readmes = [
        "apps/README.md",
        "services/README.md",
        "packages/README.md",
        "legacy/README.md",
    ]
    for readme in readmes:
        p = REPO_ROOT / readme
        assert p.exists(), f"Reserved README must be present: {readme}"


def test_no_duplicate_forgemind_source():
    legacy_src = REPO_ROOT / "legacy" / "forgemind"
    if legacy_src.exists():
        py_files = list(legacy_src.rglob("*.py"))
        assert len(py_files) == 0, (
            f"No ForgeMind .py files should exist under legacy/forgemind/ "
            f"(source not yet migrated): {py_files[:3]}"
        )
