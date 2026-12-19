"""Strict JSON loading for CLDIF files (spec Section 3.1).

Python's ``json`` module is too lenient for CLDIF: it keeps the last of
two repeated keys, accepts ``NaN`` and ``Infinity``, turns ``1e400`` into
infinity, and accepts unpaired surrogate escapes. This module rejects
all of those, with the codes the spec gives.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from typing import NoReturn

from .findings import JSONObject


class LoadError(Exception):
    """A file could not be loaded. ``code`` is the spec's error code."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class _Duplicate(Exception):
    key: str


class _NotIJson(Exception):
    pass


def _pairs_hook(pairs: list[tuple[str, object]]) -> JSONObject:
    out: JSONObject = {}
    for key, value in pairs:
        if key in out:
            raise _Duplicate(key)
        out[key] = value
    return out


def _parse_constant(name: str) -> NoReturn:
    # NaN, Infinity and -Infinity are not JSON (RFC 8259).
    raise ValueError(f"{name} is not valid JSON")


def _parse_float(text: str) -> float:
    value = float(text)
    if math.isinf(value):
        raise _NotIJson(f"number {text} is outside the range of a double")
    return value


def _parse_int(text: str) -> int:
    # The largest double is below 10**309, so an integer with more digits
    # cannot round to a finite double. Checking the length first also
    # avoids int()'s limit on digits (4300 by default), which would
    # otherwise turn a long integer into json.parse-error.
    if len(text.lstrip("-")) > 309:
        raise _NotIJson(f"integer with {len(text)} characters is outside the range of a double")
    value = int(text)
    try:
        float(value)
    except OverflowError:
        raise _NotIJson(f"number {text} is outside the range of a double") from None
    return value


def _has_lone_surrogate(value: object) -> bool:
    """True if any string (or key) holds an unpaired surrogate.

    ``json`` combines valid surrogate pairs into one code point, so any
    surrogate code point left in a string was unpaired.
    """
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            if any(0xD800 <= ord(ch) <= 0xDFFF for ch in item):
                return True
        elif isinstance(item, dict):
            stack.extend(item.keys())
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
    return False


def loads(data: bytes) -> object:
    """Parse the bytes of a CLDIF file.

    Raises ``LoadError`` with code ``json.parse-error``,
    ``json.duplicate-key`` or ``json.not-i-json``.
    """
    if data.startswith(b"\xef\xbb\xbf"):
        raise LoadError("json.parse-error", "file starts with a byte-order mark")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise LoadError("json.parse-error", f"file is not valid UTF-8: {exc}") from None
    try:
        value = json.loads(
            text,
            object_pairs_hook=_pairs_hook,
            parse_constant=_parse_constant,
            parse_float=_parse_float,
            parse_int=_parse_int,
        )
    except _Duplicate as exc:
        raise LoadError("json.duplicate-key", f"repeated key {exc.key!r}") from None
    except _NotIJson as exc:
        raise LoadError("json.not-i-json", str(exc)) from None
    except (ValueError, RecursionError) as exc:
        raise LoadError("json.parse-error", f"not well-formed JSON: {exc}") from None
    if _has_lone_surrogate(value):
        raise LoadError("json.not-i-json", "a string contains an unpaired surrogate")
    return value
