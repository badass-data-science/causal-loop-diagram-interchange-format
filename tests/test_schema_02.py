"""The 0.2 JSON Schema (spec docs/spec/cldif-0.2.md, a working draft).

Model files are unchanged in 0.2 (D60.12), so the 0.2 schema's model
part must stay identical to the 0.1 schema. View files are new
(spec 14, D60, D61).
"""

import copy
import json
import re

import pytest
from jsonschema import Draft202012Validator

from cldif.schema import load_schema, validator_for

from .conftest import REPO

SPEC_02 = REPO / "docs" / "spec" / "cldif-0.2.md"


def errors(doc):
    return list(validator_for("0.2").iter_errors(doc))


def appendix_a():
    text = SPEC_02.read_text("utf-8")
    blocks = re.findall(r"```json\n(.*?)```", text[text.index("## Appendix A") :], re.S)
    return [json.loads(b) for b in blocks[:3]]


VIEW = {
    "cldif": "0.2",
    "kind": "view",
    "model": {"path": "model.cldif.json"},
}


def view(**members):
    doc = copy.deepcopy(VIEW)
    doc.update(members)
    return doc


def test_schema_is_a_valid_2020_12_schema():
    schema = load_schema("0.2")
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    Draft202012Validator.check_schema(schema)


def test_schema_id_is_its_published_address():
    assert load_schema("0.2")["$id"] == "https://w3id.org/cldif/schema/0.2"  # D59


def test_model_part_is_the_0_1_schema():
    """D60.12: model documents do not change in 0.2."""
    s01, s02 = load_schema("0.1"), load_schema("0.2")
    for name, definition in s01["$defs"].items():
        assert s02["$defs"][name] == definition, name
    model = dict(s02["$defs"]["modelFile"])
    model.pop("description")
    assert model == {k: s01[k] for k in ("type", "required", "additionalProperties", "properties")}


def test_spec_example_validates():
    root, fragment, view_doc = appendix_a()
    for doc in (root, fragment):
        assert doc["cldif"] == "0.1"
        assert errors({**doc, "cldif": "0.2"}) == []
    assert errors(view_doc) == []


def test_minimal_view():
    assert errors(VIEW) == []


def test_minimal_model():
    assert errors({"cldif": "0.2"}) == []


def test_model_file_has_no_kind():
    # D61.1: a file with kind is checked as a view.
    assert errors({"cldif": "0.2", "kind": "model"})


def test_view_needs_a_model_reference():
    doc = view()
    del doc["model"]
    assert errors(doc)
    assert errors(view(model={}))  # required, so {} is not absent
    assert errors(view(model={"path": "/abs/model.cldif.json"}))
    assert errors(view(model={"path": "https://example.org/model.cldif.json"}))
    assert errors(view(model={"path": "m.cldif.json", "hash": "sha256:abc"}))
    assert errors(view(model={"path": "m.cldif.json", "uri": "urn:x"}))


def test_view_has_no_model_members():
    for member, value in [
        ("includes", [{"path": "a.cldif.json"}]),
        ("nodes", {"a": {"label": "A"}}),
        ("uri", "urn:example:m"),
    ]:
        assert errors(view(**{member: value})), member


@pytest.mark.parametrize(
    "selector, ok",
    [
        ({"ids": ["a", "l1"]}, True),
        ({"loops": ["R1"]}, True),
        ({"roles": ["stock", "org.example:driver"]}, True),
        ({"tags": ["draft"]}, True),
        ({"idPrefix": ["econ."]}, True),
        ({}, False),  # exactly one member (D61.4)
        ({"ids": ["a"], "tags": ["t"]}, False),
        ({"ids": []}, False),
        ({"ids": ["1a"]}, False),
        ({"labels": ["A"]}, False),
    ],
)
def test_selectors(selector, ok):
    assert (errors(view(include=[selector])) == []) is ok
    assert (errors(view(exclude=[selector])) == []) is ok


def test_empty_optional_members_count_as_absent():
    """Spec 3.9: the schema accepts [] and {} for every optional member."""
    doc = view(
        metadata={},
        include=[],
        exclude=[],
        styles=[],
        elementStyles={},
        positions={},
        loopPositions={},
        extensions={},
    )
    assert errors(doc) == []


@pytest.mark.parametrize(
    "style, ok",
    [
        ({"shape": "box", "color": "#A1b2C3", "emphasis": "muted"}, True),
        ({"curvature": -1}, True),
        ({"curvature": 0.25}, True),
        ({"label": "Morale"}, True),
        ({"extensions": {"org.example": {"font": "serif"}}}, True),
        ({}, True),
        ({"shape": "circle"}, False),
        ({"color": "red"}, False),
        ({"color": "#abc"}, False),
        ({"color": "#abcdef\n"}, False),  # whole-string match (D39)
        ({"curvature": 1.5}, False),
        ({"label": ""}, False),
        ({"hidePolarity": True}, False),  # D60.8: no property hides marks
    ],
)
def test_styles(style, ok):
    assert (errors(view(elementStyles={"a": style})) == []) is ok
    assert (errors(view(styles=[{"match": {"ids": ["a"]}, "style": style}])) == []) is ok


def test_style_rule_needs_match_and_style():
    assert errors(view(styles=[{"match": {"ids": ["a"]}}]))
    assert errors(view(styles=[{"style": {"shape": "box"}}]))


def test_positions():
    assert errors(view(positions={"a": {"x": 1.5, "y": -2}})) == []
    assert errors(view(loopPositions={"R1": {"x": 0, "y": 0}})) == []
    assert errors(view(positions={"a": {"x": 1}}))
    assert errors(view(positions={"a": {"x": 1, "y": 2, "z": 3}}))
    assert errors(view(positions={"a": {"x": "1", "y": 2}}))


def test_boundary_links():
    assert errors(view(boundaryLinks="ghost")) == []
    assert errors(view(boundaryLinks="show"))


def test_kind_must_be_view():
    assert errors(view(kind="analysis"))


def test_view_cases_agree_with_the_schema():
    """The schema agrees with the 0.2 cases: in a schema-stage case, the
    file the expected error names fails the schema of its declared
    version (or has no version to choose one by, spec 3.3); every other
    file of a view case passes it."""
    from .conftest import SUITE

    for case_path in sorted((SUITE / "cases").glob("*/*/case.json")):
        case = json.loads(case_path.read_text("utf-8"))
        if not {"views", "version-0.2"} & set(case["features"]):
            continue
        failing = (
            {e["file"] for e in case["expect"]["errors"]} if case["stage"] == "schema" else set()
        )
        files = case_path.parent / "files"
        for path in sorted(files.rglob("*.json")):
            doc = json.loads(path.read_text("utf-8"))
            name = path.relative_to(files).as_posix()
            found = (
                ["no cldif member"]
                if "cldif" not in doc
                else [e.message for e in validator_for(doc["cldif"]).iter_errors(doc)]
            )
            if name in failing:
                assert found, case["id"]
            else:
                assert not found, (case["id"], name, found)
