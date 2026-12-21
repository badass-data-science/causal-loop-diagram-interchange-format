"""The example models in examples/ (made up; see docs/expressiveness-review.md)."""

import pytest

from cldif.jcs import storage_form
from cldif.jsonload import loads
from cldif.validate import validate

from .conftest import REPO

EXAMPLES = sorted((REPO / "examples").glob("*/model.cldif.json"))
# Warnings an example is meant to show; every other example has none.
EXPECTED_WARNINGS = {"ambiguous-price": ["link.opposing-mechanisms-unsplit"]}


def test_there_are_examples():
    assert len(EXAMPLES) >= 15


@pytest.mark.parametrize("root", EXAMPLES, ids=lambda p: p.parent.name)
def test_example_is_valid(root):
    result = validate(root)
    assert result.valid, result.errors
    assert [w.code for w in result.warnings] == EXPECTED_WARNINGS.get(root.parent.name, [])


def test_examples_are_in_storage_form():
    for path in sorted((REPO / "examples").rglob("*.cldif.json")):
        raw = path.read_bytes()
        assert raw.decode("utf-8") == storage_form(loads(raw)), path
