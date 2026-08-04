"""
Foundation Test: Legacy ForgeMind Preservation
Verifies ForgeMind source, dependencies, and CLI entry points are unchanged.
"""
import hashlib
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent

# SHA-256 hashes from the Step 11 baseline record
FORGEMIND_DEP_HASHES = {
    "requirements.txt": "eef51105988a41cf87aa36237d8e2d419d08d3097df820490afa5845ee44c232",
    "pyproject.toml": "8442236d6fb1bc805afd8fc8e0ee3591ada4cf9d5bdce0103cecd64ca36f7c6d",
}

REQUIRED_FORGEMIND_PATHS = [
    "main.py",
    "src/__init__.py",
    "src/console.py",
    "src/errors.py",
    "src/paths.py",
    "src/config_loader.py",
    "src/device.py",
    "src/seed.py",
    "src/data_prep.py",
    "src/tokenizer_train.py",
    "src/model.py",
    "src/train.py",
    "src/inference.py",
    "src/diagnostics.py",
    "src/checkpoint.py",
    "requirements.txt",
    "pyproject.toml",
    "tests",
    "config/data_config.json",
    "config/model_config.json",
    "config/train_config.json",
    "config/sample_config.json",
]


def test_main_py_present():
    assert (REPO_ROOT / "main.py").exists(), "ForgeMind main.py must be present"


def test_forgemind_source_paths_present():
    for rel_path in REQUIRED_FORGEMIND_PATHS:
        p = REPO_ROOT / rel_path
        assert p.exists(), f"ForgeMind path must be present: {rel_path}"


def test_requirements_txt_hash_unchanged():
    """Verify requirements.txt was not modified from the Step 11 baseline."""
    p = REPO_ROOT / "requirements.txt"
    actual = hashlib.sha256(p.read_bytes()).hexdigest()
    expected = FORGEMIND_DEP_HASHES["requirements.txt"]
    assert actual == expected, (
        f"requirements.txt hash changed from baseline!\n"
        f"  Expected: {expected}\n"
        f"  Actual:   {actual}\n"
        "ForgeMind dependency files must not be modified."
    )


def test_forgemind_source_not_copied_to_legacy():
    """ForgeMind source must not have been copied under legacy/forgemind/."""
    legacy_forgemind = REPO_ROOT / "legacy" / "forgemind"
    if legacy_forgemind.exists():
        py_files = list(legacy_forgemind.rglob("*.py"))
        assert len(py_files) == 0, (
            f"ForgeMind source must not be copied to legacy/forgemind/ "
            f"(not yet migrated). Found: {[str(f.relative_to(REPO_ROOT)) for f in py_files[:3]]}"
        )


def test_forgemind_source_not_moved():
    """main.py must still be at repository root, not relocated."""
    assert (REPO_ROOT / "main.py").exists(), (
        "main.py must remain at repository root — ForgeMind was not moved"
    )
    # Also verify it is not duplicated
    other_mains = [
        p for p in REPO_ROOT.rglob("main.py")
        if "node_modules" not in str(p) and ".venv" not in str(p)
        and p != REPO_ROOT / "main.py"
    ]
    assert len(other_mains) == 0, (
        f"main.py must exist only at repository root, found duplicates: {other_mains}"
    )


def test_no_bootstrap_file_imports_forgemind():
    """Bootstrap utility and foundation tests must not import ForgeMind internals."""
    bootstrap_py = REPO_ROOT / "scripts" / "bootstrap.py"
    if bootstrap_py.exists():
        content = bootstrap_py.read_text(encoding="utf-8")
        forgemind_imports = [
            "from src.",
            "import src.",
            "from config_loader",
            "import config_loader",
            "from errors import",
            "from model import",
        ]
        for imp in forgemind_imports:
            assert imp not in content, (
                f"bootstrap.py must not import ForgeMind internals: found '{imp}'"
            )


def test_reserved_legacy_readme_present():
    assert (REPO_ROOT / "legacy" / "README.md").exists(), (
        "legacy/README.md (reserved directory README) must be present"
    )


def test_forgemind_tests_directory_present():
    assert (REPO_ROOT / "tests").is_dir(), "tests/ directory must be present"
    # Legacy ForgeMind tests should still be there
    legacy_tests = list((REPO_ROOT / "tests").glob("test_*.py"))
    assert len(legacy_tests) > 0, (
        "ForgeMind legacy test files must still be present in tests/"
    )
