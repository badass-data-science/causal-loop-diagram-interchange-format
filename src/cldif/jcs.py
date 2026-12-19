"""RFC 8785 JSON Canonicalization Scheme, and the storage form.

Hash form (spec 11.2): no whitespace, object members sorted by the
UTF-16 code units of their names, strings and numbers as RFC 8785 writes
them, UTF-8. Storage form (spec 11.3): the same, but with 2-space
indentation, one member or item per line, and a trailing newline.
"""

from __future__ import annotations

import hashlib
import json
import math
from decimal import Decimal


def _sort_key(name: str) -> bytes:
    # Comparing UTF-16BE bytes is the same as comparing UTF-16 code units.
    return name.encode("utf-16-be", "surrogatepass")


def format_number(value: int | float) -> str:
    """Serialize a number as ECMAScript's Number::toString does.

    RFC 8785 Section 3.2.2.3. Integers are first converted to the
    nearest double, as ECMAScript would.
    """
    if isinstance(value, bool):  # pragma: no cover - guarded by callers
        raise TypeError("booleans are not numbers")
    x = float(value)
    if math.isnan(x) or math.isinf(x):
        raise ValueError("NaN and infinity cannot be canonicalized")
    if x == 0:
        return "0"  # also -0
    sign = "-" if x < 0 else ""
    # repr gives the shortest digits that round-trip, as ECMAScript does.
    parts = Decimal(repr(abs(x))).as_tuple()
    digits = "".join(map(str, parts.digits))
    exponent = int(parts.exponent)  # finite, so never 'n', 'N' or 'F'
    while len(digits) > 1 and digits.endswith("0"):
        digits = digits[:-1]
        exponent += 1
    k = len(digits)
    n = exponent + k  # value = 0.digits * 10^n
    if k <= n <= 21:
        body = digits + "0" * (n - k)
    elif 0 < n <= 21:
        body = digits[:n] + "." + digits[n:]
    elif -6 < n <= 0:
        body = "0." + "0" * (-n) + digits
    else:
        e = n - 1
        mantissa = digits if k == 1 else digits[0] + "." + digits[1:]
        body = f"{mantissa}e{'+' if e > 0 else '-'}{abs(e)}"
    return sign + body


def _string(value: str) -> str:
    # json.dumps with ensure_ascii=False escapes exactly what RFC 8785
    # requires: ", \, and control characters (as \b \t \n \f \r or
    # lowercase \u00xx); everything else, including /, is written as is.
    return json.dumps(value, ensure_ascii=False)


def _serialize(value: object, indent: str | None, level: int) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, (int, float)):
        return format_number(value)
    if isinstance(value, str):
        return _string(value)
    if isinstance(value, list):
        if not value:
            return "[]"
        items = [_serialize(v, indent, level + 1) for v in value]
        if indent is None:
            return "[" + ",".join(items) + "]"
        inner = indent * (level + 1)
        return "[\n" + ",\n".join(inner + i for i in items) + "\n" + indent * level + "]"
    if isinstance(value, dict):
        if not value:
            return "{}"
        keys = sorted(value, key=_sort_key)
        if indent is None:
            return (
                "{" + ",".join(f"{_string(k)}:{_serialize(value[k], None, 0)}" for k in keys) + "}"
            )
        inner = indent * (level + 1)
        members = [f"{inner}{_string(k)}: {_serialize(value[k], indent, level + 1)}" for k in keys]
        return "{\n" + ",\n".join(members) + "\n" + indent * level + "}"
    raise TypeError(f"cannot canonicalize {type(value).__name__}")


def canonicalize(value: object) -> bytes:
    """RFC 8785 canonical bytes (UTF-8, no BOM, no trailing newline)."""
    return _serialize(value, None, 0).encode("utf-8")


def sha256_id(value: object) -> str:
    """``sha256:`` followed by the lowercase hex SHA-256 of the canonical form."""
    return "sha256:" + hashlib.sha256(canonicalize(value)).hexdigest()


def storage_form(value: object) -> str:
    """The storage form of spec 11.3, as text (LF line endings)."""
    return _serialize(value, "  ", 0) + "\n"
