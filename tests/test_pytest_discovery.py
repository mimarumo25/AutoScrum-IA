"""Verify root discovery and explicitly requested project tests."""
import os
import shutil
import subprocess
import sys
from pathlib import Path


def test_root_discovery_excludes_generated_projects(tmp_path: Path) -> None:
    shutil.copyfile(Path(__file__).resolve().parents[1] / "pyproject.toml", tmp_path / "pyproject.toml")
    root_test = Path("tests/test_canonical.py")
    generated_test = Path("project/generated/tests/test_generated.py")
    for path in (root_test, generated_test):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text("def test_example():\n    assert True\n", encoding="utf-8")

    env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    env.pop("PYTEST_ADDOPTS", None)
    env.pop("PYTEST_PLUGINS", None)
    args = [sys.executable, "-m", "pytest", "--collect-only", "-q"]
    default = subprocess.run(args, cwd=tmp_path, env=env, capture_output=True, text=True, timeout=30)
    assert default.returncode == 0, default.stdout + default.stderr
    assert "test_canonical.py::test_example" in default.stdout
    assert "test_generated.py" not in default.stdout

    explicit = subprocess.run(
        [*args, "project/generated/tests"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert explicit.returncode == 0, explicit.stdout + explicit.stderr
    assert "test_generated.py::test_example" in explicit.stdout
    assert "test_canonical.py" not in explicit.stdout
