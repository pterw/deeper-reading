from __future__ import annotations

import ast

import pytest

from layout import ROOT, SKILL_ROOT

RUNTIME_TEXT_FILES = [
    SKILL_ROOT / "SKILL.md",
    ROOT / "README.md",
    ROOT / "installer" / "USAGE.md",
    *sorted((SKILL_ROOT / "references").glob("*.md")),
    *sorted((SKILL_ROOT / "modules").glob("*.md")),
    SKILL_ROOT / "scripts" / "verify_run.py",
]


def test_runtime_payload_does_not_require_external_process_framework():
    for pattern in ("references/*.md", "modules/*.md"):
        assert list(SKILL_ROOT.glob(pattern)), f"{pattern} matches no file"
    offenders = []
    for path in RUNTIME_TEXT_FILES:
        if "superpowers" in path.read_text(encoding="utf-8").lower():
            offenders.append(path.relative_to(ROOT).as_posix())
    assert offenders == [], offenders


def _is_tests(module: str) -> bool:
    return module == "tests" or module.startswith("tests.")


def _imports_tests(source: str, filename: str = "<string>") -> bool:
    """Check static imports and literal dynamic imports without running a script."""
    tree = ast.parse(source, filename)
    modules = {"importlib": "import_module", "builtins": "__import__"}
    loaders = {"__import__", "builtins.__import__", "importlib.import_module"}
    # Collect aliases first. A function can use a loader imported later in the file.
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if _is_tests(alias.name):
                    return True
                if alias.name in modules and alias.asname:
                    loaders.add(f"{alias.asname}.{modules[alias.name]}")
        elif isinstance(node, ast.ImportFrom) and not node.level:
            if _is_tests(node.module or ""):
                return True
            for alias in node.names:
                if alias.name == modules.get(node.module):
                    loaders.add(alias.asname or alias.name)

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        target = node.args[0] if node.args else next(
            (kw.value for kw in node.keywords if kw.arg == "name"), None
        )
        if (isinstance(target, ast.Constant) and isinstance(target.value, str)
                and _is_tests(target.value) and ast.unparse(node.func) in loaders):
            return True
    return False


@pytest.mark.parametrize("source", [
    "import tests",
    "from tests.helpers import sample",
    "import os, tests.helpers as helpers",
    "def run():\n    import os, tests",
    'importlib.import_module("tests.helpers")',
    'import importlib as il\nil.import_module(name="tests")',
    'from importlib import import_module as load\nload("tests.data")',
    '__import__("tests")',
    'builtins.__import__("tests.helpers")',
    'from builtins import __import__ as load\nload("tests")',
    'import builtins as b\nb.__import__("tests.helpers")',
])
def test_detects_import_of_unshipped_tests(source):
    assert _imports_tests(source)


@pytest.mark.parametrize("source", [
    "import tests_support, package.tests",
    "from .tests import sample",
    '"""Example:\nimport tests\n"""',
    'importlib.import_module("tests_support")',
    'other.import_module("tests")',
    'importlib.import_module(module_name)',
    'print("tests")',
])
def test_ignores_non_test_imports_and_examples(source):
    assert not _imports_tests(source)


def test_scripts_do_not_import_from_tests():
    scripts = sorted((SKILL_ROOT / "scripts").rglob("*.py"))
    assert scripts, "scripts/ matches no .py file"
    offenders = [
        path.relative_to(ROOT).as_posix()
        for path in scripts
        if _imports_tests(path.read_text(encoding="utf-8"), str(path))
    ]
    assert offenders == [], offenders


def test_verifier_uses_package_native_process_vocabulary():
    text = (SKILL_ROOT / "scripts" / "verify_run.py").read_text(encoding="utf-8")
    for token in ("failure_diagnosed", "architecture_stop", "alternative_designed", "plan_revised"):
        assert token in text
