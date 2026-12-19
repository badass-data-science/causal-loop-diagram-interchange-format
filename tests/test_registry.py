"""The code registry, the spec and the suite design stay in step."""

import json
import re

from .conftest import REPO, SPEC, SUITE

REGISTRY = json.loads((SUITE / "error-codes.json").read_text("utf-8"))["codes"]
TEXT = SPEC.read_text("utf-8")
CLAUSES = set(re.findall(r"^\*Clause:\* `([^`]+)`", TEXT, re.M))


def section(start: str, end: str) -> str:
    return TEXT[TEXT.index(start) : TEXT.index(end)]


def test_errors_match_spec_12_5():
    rows = re.findall(r"^\| `([a-z.-]+)` \| ([a-z]+) \|", section("### 12.5", "### 12.6"), re.M)
    registry = {
        (c["code"], c["stage"]) for c in REGISTRY if c["kind"] == "error" and c["since"] == "0.1"
    }
    assert set(rows) == registry


def test_warnings_match_spec_12_6():
    rows = set(re.findall(r"^\| `([a-z.-]+)` \|", section("### 12.6", "### 12.7"), re.M))
    registry = {c["code"] for c in REGISTRY if c["kind"] == "warning" and c["since"] == "0.1"}
    assert rows == registry


def test_reserved_codes_match_spec_12_7():
    body = section("### 12.7", "### 12.8").split("\n", 3)[3]  # after the clause line
    reserved = set(re.findall(r"`([a-z]+\.[a-z-]+)`", body))
    registry = {c["code"] for c in REGISTRY if c["since"] != "0.1"}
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
