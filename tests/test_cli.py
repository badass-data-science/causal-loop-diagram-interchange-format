"""The cldif command."""

import json

from jsonschema import Draft202012Validator

from cldif.cli import main
from cldif.jcs import storage_form

from .conftest import ROOT_NAME, SUITE

M = ROOT_NAME
VALID = {
    "cldif": "0.1",
    "nodes": {"a": {"label": "A"}},
    "links": {"l": {"source": "a", "target": "a", "polarity": "+"}},
}


def test_validate_valid(model, capsys):
    assert main(["validate", str(model({M: VALID}))]) == 0
    out = capsys.readouterr().out
    assert "valid" in out and "internally consistent" in out


def test_validate_invalid(model, capsys):
    root = model(
        {M: {"cldif": "0.1", "links": {"l": {"source": "a", "target": "b", "polarity": "+"}}}}
    )
    assert main(["validate", str(root)]) == 1
    assert "model.dangling-reference" in capsys.readouterr().out


def test_validate_json_matches_the_result_schema(model, capsys):
    assert main(["validate", "--json", str(model({M: VALID}))]) == 0
    result = json.loads(capsys.readouterr().out)
    schema = json.loads((SUITE / "schemas" / "result.schema.json").read_text("utf-8"))
    Draft202012Validator(schema).validate(result)
    assert result["valid"] is True and result["flattened"]["nodes"] == {"a": {"label": "A"}}


def test_missing_file(tmp_path, capsys):
    assert main(["validate", str(tmp_path / "none.cldif.json")]) == 2
    assert "cannot read" in capsys.readouterr().err


def test_flatten_and_hash(model, capsys):
    root = str(model({M: VALID}))
    assert main(["flatten", root]) == 0
    flat = capsys.readouterr().out
    assert flat == storage_form(json.loads(flat))
    assert main(["hash", root]) == 0
    assert capsys.readouterr().out.startswith("sha256:")


def test_flatten_and_hash_refuse_invalid_models(model):
    root = str(model({M: {"cldif": "0.1", "loops": {"R": {"links": []}}}}))
    assert main(["flatten", root]) == 1
    assert main(["hash", root]) == 1


def test_fmt_check_and_rewrite(tmp_path, capsys):
    path = tmp_path / "m.cldif.json"
    path.write_text('{"nodes": {}, "cldif": "0.1"}', encoding="utf-8")
    assert main(["fmt", "--check", str(path)]) == 1
    assert main(["fmt", str(path)]) == 0
    assert path.read_text("utf-8") == '{\n  "cldif": "0.1",\n  "nodes": {}\n}\n'
    assert main(["fmt", "--check", str(path)]) == 0


def test_fmt_reports_unparseable_files(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{", encoding="utf-8")
    assert main(["fmt", str(path)]) == 2


def test_conformance_command(capsys):
    assert main(["conformance", str(SUITE)]) == 0
    assert "cases passed" in capsys.readouterr().out


def test_deeply_nested_extension_data(model, capsys):
    # Python 3.11's json parser stops near 1000 levels (3.12 goes much
    # deeper), so stay below that; test_jcs covers deeper serialization.
    depth = 800
    deep = "[" * depth + "]" * depth
    text = '{"cldif": "0.1", "extensions": {"org.example.a": {"x": ' + deep + "}}}"
    root = model({M: text})
    assert main(["hash", str(root)]) == 0
    assert capsys.readouterr().out.startswith("sha256:")
    assert main(["validate", "--json", str(root)]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True
