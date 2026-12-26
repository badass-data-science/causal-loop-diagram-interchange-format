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
from collections.abc import Iterator
from functools import cache
from importlib import resources
from typing import Any, cast

from jsonschema import Draft202012Validator, ValidationError, validators
from jsonschema.protocols import Validator

from .findings import JSONObject

SUPPORTED_VERSIONS = ("0.1", "0.2")


def _pattern(
    validator: Validator, patrn: str, instance: Any, schema: JSONObject
) -> Iterator[ValidationError]:
    if validator.is_type(instance, "string") and re.fullmatch(patrn, instance) is None:
        yield ValidationError(f"{instance!r} does not match {patrn!r}")


CldifValidator = validators.extend(  # type: ignore[no-untyped-call]
    Draft202012Validator, {"pattern": _pattern}
)


@cache
def load_schema(version: str) -> JSONObject:
    """The JSON Schema for a spec version, as bundled with the package."""
    name = f"cldif-{version}.schema.json"
    text = resources.files("cldif.schemas").joinpath(name).read_text("utf-8")
    return cast(JSONObject, json.loads(text))


@cache
def validator_for(version: str) -> Validator:
    schema = load_schema(version)
    Draft202012Validator.check_schema(schema)
    return cast(Validator, CldifValidator(schema))


@cache
def model_validator_for(version: str) -> Validator:
    """A validator that accepts model files only (spec 3.4, 14.1).

    In 0.1 every file is a model. From 0.2 a file with ``kind`` is a view,
    so a file that must be a model, such as a fragment, is checked against
    the model part of the schema alone, where ``kind`` is an unknown member.
    """
    schema = load_schema(version)
    if "modelFile" not in schema.get("$defs", {}):
        return validator_for(version)
    model_only = {
        "$schema": schema["$schema"],
        "$ref": "#/$defs/modelFile",
        "$defs": schema["$defs"],
    }
    Draft202012Validator.check_schema(model_only)
    return cast(Validator, CldifValidator(model_only))
