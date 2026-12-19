"""The spec's patterns, with ECMA-262 whole-string semantics (spec 2.4).

Python's ``$`` also matches just before a final newline, so every check
here uses ``re.fullmatch``. The same rule is applied to the JSON
Schema's ``pattern`` keyword in ``cldif.schema``.
"""

from __future__ import annotations

import re

LOCAL_ID = re.compile(r"[A-Za-z][A-Za-z0-9._-]{0,127}")
NAMESPACE = re.compile(r"[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*)+")
EXTENSION_ROLE = re.compile(
    r"[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*)+:[A-Za-z][A-Za-z0-9._-]{0,127}"
)
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")

CORE_ROLES = frozenset({"stock", "exogenous", "goal", "policy"})


def is_reserved_namespace(namespace: str) -> bool:
    """``cldif`` and ``cldif.*`` are reserved (spec 10.2)."""
    return namespace == "cldif" or namespace.startswith("cldif.")


def valid_namespace(key: str) -> bool:
    """An extension key a v0.1 document may use (spec 10.2)."""
    return NAMESPACE.fullmatch(key) is not None and not is_reserved_namespace(key)


def valid_role(role: str) -> bool:
    """A core role, or a permitted extension role (spec 6.3)."""
    if role in CORE_ROLES:
        return True
    if EXTENSION_ROLE.fullmatch(role) is None:
        return False
    namespace = role.split(":", 1)[0]
    return not is_reserved_namespace(namespace)


def whole_match(pattern: str, value: str) -> bool:
    """ECMA-262 semantics for an anchored pattern: match the whole value."""
    return re.fullmatch(pattern, value) is not None
