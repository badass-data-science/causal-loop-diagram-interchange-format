"""The bundled JSON Schema."""

import pytest
from jsonschema import Draft202012Validator

from cldif.schema import load_schema, validator_for


def errors(doc):
    return list(validator_for("0.1").iter_errors(doc))


def test_schema_is_a_valid_2020_12_schema():
    schema = load_schema("0.1")
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    Draft202012Validator.check_schema(schema)


def test_schema_id_is_its_published_address():
    # D59: the schema of spec version X.Y is published at this address.
    assert load_schema("0.1")["$id"] == "https://w3id.org/cldif/schema/0.1"


def test_minimal_document():
    assert errors({"cldif": "0.1"}) == []


def test_full_document():
    doc = {
        "cldif": "0.1",
        "uri": "https://example.org/models/population",
        "metadata": {
            "title": "Population",
            "description": "",
            "version": "3",
            "authors": ["Analyst A"],
            "created": "2026-12-19",
            "modified": "2026-12-19",
            "license": "CC-BY-4.0",
        },
        "includes": [{"path": "shared/n.cldif.json", "hash": "sha256:" + "0" * 64}],
        "nodes": {
            "p": {
                "label": "Population",
                "description": "People",
                "roles": ["stock"],
                "tags": ["core"],
                "sameAs": ["https://www.wikidata.org/wiki/Q2625603"],
                "provenance": {
                    "addedBy": "analyst",
                    "addedOn": "2026-12-19",
                    "reviewedBy": "reviewer",
                    "status": "reviewed",
                },
                "extensions": {"org.example": {"any": [1, 2.5]}},
            }
        },
        "links": {
            "l1": {
                "source": "p",
                "target": "p",
                "polarity": "ambiguous",
                "ambiguity": {"reason": "interaction", "dependsOn": ["p"], "note": "n"},
                "delay": True,
                "delayDetail": {"magnitude": "long", "timeScale": "years"},
                "mechanism": "m",
                "confidence": "high",
                "strength": "weak",
                "evidence": [{"type": "citation", "ref": "r", "note": "n"}],
                "tags": ["core"],
            }
        },
        "loops": {
            "R1": {"links": ["l1"], "label": "Growth", "description": "d", "polarity": "ambiguous"}
        },
        "extensions": {"org.example": {}},
    }
    assert errors(doc) == []


@pytest.mark.parametrize(
    "doc",
    [
        {"cldif": "0.1", "unknown": 1},  # closed core (spec 3.5)
        {"cldif": "0.1", "nodes": {"a": {}}},  # label required
        {"cldif": "0.1", "nodes": {"a": {"label": ""}}},  # non-empty label
        {"cldif": "0.1", "nodes": {"a": {"label": "A", "roles": ["stock", "stock"]}}},
        {"cldif": "0.1", "nodes": {"a": {"label": "A", "tags": ["has space"]}}},
        {"cldif": "0.1", "links": {"l": {"source": "a", "target": "b", "polarity": "plus"}}},
        {"cldif": "0.1", "includes": [{"path": "/abs.json"}]},
        {"cldif": "0.1", "includes": [{}]},  # an include entry needs a path
        {"cldif": "0.1", "metadata": {"created": "19 Dec 2026"}},
        {"cldif": "0.1", "extensions": {"org.example": 1}},  # values are objects
    ],
)
def test_invalid_documents(doc):
    assert errors(doc)


def test_empty_optional_objects_are_accepted():
    """Spec 3.9: {} counts as absent, even where members would be required."""
    doc = {
        "cldif": "0.1",
        "links": {
            "l": {
                "source": "a",
                "target": "b",
                "polarity": "+",
                "ambiguity": {},
                "delayDetail": {},
                "evidence": [],
            }
        },
        "metadata": {},
        "extensions": {},
    }
    assert errors(doc) == []


def test_rules_with_their_own_codes_are_not_in_the_schema():
    """D30, D37: these pass the schema and are caught in the model stage."""
    doc = {
        "cldif": "0.1",
        "nodes": {"a": {"label": "A", "roles": ["exogenus"]}},
        "links": {
            "l": {
                "source": "a",
                "target": "a",
                "polarity": "+",
                "ambiguity": {"reason": "regime-dependent", "dependsOn": ["a"]},
                "delayDetail": {"magnitude": "long"},
            }
        },
        "loops": {"R1": {"links": []}},
        "extensions": {"cldif.fcm": {"w": 1}, "Bad": {}},
    }
    assert errors(doc) == []
