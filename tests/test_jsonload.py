"""Strict JSON loading (spec 3.1)."""

import pytest

from cldif.jsonload import MAX_DEPTH, LoadError, depth, loads


def code_of(data: bytes) -> str:
    with pytest.raises(LoadError) as info:
        loads(data)
    return info.value.code


def test_plain_object():
    assert loads(b'{"cldif": "0.1", "n": 1.5}') == {"cldif": "0.1", "n": 1.5}


@pytest.mark.parametrize(
    "data",
    [
        b'{"cldif": "0.1",}',  # trailing comma
        b"\xef\xbb\xbf{}",  # byte-order mark
        b'{"a": "\xff"}',  # not UTF-8
        b'{"a": NaN}',  # not JSON
        b'{"a": Infinity}',
        b'{"a": -Infinity}',
        b"",
    ],
)
def test_parse_errors(data):
    assert code_of(data) == "json.parse-error"


def test_duplicate_key_at_top_level():
    assert code_of(b'{"a": 1, "a": 2}') == "json.duplicate-key"


def test_duplicate_key_nested():
    assert code_of(b'{"nodes": {"x": {}, "x": {}}}') == "json.duplicate-key"


@pytest.mark.parametrize(
    "data",
    [
        b'{"w": 1e400}',
        b'{"w": -1e400}',
        b'{"w": 1' + b"0" * 400 + b"}",  # integer too large for a double
        b'{"w": 1' + b"0" * 5000 + b"}",  # past int()'s default digit limit
        b'{"w": -1' + b"0" * 5000 + b"}",
        b'{"w": 1.7976931348623159e308}',  # just past the largest double
        b'{"s": "\\ud800"}',  # unpaired high surrogate
        b'{"s": "x\\udc00y"}',  # unpaired low surrogate
        b'{"\\ud800": 1}',  # in a key
    ],
)
def test_not_i_json(data):
    assert code_of(data) == "json.not-i-json"


def test_numbers_that_round_to_a_double_are_allowed():
    # 0.1 is not exactly representable but rounds to a finite double;
    # 1e-400 underflows to zero (spec 3.1, D36).
    assert loads(b'{"a": 0.1, "b": 1e-400, "c": 9007199254740993}') == {
        "a": 0.1,
        "b": 0.0,
        "c": 9007199254740993,
    }


def test_numbers_at_the_edge_of_the_double_range():
    # Rounds down to the largest double, so it is finite (spec 3.1).
    assert loads(b'{"w": 1.7976931348623158e308}') == {"w": 1.7976931348623157e308}
    # The largest double written as an integer: 309 digits.
    assert loads(b'{"w": ' + str(int(1.7976931348623157e308)).encode() + b"}")


def test_paired_surrogates_are_fine():
    assert loads(b'{"s": "\\ud83d\\ude00"}') == {"s": "\U0001f600"}


def nested(levels: int) -> bytes:
    return ("[" * levels + "]" * levels).encode()


def test_depth_is_counted_from_the_top_level_value():
    assert depth("{}") == 1
    assert depth('{"a": [{}]}') == 3
    assert depth('"[[[{{{"') == 0
    assert depth('{"a": "\\"[[", "b": "\\\\"}') == 1


def test_nesting_up_to_the_limit_is_allowed():
    assert MAX_DEPTH == 64
    loads(nested(64))
    loads(b'["[[[[' + b"[" * 100 + b'", ' + nested(63) + b"]")


@pytest.mark.parametrize("levels", [65, 1000, 100_000])
def test_deeper_nesting_is_too_deep(levels):
    assert code_of(nested(levels)) == "json.too-deep"


def test_too_deep_is_found_even_in_malformed_text():
    # Either code is allowed for a file with both faults (spec 3.1 item 5).
    assert code_of(b"[" * 65) == "json.too-deep"
