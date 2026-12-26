"""The code registry, the spec and the suite design stay in step."""

import json
import re

import pytest

from .conftest import REPO, SPEC, SUITE

REGISTRY = json.loads((SUITE / "error-codes.json").read_text("utf-8"))["codes"]
TEXT = SPEC.read_text("utf-8")
# Clause names of 0.1 and of the 0.2 working draft, which adds the view clauses.
CLAUSES = {
    name
    for spec in (SPEC, SPEC.with_name("cldif-0.2.md"))
    for name in re.findall(r"^\*Clause:\* `([^`]+)`", spec.read_text("utf-8"), re.M)
}
# Each spec, with the versions whose codes it reports: 0.1, and the 0.2
# working draft, where the view codes are no longer reserved.
SPECS = [
    pytest.param(SPEC, ("0.1",), id="0.1"),
    pytest.param(SPEC.with_name("cldif-0.2.md"), ("0.1", "0.2"), id="0.2"),
]


def section(spec, start: str, end: str) -> str:
    text = spec.read_text("utf-8")
    return text[text.index(start) : text.index(end)]


@pytest.mark.parametrize("spec, versions", SPECS)
def test_errors_match_spec_12_5(spec, versions):
    table = section(spec, "### 12.5", "### 12.6")
    rows = re.findall(r"^\| `([a-z.-]+)` \| ([a-z]+) \|", table, re.M)
    registry = {
        (c["code"], c["stage"]) for c in REGISTRY if c["kind"] == "error" and c["since"] in versions
    }
    assert set(rows) == registry


@pytest.mark.parametrize("spec, versions", SPECS)
def test_warnings_match_spec_12_6(spec, versions):
    rows = set(re.findall(r"^\| `([a-z.-]+)` \|", section(spec, "### 12.6", "### 12.7"), re.M))
    registry = {c["code"] for c in REGISTRY if c["kind"] == "warning" and c["since"] in versions}
    assert rows == registry


@pytest.mark.parametrize("spec, versions", SPECS)
def test_reserved_codes_match_spec_12_7(spec, versions):
    body = section(spec, "### 12.7", "### 12.8").split("\n", 3)[3]  # after the clause line
    reserved = set(re.findall(r"`([a-z]+\.[a-z-]+)`", body))
    registry = {c["code"] for c in REGISTRY if c["since"] not in versions}
    assert reserved == registry


def test_registry_matches_the_design_document():
    design = (REPO / "docs" / "conformance-suite-design.md").read_text("utf-8")
    rows = {
        (code, stage)
        for code, stage in re.findall(r"^\| `([a-z.-]+)` \| ([a-z]+) \|", design, re.M)
    }
    assert rows == {(c["code"], c["stage"]) for c in REGISTRY}


def test_codes_are_unique_and_clauses_exist():
    codes = [c["code"] for c in REGISTRY]
    assert len(codes) == len(set(codes))
    for entry in REGISTRY:
        assert set(entry["clauses"]) <= CLAUSES, entry


def test_clause_names_are_unique():
    names = re.findall(r"^\*Clause:\* `([^`]+)`", TEXT, re.M)
    assert len(names) == len(set(names))
