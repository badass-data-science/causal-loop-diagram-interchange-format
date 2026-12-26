"""The conformance suite: every case passes, and the suite is well formed."""

import json
import re

import pytest
from jsonschema import Draft202012Validator

from cldif.conformance import case_dirs, compare, run_case
from cldif.jcs import storage_form
from cldif.jsonload import loads
from cldif.validate import Result

from .conftest import SPEC, SUITE

CASES = case_dirs(SUITE)
REGISTRY = json.loads((SUITE / "error-codes.json").read_text("utf-8"))["codes"]
# Cases cite clauses of 0.1 and of the 0.2 working draft (views).
SPEC_02 = SPEC.with_name("cldif-0.2.md")
CLAUSES = {
    name
    for spec in (SPEC, SPEC_02)
    for name in re.findall(r"^\*Clause:\* `([^`]+)`", spec.read_text("utf-8"), re.M)
}


def load_case(case_dir):
    return json.loads((case_dir / "case.json").read_text("utf-8"))


@pytest.mark.parametrize("case_dir", CASES, ids=lambda d: d.relative_to(SUITE / "cases").as_posix())
def test_case_passes(case_dir):
    outcome = run_case(case_dir)
    assert outcome.passed, outcome.problems


def test_index_lists_every_case_directory():
    on_disk = sorted(
        p.parent.relative_to(SUITE / "cases").as_posix()
        for p in (SUITE / "cases").glob("*/*/case.json")
    )
    listed = json.loads((SUITE / "index.json").read_text("utf-8"))["cases"]
    assert listed == on_disk


@pytest.mark.parametrize("case_dir", CASES, ids=lambda d: d.name)
def test_case_is_well_formed(case_dir):
    schema = json.loads((SUITE / "schemas" / "case.schema.json").read_text("utf-8"))
    case = load_case(case_dir)
    Draft202012Validator(schema).validate(case)
    assert case["id"] == case_dir.relative_to(SUITE / "cases").as_posix()
    assert set(case["spec"]) <= CLAUSES, set(case["spec"]) - CLAUSES
    known = {c["code"] for c in REGISTRY}
    for finding in case["expect"].get("errors", []) + case["expect"].get("warnings", []):
        assert finding["code"] in known
    assert (case_dir / "files" / case["root"]).is_file()
    assert case["id"].startswith("valid/" if case["expect"]["valid"] else "invalid/")


def test_one_invalid_case_per_v0_1_error_code():
    tested = {e["code"] for d in CASES for e in load_case(d)["expect"].get("errors", [])}
    v01 = {c["code"] for c in REGISTRY if c["kind"] == "error" and c["since"] == "0.1"}
    untestable = {c["code"] for c in REGISTRY if "note" in c}
    assert untestable == {"include.version-mismatch", "include.unreadable"}
    assert v01 - untestable <= tested


def test_one_case_per_v0_1_warning():
    tested = {w["code"] for d in CASES for w in load_case(d)["expect"].get("warnings", [])}
    v01 = {c["code"] for c in REGISTRY if c["kind"] == "warning" and c["since"] == "0.1"}
    assert v01 <= tested


def test_generated_suite_files_are_in_storage_form():
    """case.json, expected files and the registries; fixtures may be hand-written."""
    paths = [SUITE / "index.json", SUITE / "error-codes.json"]
    paths += sorted((SUITE / "cases").glob("*/*/case.json"))
    paths += sorted((SUITE / "cases").glob("*/*/expected/*.json"))
    for path in paths:
        raw = path.read_bytes()
        assert raw.decode("utf-8") == storage_form(loads(raw)), path


# -- the runner's comparison rules ---------------------------------------


def _result(errors=(), warnings=()):
    from cldif.findings import Finding

    return Result(
        errors=[Finding(*e, "m") for e in errors], warnings=[Finding(*w, "m") for w in warnings]
    )


def test_runner_rejects_a_wrong_code():
    case = {"expect": {"valid": False, "errors": [{"code": "loop.empty", "file": "m"}]}}
    assert compare(case, SUITE, _result([("loop.not-closed", "m", "/loops/R")]))


def test_runner_ignores_pointer_when_not_given_and_checks_it_when_given():
    case = {"expect": {"valid": False, "errors": [{"code": "schema.invalid", "file": "m"}]}}
    assert compare(case, SUITE, _result([("schema.invalid", "m", "/x")])) == []
    case["expect"]["errors"][0]["pointer"] = "/y"
    assert compare(case, SUITE, _result([("schema.invalid", "m", "/x")]))


