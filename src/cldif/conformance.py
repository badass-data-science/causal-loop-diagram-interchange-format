"""Run the conformance suite (docs/conformance-suite-design.md).

Each case is a directory with ``case.json`` and a ``files/`` directory.
Results are compared by code, file and pointer, never by message:

- ``valid`` must match;
- single-fault cases: at least one error, and every reported error must
  match the expected one (code and file, plus pointer where expected);
- ``multi-fault`` cases: the reported errors must equal the expected set;
- warnings, when the model is expected to be valid: the reported
  warnings must equal ``expect.warnings`` (an absent list means none);
- an expected ``flattened`` file must equal the output as a JSON value;
- an expected ``hash`` must equal the output's (D47);
- an expected ``selection`` must equal the output's, when it gives one.

Cases tagged with a feature this implementation does not support are
skipped (``FEATURES_UNSUPPORTED``): for now, cases that need CLDIF 0.2.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .findings import JSONObject
from .schema import SUPPORTED_VERSIONS
from .validate import Result, validate

# Features of cases this implementation cannot run yet (case.schema.json).
FEATURES_UNSUPPORTED: frozenset[str] = (
    frozenset() if "0.2" in SUPPORTED_VERSIONS else frozenset({"version-0.2", "views"})
)


@dataclass
class CaseOutcome:
    case_id: str
    passed: bool
    problems: list[str] = field(default_factory=list)
    skipped: bool = False


def _matches(reported: JSONObject, expected: JSONObject) -> bool:
    if reported["code"] != expected["code"] or reported["file"] != expected["file"]:
        return False
    return "pointer" not in expected or reported["pointer"] == expected["pointer"]


def _key(finding: JSONObject) -> tuple[str, str, str | None]:
    return (finding["code"], finding["file"], finding.get("pointer"))


def compare(case: JSONObject, case_dir: Path, result: Result) -> list[str]:
    """Problems with ``result`` against ``case``; empty if it passes."""
    expect = case["expect"]
    out = result.to_json()
    problems: list[str] = []
    if out["valid"] != expect["valid"]:
        problems.append(f"expected valid={expect['valid']}, got valid={out['valid']}")
    expected_errors = expect.get("errors", [])
    if "multi-fault" in case.get("features", []):
        if {_key(e) for e in out["errors"]} != {_key(e) for e in expected_errors}:
            problems.append(f"errors {out['errors']} differ from {expected_errors}")
    elif not expect["valid"]:
        if not out["errors"]:
            problems.append("expected an error, got none")
        for error in out["errors"]:
            if not any(_matches(error, e) for e in expected_errors):
                problems.append(f"unexpected error {_key(error)}: {error['message']}")
    if expect["valid"] or "warnings" in expect:
        got = sorted(_key(w) for w in out["warnings"])
        want = sorted(_key(w) for w in expect.get("warnings", []))
        if got != want:
            problems.append(f"warnings {got} differ from {want}")
    if "flattened" in expect:
        wanted = json.loads((case_dir / expect["flattened"]).read_text("utf-8"))
        if out["flattened"] != wanted:
            problems.append("flattened model differs from " + expect["flattened"])
    if "hash" in expect and out.get("hash") is not None and out["hash"] != expect["hash"]:
        problems.append(f"hash {out['hash']} differs from {expect['hash']}")
    selection = out.get("selection")
    if "selection" in expect and selection is not None and selection != expect["selection"]:
        problems.append(f"selection {selection} differs from {expect['selection']}")
    return problems


def run_case(case_dir: Path) -> CaseOutcome:
    case = json.loads((case_dir / "case.json").read_text("utf-8"))
    if FEATURES_UNSUPPORTED & set(case.get("features", [])):
        return CaseOutcome(case["id"], True, skipped=True)
    result = validate(case_dir / "files" / case["root"])
    problems = compare(case, case_dir, result)
    return CaseOutcome(case["id"], not problems, problems)


def case_dirs(suite_dir: Path) -> list[Path]:
    """The case directories listed in the suite's ``index.json``."""
    index = json.loads((suite_dir / "index.json").read_text("utf-8"))
    return [suite_dir / "cases" / case_id for case_id in index["cases"]]


def run_suite(suite_dir: Path) -> list[CaseOutcome]:
    return [run_case(d) for d in case_dirs(Path(suite_dir))]
