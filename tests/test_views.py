"""The validator on view documents (spec 0.2, Section 14).

The conformance suite covers the rules case by case; these tests cover
what a case cannot: the result protocol and command line for views,
fragments that are not models, and the selection rules on edge cases.
"""

import json

from jsonschema import Draft202012Validator

from cldif import validate
from cldif.cli import main
from cldif.jcs import sha256_id

from .conftest import SUITE, write_files

V = "view.cldif-view.json"
M = "model.cldif.json"
MODEL = {
    "cldif": "0.1",
    "nodes": {"a": {"label": "A"}, "b": {"label": "B"}, "c": {"label": "C"}},
    "links": {
        "ab": {"source": "a", "target": "b", "polarity": "+"},
        "ba": {"source": "b", "target": "a", "polarity": "-"},
        "bc": {"source": "b", "target": "c", "polarity": "+"},
        "cc": {"source": "c", "target": "c", "polarity": "-"},
    },
    "loops": {"B1": {"links": ["ab", "ba"]}, "B2": {"links": ["cc"]}},
}


def view(**members):
    return {"cldif": "0.2", "kind": "view", "model": {"path": M}, **members}


def run(tmp_path, view_doc, model=MODEL, extra=None):
    files = {M: model, V: view_doc, **(extra or {})}
    write_files(tmp_path, files)
    return validate(tmp_path / V)


def codes(findings):
    return [(f.code, f.file, f.pointer) for f in findings]


def test_result_for_a_valid_view(tmp_path):
    doc = view(include=[{"ids": ["a", "b"]}])
    result = run(tmp_path, doc)
    out = result.to_json()
    assert out["valid"] is True
    assert out["flattened"] is None  # a view has no flattened form
    assert out["hash"] == sha256_id(doc)  # spec 14.12
    assert out["selection"] == {
        "nodes": ["a", "b"],
        "links": ["ab", "ba"],
        "boundaryLinks": [],
        "ghosts": [],
        "loops": ["B1"],
    }


def test_result_for_an_invalid_view(tmp_path):
    out = run(tmp_path, view(include=[{"ids": ["zz"]}])).to_json()
    assert out["valid"] is False and out["hash"] is None and out["selection"] is None


def test_model_results_have_no_selection(tmp_path):
    write_files(tmp_path, {M: MODEL})
    assert "selection" not in validate(tmp_path / M).to_json()


def test_a_self_loop_is_never_a_boundary_link(tmp_path):
    sel = run(tmp_path, view(include=[{"ids": ["c"]}], boundaryLinks="ghost")).selection
    assert sel is not None
    assert sel.links == {"cc"} and sel.loops == {"B2"}
    assert sel.boundary_links == {"bc"} and sel.ghosts == {"b"}


def test_a_link_included_brings_its_nodes_but_exclusion_wins(tmp_path):
    doc = view(include=[{"ids": ["bc"]}], exclude=[{"ids": ["c"]}])
    sel = run(tmp_path, doc).selection
    assert sel is not None and sel.nodes == {"b"} and sel.links == set()


def test_partial_loop_named_in_a_style_rule(tmp_path):
    # Spec 14.6: any loops selector names a loop, including a style rule's.
    doc = view(
        exclude=[{"ids": ["ba"]}],
        styles=[{"match": {"loops": ["B1"]}, "style": {"emphasis": "strong"}}],
    )
    result = run(tmp_path, doc)
    assert codes(result.warnings) == [("view.partial-loop", V, "/styles/0/match/loops/0")]


def test_a_fragment_must_be_a_model(tmp_path):
    # Spec 14.1: model files have no kind, so a view reached by includes
    # fails the model schema.
    model = {"cldif": "0.2", "includes": [{"path": "f.cldif.json"}]}
    write_files(tmp_path, {M: model, "f.cldif.json": view()})
    result = validate(tmp_path / M)
    assert [(c, f) for c, f, _ in codes(result.errors)] == [("schema.invalid", "f.cldif.json")]


def test_model_in_a_subdirectory_reports_its_files_from_the_view(tmp_path):
    broken = json.loads(json.dumps(MODEL))
    broken["links"]["bc"]["target"] = "zz"
    doc = {**view(), "model": {"path": "m/model.cldif.json"}}
    write_files(tmp_path, {"m/model.cldif.json": broken, V: doc})
    result = validate(tmp_path / V)
    assert codes(result.errors) == [
        ("link.unknown-endpoint", "m/model.cldif.json", "/links/bc/target")
    ]


def test_a_view_naming_itself_is_not_a_model(tmp_path):
    result = run(tmp_path, {**view(), "model": {"path": V}})
    assert codes(result.errors) == [("view.model-not-a-model", V, "/model/path")]


def test_cli_hash_prints_the_view_identity(tmp_path, capsys):
    doc = view()
    run(tmp_path, doc)
    assert main(["hash", str(tmp_path / V)]) == 0
    assert capsys.readouterr().out.strip() == sha256_id(doc)


def test_cli_flatten_refuses_a_view(tmp_path, capsys):
    run(tmp_path, view())
    assert main(["flatten", str(tmp_path / V)]) == 2
    assert "no flattened form" in capsys.readouterr().err


def test_cli_json_for_a_view_matches_the_result_schema(tmp_path, capsys):
    run(tmp_path, view(boundaryLinks="ghost", include=[{"ids": ["a"]}]))
    assert main(["validate", "--json", str(tmp_path / V)]) == 0
    out = json.loads(capsys.readouterr().out)
    schema = json.loads((SUITE / "schemas" / "result.schema.json").read_text("utf-8"))
    Draft202012Validator(schema).validate(out)
    assert out["selection"]["ghosts"] == ["b"]
