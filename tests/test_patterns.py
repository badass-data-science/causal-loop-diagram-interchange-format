"""The spec's patterns, and whole-string matching (spec 2.4, 3.8)."""

import json
import re

import pytest

from cldif import patterns
from cldif.schema import load_schema, validator_for

from .conftest import SPEC

SCHEMA = load_schema("0.1")
DEFS = SCHEMA["$defs"]


def schema_pattern(*path: str) -> str:
    node = SCHEMA
    for key in path:
        node = node[key]
    return node["pattern"]


def accepts(pattern: str, value: str) -> bool:
    return patterns.whole_match(pattern, value)


@pytest.mark.parametrize(
    "value, ok",
    [
        ("a", True),
        ("market.price", True),
        ("A_b-1.c", True),
        ("a" * 128, True),
        ("a" * 129, False),
        ("1a", False),
        ("", False),
        ("a:b", False),
        ("é", False),
        ("abc\n", False),
    ],
)
def test_local_id(value, ok):
    assert accepts(schema_pattern("$defs", "localId"), value) is ok
    assert (patterns.LOCAL_ID.fullmatch(value) is not None) is ok


@pytest.mark.parametrize(
    "value, ok",
    [
        ("0.1", True),
        ("1.0", True),
        ("10.20", True),
        ("0.01", False),
        ("00.1", False),
        ("1", False),
        ("0.1-beta", False),
        ("0.1\n", False),
    ],
)
def test_version(value, ok):
    assert accepts(schema_pattern("$defs", "version"), value) is ok


@pytest.mark.parametrize(
    "value, ok",
    [
        ("https://example.org/model", True),
        ("urn:x:y", True),
        ("https://e.org/m#x", False),
        ("https://例え.jp/", False),
        ("no-scheme", False),
        ("https://e.org/a b", False),
    ],
)
def test_uri_without_fragment(value, ok):
    assert accepts(schema_pattern("$defs", "uriNoFragment"), value) is ok


def test_same_as_uri_allows_a_fragment():
    assert accepts(schema_pattern("$defs", "uri"), "https://e.org/m#x")


@pytest.mark.parametrize(
    "value, ok",
    [
        ("2026-12-19", True),
        ("2026-02-30", True),  # shape only (spec 3.8)
        ("2026-13-01", False),
        ("2026-1-01", False),
        ("2026-12-19T00:00", False),
        ("2026-12-19\n", False),
    ],
)
def test_date(value, ok):
    assert accepts(schema_pattern("$defs", "date"), value) is ok


@pytest.mark.parametrize(
    "value, ok",
    [
        ("a.cldif.json", True),
        ("shared/a.cldif.json", True),
        ("../x/a.json", True),
        ("./a.json", True),
        ("modèle.json", True),
        ("", False),
        ("/abs.json", False),
        ("a//b.json", False),
        ("a/", False),
        ("C:/x.json", False),
        ("https://e.org/x", False),
        ("notes:v2.json", False),
        ("a\\b.json", False),
        ("a\nb", False),
    ],
)
def test_include_path(value, ok):
    assert accepts(schema_pattern("$defs", "include", "properties", "path"), value) is ok


@pytest.mark.parametrize(
    "value, ok",
    [
        ("sha256:" + "a" * 64, True),
        ("sha256:" + "A" * 64, False),
        ("sha256:" + "a" * 63, False),
        ("sha512:" + "a" * 64, False),
    ],
)
def test_include_hash(value, ok):
    assert accepts(schema_pattern("$defs", "include", "properties", "hash"), value) is ok


@pytest.mark.parametrize(
    "key, ok",
    [
        ("org.example", True),
        ("org.example.risk-2", True),
        ("example", False),
        ("Org.Example", False),
        ("org..example", False),
        ("cldif.fcm", False),
        ("cldif", False),
        ("org.example\n", False),
    ],
)
def test_namespace(key, ok):
    assert patterns.valid_namespace(key) is ok


@pytest.mark.parametrize(
    "role, ok",
    [
        ("stock", True),
        ("exogenous", True),
        ("goal", True),
        ("policy", True),
        ("org.example:symptom", True),
        ("exogenus", False),
        ("Stock", False),
        ("cldif.fcm:weighted", False),
        ("org.example:", False),
        ("example:x", False),
        ("org.example:1x", False),
    ],
)
def test_role(role, ok):
    assert patterns.valid_role(role) is ok


@pytest.mark.parametrize("version", ["0.1", "0.2"])
def test_schema_patterns_match_the_spec(version):
    """Every pattern in spec Section 3.8 appears verbatim in that version's schema."""
    text = SPEC.with_name(f"cldif-{version}.md").read_text("utf-8")
    section = text[text.index("### 3.8") : text.index("### 3.9")]
    spec_patterns = set(re.findall(r"```\n(.*?)\n```", section))
    assert spec_patterns
    schema_text = json.dumps(load_schema(version))
    for pattern in spec_patterns:
        assert json.dumps(pattern)[1:-1] in schema_text, pattern


def test_schema_uses_no_format_keyword():
    assert '"format"' not in json.dumps(SCHEMA)  # spec 3.8, D38


def test_schema_validator_rejects_trailing_newline_in_ids():
    """jsonschema's own pattern check would accept "abc\\n" (D39)."""
    doc = {"cldif": "0.1", "nodes": {"abc\n": {"label": "A"}}}
    assert list(validator_for("0.1").iter_errors(doc))
