"""Removing provenance from a model before sharing it (spec 7.9, D23).

Provenance (``addedBy``, ``addedOn``, ``reviewedBy``, ``status``) may
contain personal data. ``strip_provenance`` removes the ``provenance``
member from every node and link in every file of a valid model.

Removing it changes the files, so it would break the hash pins of
includes that point at them (spec 9.4). The pins are recomputed from the
innermost files outward: a pin covers the file's canonical form, which
holds that file's own (updated) pins, so a file is rewritten only after
every file it includes.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from pathlib import Path

from . import jcs
from .files import DiskSource, normalize
from .findings import JSONObject, pointer
from .jsonload import loads
from .validate import Result, validate

ELEMENTS = ("links", "nodes")  # the collections that may hold provenance (D23)


@dataclass
class Stripped:
    """The outcome of ``strip_provenance``.

    ``result`` is the validation of the original model. If it is valid,
    ``files`` holds every file of the model, by normalized path, as the
    new bytes for a file that changed or ``None`` for one that did not;
    ``removed`` lists the ``provenance`` members found, as (file,
    pointer); and ``repinned`` lists the hash pins that were updated.
    """

    result: Result
    files: dict[str, bytes | None] = field(default_factory=dict)
    removed: list[tuple[str, str]] = field(default_factory=list)
    repinned: list[tuple[str, str]] = field(default_factory=list)

    @property
    def changed(self) -> list[str]:
        return [norm for norm, data in self.files.items() if data is not None]


def strip_provenance(root: str | Path) -> Stripped:
    """Strip provenance from the model whose root file is ``root``.

    Nothing is written; see ``Stripped``. The model must be valid, so
    that every include resolves and there are no cycles.
    """
    root = Path(root)
    out = Stripped(validate(root))
    if not out.result.valid:
        return out

    source = DiskSource(root.parent)
    original: dict[str, JSONObject] = {}
    order: list[str] = []  # every file after the files it includes

    def visit(norm: str, raw: bytes) -> None:
        data = loads(raw)
        assert isinstance(data, dict)
        original[norm] = data
        for entry in data.get("includes", []):
            target = normalize(norm, entry["path"])
            if target not in original:
                visit(target, source.read(target))
        order.append(norm)

    visit(root.name, root.read_bytes())

    stripped: dict[str, JSONObject] = {}
    for norm in order:
        data = copy.deepcopy(original[norm])
        for collection in ELEMENTS:
            for element_id, element in data.get(collection, {}).items():
                if "provenance" in element:
                    del element["provenance"]
                    out.removed.append((norm, pointer(collection, element_id, "provenance")))
        for index, entry in enumerate(data.get("includes", [])):
            if "hash" in entry:
                pin = jcs.sha256_id(stripped[normalize(norm, entry["path"])])
                if pin != entry["hash"]:
                    entry["hash"] = pin
                    out.repinned.append((norm, pointer("includes", index, "hash")))
        stripped[norm] = data
        changed = data != original[norm]
        out.files[norm] = jcs.storage_form(data).encode("utf-8") if changed else None
    return out
