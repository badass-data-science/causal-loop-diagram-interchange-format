"""Errors and warnings reported by the validator (spec Section 12)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

JSONObject = dict[str, Any]
"""A parsed JSON object."""


@dataclass(frozen=True)
class Finding:
    """One error or warning.

    ``file`` is the normalized path of the file, relative to the root
    directory (spec 12.3). ``pointer`` is an RFC 6901 JSON Pointer, or
    ``None`` where the spec does not require one (parse findings, and
    most schema findings).
    """

    code: str
    file: str
    pointer: str | None
    message: str

    def to_json(self) -> JSONObject:
        return {
            "code": self.code,
            "file": self.file,
            "pointer": self.pointer,
            "message": self.message,
        }


def pointer(*parts: str | int) -> str:
    """Build a JSON Pointer from unescaped reference tokens (RFC 6901)."""
    out = []
    for part in parts:
        token = str(part).replace("~", "~0").replace("/", "~1")
        out.append("/" + token)
    return "".join(out)
