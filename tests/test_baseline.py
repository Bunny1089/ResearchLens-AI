"""Baseline smoke tests verifying Python syntax and importable repository modules."""

import ast
import importlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for candidate in (ROOT / 'src', ROOT / 'backend', ROOT):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

PYTHON_FILES = ['backend/__init__.py', 'backend/main.py', 'backend/src/__init__.py', 'backend/src/analytics.py', 'backend/src/config.py', 'backend/src/pdf_processor.py', 'backend/src/rag_engine.py', 'backend/src/vector_store.py', 'backend/verify_rag.py']
MODULES = ['backend.main', 'backend.verify_rag']


@pytest.mark.parametrize("rel_path", PYTHON_FILES)
def test_python_files_parse_cleanly(rel_path: str) -> None:
    path = ROOT / rel_path
    assert path.is_file()
    source = path.read_text(encoding='utf-8')
    tree = ast.parse(source, filename=rel_path)
    assert tree is not None


@pytest.mark.parametrize("module_name", MODULES)
def test_module_imports_when_deps_available(module_name: str) -> None:
    try:
        mod = importlib.import_module(module_name)
    except ModuleNotFoundError as exc:
        # External runtime-only packages may not be installed in lightweight CI runner
        if exc.name and exc.name.split('.')[0] != module_name.split('.')[0]:
            pytest.skip(f'Optional runtime dependency unavailable: {exc.name}')
        raise
    assert mod is not None
