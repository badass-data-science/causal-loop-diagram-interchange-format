"""Stripping provenance before sharing (spec 7.9, D23)."""

import json

from cldif.cli import main
from cldif.jcs import sha256_id
from cldif.strip import strip_provenance
from cldif.validate import validate

from .conftest import ROOT_NAME, write_files

M = ROOT_NAME
PROV = {"addedBy": "a.person", "addedOn": "2026-01-02", "status": "reviewed"}


def leaf():
    return {
        "cldif": "0.1",
        "nodes": {"b": {"label": "B", "provenance": PROV}},
        "links": {"k": {"source": "b", "target": "a", "polarity": "-", "provenance": PROV}},
    }


def chain(tmp_path, pinned=True):
    """Root -> mid -> sub/leaf, each include pinned; provenance in root and leaf."""
    files = {
        "sub/leaf.cldif.json": leaf(),
        "mid.cldif.json": {
            "cldif": "0.1",
            "includes": [{"path": "sub/leaf.cldif.json"}],
            "nodes": {"c": {"label": "C"}},
        },
    }
    if pinned:
        files["mid.cldif.json"]["includes"][0]["hash"] = sha256_id(files["sub/leaf.cldif.json"])
    files[M] = {
        "cldif": "0.1",
        "includes": [{"path": "mid.cldif.json"}],
        "nodes": {"a": {"label": "A", "provenance": {"addedBy": "someone"}}},
        "links": {"l": {"source": "a", "target": "b", "polarity": "+"}},
    }
    if pinned:
        files[M]["includes"][0]["hash"] = sha256_id(files["mid.cldif.json"])
    root = write_files(tmp_path, files)
    assert validate(root).valid
    return root


def flattened_without_provenance(root):
    flat = validate(root).flattened
    for collection in ("nodes", "links"):
        for element in flat.get(collection, {}).values():
            element.pop("provenance", None)
    return flat


def test_removes_provenance_from_every_file_and_repins(tmp_path):
    root = chain(tmp_path)
    expected = flattened_without_provenance(root)
    stripped = strip_provenance(root)
    assert stripped.result.valid
    assert sorted(stripped.removed) == [
        (M, "/nodes/a/provenance"),
        ("sub/leaf.cldif.json", "/links/k/provenance"),
        ("sub/leaf.cldif.json", "/nodes/b/provenance"),
    ]
    # mid has no provenance, but its pin on leaf changes, so does root's on mid.
    assert sorted(stripped.repinned) == [
        ("mid.cldif.json", "/includes/0/hash"),
        (M, "/includes/0/hash"),
    ]
    assert sorted(stripped.changed) == ["mid.cldif.json", M, "sub/leaf.cldif.json"]
    for norm, data in stripped.files.items():
        assert data is not None
        (tmp_path / norm).write_bytes(data)
    after = validate(root)
    assert after.valid, after.errors
    assert after.flattened == expected
    assert "a.person" not in "".join(p.read_text() for p in tmp_path.rglob("*.json"))


def test_files_without_changes_are_left_alone(tmp_path):
    root = chain(tmp_path, pinned=False)
    stripped = strip_provenance(root)
    assert stripped.files["mid.cldif.json"] is None
    assert stripped.repinned == []


def test_an_invalid_model_is_not_stripped(model):
    root = model(
        {
            M: {
                "cldif": "0.1",
                "nodes": {"a": {"label": "A", "provenance": PROV}},
                "links": {"l": {"source": "a", "target": "x", "polarity": "+"}},
            }
        }
    )
    stripped = strip_provenance(root)
    assert not stripped.result.valid
    assert stripped.files == {} and stripped.removed == []


def test_cli_strips_in_place(tmp_path, capsys):
    root = chain(tmp_path)
    expected = sha256_id(flattened_without_provenance(root))
    untouched = (tmp_path / "mid.cldif.json").read_bytes()
    assert main(["strip-provenance", str(root)]) == 0
    out = capsys.readouterr().out
    assert "3 provenance members removed from 3 files" in out
    assert f"new model identity: {expected}" in out
    assert (tmp_path / "mid.cldif.json").read_bytes() != untouched  # repinned
    assert main(["strip-provenance", "--check", str(root)]) == 0
    assert "no provenance found" in capsys.readouterr().out


def test_cli_check_reports_and_changes_nothing(tmp_path, capsys):
    root = chain(tmp_path)
    before = {p: p.read_bytes() for p in tmp_path.rglob("*.json")}
    assert main(["strip-provenance", "--check", str(root)]) == 1
    out = capsys.readouterr().out
    assert "provenance at sub/leaf.cldif.json#/nodes/b/provenance" in out
    assert {p: p.read_bytes() for p in tmp_path.rglob("*.json")} == before


def test_cli_out_writes_a_copy(tmp_path, capsys):
    src = tmp_path / "src"
    root = chain(src)
    before = {p: p.read_bytes() for p in src.rglob("*.json")}
    out_dir = tmp_path / "shared"
    assert main(["strip-provenance", "--out", str(out_dir), str(root)]) == 0
    capsys.readouterr()
    assert {p: p.read_bytes() for p in src.rglob("*.json")} == before
    copied = sorted(p.relative_to(out_dir).as_posix() for p in out_dir.rglob("*.json"))
    assert copied == ["mid.cldif.json", M, "sub/leaf.cldif.json"]
    assert validate(out_dir / M).flattened == flattened_without_provenance(root)
    assert main(["validate", "--json", str(out_dir / M)]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True


def test_cli_out_copies_unchanged_files_too(tmp_path, capsys):
    src = tmp_path / "src"
    root = chain(src, pinned=False)
    out_dir = tmp_path / "shared"
    assert main(["strip-provenance", "--out", str(out_dir), str(root)]) == 0
    assert (out_dir / "mid.cldif.json").read_bytes() == (src / "mid.cldif.json").read_bytes()


def test_cli_out_must_not_be_the_model_directory(tmp_path, capsys):
    root = chain(tmp_path)
    assert main(["strip-provenance", "--out", str(tmp_path), str(root)]) == 2


def test_cli_refuses_an_invalid_model(model, capsys):
    root = model(
        {M: {"cldif": "0.1", "links": {"l": {"source": "a", "target": "b", "polarity": "+"}}}}
    )
    assert main(["strip-provenance", str(root)]) == 1
    assert "only from valid models" in capsys.readouterr().out
