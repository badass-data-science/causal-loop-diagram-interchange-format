"""Shared helpers for the test suite."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SPEC = REPO / "docs" / "spec" / "cldif-0.1.md"
SUITE = REPO / "conformance"
ROOT_NAME = "model.cldif.json"


def write_files(base: Path, files: dict[str, object]) -> Path:
    """Write a model's files under ``base``; return the root file's path.

    Values that are strings are written as is; anything else as JSON.
    The root is ``model.cldif.json``.
    """
    for name, content in files.items():
        path = base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, (str, bytes)):
            data = content.encode("utf-8") if isinstance(content, str) else content
            path.write_bytes(data)
        else:
            path.write_text(json.dumps(content), encoding="utf-8")
    return base / ROOT_NAME


@pytest.fixture
def model(tmp_path):
    """Write files and return the root path: ``model({...})``."""

    def make(files: dict[str, object]) -> Path:
        return write_files(tmp_path, files)

    return make


def codes(findings) -> list[tuple]:
    """(code, file, pointer) for each finding, for compact assertions."""
    return [(f.code, f.file, f.pointer) for f in findings]


def nodes(*ids: str) -> dict:
    return {i: {"label": i.upper()} for i in ids}