def test_runner_requires_an_error_for_invalid_cases():
    case = {"expect": {"valid": False, "errors": [{"code": "loop.empty", "file": "m"}]}}
    assert compare(case, SUITE, _result())


def test_runner_treats_missing_warnings_as_none_for_valid_cases():
    case = {"expect": {"valid": True}}
    assert compare(case, SUITE, _result(warnings=[("node.duplicate-label", "m", "/nodes/b")]))


def test_runner_multi_fault_needs_the_exact_set():
    case = {
        "features": ["multi-fault"],
        "expect": {
            "valid": False,
            "errors": [
                {"code": "loop.empty", "file": "m", "pointer": "/loops/A"},
                {"code": "loop.empty", "file": "m", "pointer": "/loops/B"},
            ],
        },
    }
    assert compare(case, SUITE, _result([("loop.empty", "m", "/loops/A")]))
    assert (
        compare(
            case, SUITE, _result([("loop.empty", "m", "/loops/A"), ("loop.empty", "m", "/loops/B")])
        )
        == []
    )


def test_include_and_model_errors_give_a_pointer():
    """conformance-suite-design.md: pointers are required except for schema errors."""
    for case_dir in CASES:
        case = load_case(case_dir)
        if case["stage"] in ("include", "model"):
            for finding in case["expect"].get("errors", []) + case["expect"].get("warnings", []):
                assert "pointer" in finding, (case["id"], finding)


def test_invalid_cases_have_one_fault_unless_tagged():
    for case_dir in CASES:
        case = load_case(case_dir)
        if not case["expect"]["valid"] and "multi-fault" not in case["features"]:
            assert len(case["expect"]["errors"]) == 1, case["id"]


def appendix_a(spec):
    """The JSON examples of a spec's Appendix A, parsed, in order."""
    text = spec.read_text("utf-8")
    appendix = text[text.index("## Appendix A.") : text.index("## Appendix B.")]
    return [loads(block.encode()) for block in re.findall(r"```json\n(.*?)```", appendix, re.S)]


@pytest.mark.parametrize("spec", [SPEC, SPEC_02], ids=["0.1", "0.2"])
def test_spec_example_case_matches_appendix_a(spec):
    # Both specs give the same model; the 0.2 draft adds a view of it.
    blocks = appendix_a(spec)
    for case in ("spec-example", "view-spec-example"):
        files = SUITE / "cases" / "valid" / case / "files"
        assert blocks[0] == loads((files / "model.cldif.json").read_bytes())
        assert blocks[1] == loads((files / "shared" / "population.cldif.json").read_bytes())
    assert len(blocks) == (2 if spec == SPEC else 3)


def test_spec_view_example_case_matches_appendix_a():
    files = SUITE / "cases" / "valid" / "view-spec-example" / "files"
    assert appendix_a(SPEC_02)[2] == loads((files / "crowding.cldif-view.json").read_bytes())


def test_scale_case_matches_its_generator():
    import runpy

    namespace = runpy.run_path(str(SUITE / "generators" / "scale_ring.py"))
    generated = storage_form(namespace["model"]()).encode("utf-8")
    committed = SUITE / "cases" / "valid" / "scale-ring" / "files" / "model.cldif.json"
    # A plain bool, so that a mismatch does not make pytest diff 350 KB.
    same = generated == committed.read_bytes()
    assert same, "the scale case differs from its generator's output"


def test_every_valid_case_gives_its_hash():
    """D47: valid cases give expect.hash; the case schema forbids it on invalid ones."""
    for case_dir in CASES:
        case = load_case(case_dir)
        assert ("hash" in case["expect"]) == case["expect"]["valid"], case["id"]


def test_runner_compares_the_hash_only_when_both_give_it():
    good = "sha256:" + "0" * 64
    case = {"expect": {"valid": True, "hash": good}}
    assert compare(case, SUITE, Result(flattened={"cldif": "0.1"}))
    # An implementation that gives no hash is not compared.
    assert compare(case, SUITE, Result()) == []
    right = {"expect": {"valid": True, "hash": Result(flattened={"cldif": "0.1"}).hash}}
    assert compare(right, SUITE, Result(flattened={"cldif": "0.1"})) == []
    without = {"expect": {"valid": True}}
    assert compare(without, SUITE, Result(flattened={"cldif": "0.1"})) == []


def test_case_schema_rejects_a_hash_on_an_invalid_case():
    schema = json.loads((SUITE / "schemas" / "case.schema.json").read_text("utf-8"))
    case = load_case(SUITE / "cases" / "invalid" / "json-too-deep")
    case["expect"]["hash"] = "sha256:" + "0" * 64
    assert not Draft202012Validator(schema).is_valid(case)
