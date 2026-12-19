"""RFC 8785 canonicalization and the storage form (spec 11.2, 11.3)."""

import hashlib
import json
import struct

import pytest

from cldif.jcs import canonicalize, format_number, sha256_id, storage_form


def from_hex(bits: str) -> float:
    return struct.unpack(">d", bytes.fromhex(bits))[0]


@pytest.mark.parametrize(
    "ieee, expected",
    [  # RFC 8785 Appendix B
        ("0000000000000000", "0"),
        ("8000000000000000", "0"),  # minus zero
        ("444b1ae4d6e2ef50", "1e+21"),
        ("4340000000000000", "9007199254740992"),
        ("4430000000000000", "295147905179352830000"),
        ("3eb0c6f7a0b5ed8d", "0.000001"),
        ("44b52d02c7e14af6", "1e+23"),
    ],
)
def test_rfc8785_number_examples(ieee, expected):
    assert format_number(from_hex(ieee)) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (1e30, "1e+30"),
        (4.50, "4.5"),
        (2e-3, "0.002"),
        (1e-7, "1e-7"),
        (100, "100"),
        (100.0, "100"),
        (-1.5, "-1.5"),
        (123.456, "123.456"),
        (1e21 - 65536 * 2, "999999999999999900000"),
        (0.1, "0.1"),
        (2**53 + 1, "9007199254740992"),
    ],
)
def test_ecmascript_number_format(value, expected):
    assert format_number(value) == expected


def test_nan_and_infinity_are_rejected():
    for value in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            format_number(value)


def test_keys_sorted_by_utf16_code_units():
    # RFC 8785 Section 3.2.3: U+1F600 (surrogates D83D DE00) sorts
    # before U+FB33, unlike in code point order.
    value = {"\u20ac": 1, "\r": 2, "\ufb33": 3, "1": 4, "\U0001f600": 5, "\u0080": 6, "\u00f6": 7}
    keys = list(json.loads(canonicalize(value)))
    assert keys == ["\r", "1", "\u0080", "\u00f6", "\u20ac", "\U0001f600", "\ufb33"]


def test_nested_objects_are_sorted_and_arrays_kept():
    assert canonicalize({"b": [3, 1, {"z": 1, "a": 2}], "a": None}) == (
        b'{"a":null,"b":[3,1,{"a":2,"z":1}]}'
    )


def test_string_escapes():
    value = 'a"b\\c/d\n\u000f\u007f\u00e9'
    assert canonicalize(value) == '"a\\"b\\\\c/d\\n\\u000f\u007f\u00e9"'.encode("utf-8")


def test_literals_and_empty_containers():
    assert canonicalize([True, False, None, {}, []]) == b"[true,false,null,{},[]]"


def test_sha256_id():
    value = {"cldif": "0.1"}
    expected = hashlib.sha256(b'{"cldif":"0.1"}').hexdigest()
    assert sha256_id(value) == "sha256:" + expected


def test_storage_form():
    assert storage_form({"b": [1, 2], "a": {}, "c": []}) == (
        '{\n  "a": {},\n  "b": [\n    1,\n    2\n  ],\n  "c": []\n}\n'
    )


def test_storage_and_hash_forms_differ_only_in_whitespace():
    value = {"x": [1.50, "é", {"k": True}], "a": 1e21}
    stored = storage_form(value)
    assert json.loads(stored) == json.loads(canonicalize(value))
    assert canonicalize(json.loads(stored)) == canonicalize(value)


def test_deep_nesting_does_not_hit_the_recursion_limit():
    depth = 5000
    value: object = []
    for _ in range(depth):
        value = [value]
    assert canonicalize(value) == b"[" * (depth + 1) + b"]" * (depth + 1)
    stored = storage_form({"a": value})
    assert stored.startswith('{\n  "a": [\n    [\n') and stored.endswith("]\n}\n")
    assert (
        stored.replace(" ", "").replace("\n", "")
        == '{"a":' + "[" * (depth + 1) + "]" * (depth + 1) + "}"
    )


def test_serialize_can_keep_key_order():
    from cldif.jcs import serialize

    assert serialize({"b": 1, "a": [2]}, "  ", sort_keys=False) == (
        '{\n  "b": 1,\n  "a": [\n    2\n  ]\n}'
    )
