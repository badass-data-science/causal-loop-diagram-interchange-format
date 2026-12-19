"""The bundled JSON Schemas, and a validator with ECMA-262 patterns.

``jsonschema`` checks ``pattern`` with ``re.search``, where ``$`` also
matches before a final newline. CLDIF requires whole-string matching
(spec 2.4), so the ``pattern`` keyword is replaced with one that uses
``re.fullmatch``. Every pattern in the CLDIF schema is anchored with
``^`` and ``$``, for which this gives ECMA-262's result.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from importlib import resources

from jsonschema import Draft202012Validator, ValidationError, validators

SUPPORTED_VERSIONS = ("0.1",)


def _pattern(validator, patrn, instance, schema):
    if validator.is_type(instance, "string") and re.fullmatch(patrn, instance) is None:
        yield ValidationError(f"{instance!r} does not match {patrn!r}")


CldifValidator = validators.extend(Draft202012Validator, {"pattern": _pattern})


@lru_cache(maxsize=None)
def load_schema(version: str) -> dict:
    """The JSON Schema for a spec version, as bundled with the package."""
    name = f"cldif-{version}.schema.json"
    text = resources.files("cldif.schemas").joinpath(name).read_text("utf-8")
    return json.loads(text)


@lru_cache(maxsize=None)
def validator_for(version: str) -> CldifValidator:
    schema = load_schema(version)
    Draft202012Validator.check_schema(schema)
    return CldifValidator(schema)
