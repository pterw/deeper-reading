"""Entry scripts leave no bytecode cache in the installed folder.

The installers own only the files they copied. A `__pycache__` written by a run
survives an uninstall and blocks the next install.
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from layout import SKILL_ROOT

SCRIPTS = SKILL_ROOT / "scripts"
MAIN_BLOCK = re.compile(r"^if __name__ == ['\"]__main__['\"]:", re.MULTILINE)
ENTRY_SCRIPTS = sorted(
    path.name for path in SCRIPTS.glob("*.py") if MAIN_BLOCK.search(path.read_text(encoding="utf-8"))
)


def _run_in_copy(tmp_path: Path, *args: str) -> tuple[subprocess.CompletedProcess, Path]:
    """Run Python in a cache-free copy of the scripts, with bytecode writing at its default."""
    copy = tmp_path / "scripts"
    shutil.copytree(SCRIPTS, copy, ignore=shutil.ignore_patterns("__pycache__"))
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in ("PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX")
    }
    result = subprocess.run(
        [sys.executable, *args], cwd=copy, env=env, capture_output=True, text=True, timeout=60
    )
    return result, copy / "__pycache__"


def test_entry_scripts_are_found():
    """An empty list would leave the parametrized test below with no cases."""
    assert ENTRY_SCRIPTS


@pytest.mark.parametrize("script", ENTRY_SCRIPTS)
def test_entry_script_writes_no_bytecode_cache(script, tmp_path):
    result, cache = _run_in_copy(tmp_path, script, "--help")
    assert result.returncode == 0, result.stderr
    assert not cache.exists()


def test_control_plain_import_writes_a_bytecode_cache(tmp_path):
    """Control: in the same environment Python does write a cache unless a script stops it."""
    result, cache = _run_in_copy(tmp_path, "-c", "import chunk_common")
    assert result.returncode == 0, result.stderr
    assert cache.is_dir()
