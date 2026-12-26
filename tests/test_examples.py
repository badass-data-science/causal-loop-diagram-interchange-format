"""The example models in examples/ (made up; see docs/expressiveness-review.md)."""

import pytest

from cldif.jcs import storage_form
from cldif.jsonload import loads
from cldif.validate import validate

from .conftest import REPO

EXAMPLES = sorted((REPO / "examples").glob("*/model.cldif.json"))
VIEWS = sorted((REPO / "examples").glob("*/*.cldif-view.json"))
# What each example view draws (spec 0.2, Section 14).
SELECTIONS = {
    "workshop/staff": {
        "nodes": ["quality", "staff.stress", "workload"],
        "links": ["staff.l1", "staff.l2"],
        "boundaryLinks": ["mgr.l1", "mgr.l3"],
        "ghosts": ["mgr.complaints", "mgr.hiring"],
        "loops": [],
    },
    "workshop/overview": {
        "nodes": ["mgr.complaints", "mgr.hiring", "quality", "staff.stress", "workload"],
        "links": ["mgr.l1", "mgr.l2", "mgr.l3", "staff.l1", "staff.l2"],
        "boundaryLinks": [],
        "ghosts": [],
        "loops": ["mgr.B1"],
    },
}


def view_id(path):
    return f"{path.parent.name}/{path.name.removesuffix('.cldif-view.json')}"


# Warnings an example is meant to show; every other example has none.
EXPECTED_WARNINGS = {"ambiguous-price": ["link.opposing-mechanisms-unsplit"]}


def test_there_are_examples():
    assert len(EXAMPLES) >= 15


@pytest.mark.parametrize("root", EXAMPLES, ids=lambda p: p.parent.name)
def test_example_is_valid(root):
    result = validate(root)
    assert result.valid, result.errors
    assert [w.code for w in result.warnings] == EXPECTED_WARNINGS.get(root.parent.name, [])


def test_every_example_view_has_its_selection():
    assert sorted(map(view_id, VIEWS)) == sorted(SELECTIONS)


@pytest.mark.parametrize("path", VIEWS, ids=view_id)
def test_example_view_is_valid(path):
    # No warnings: a changed model would give view.model-changed for a pin.
    result = validate(path)
    assert result.valid, result.errors
    assert result.warnings == []
    assert result.selection is not None
    assert result.selection.to_json() == SELECTIONS[view_id(path)]


def test_examples_are_in_storage_form():
    paths = [*(REPO / "examples").rglob("*.cldif.json"), *VIEWS]
    for path in sorted(paths):
        raw = path.read_bytes()
        assert raw.decode("utf-8") == storage_form(loads(raw)), path
