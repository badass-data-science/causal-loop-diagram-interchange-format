"""The CLDIF validator, for 0.1 and the 0.2 working draft (spec Sections
3-14).

Validation runs in four stages (spec 12.1): ``parse``, ``schema``,
``include`` and ``model``. Each file is parsed and checked against the
schema before its includes are followed; model checks run only if every
file passed the earlier stages. Warnings never affect validity.

A root file with a ``kind`` member is a view (spec 14): its model is
validated first, from the file the view names, and the view is checked
against it only if the model is valid.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from . import jcs, patterns
from . import view as views
from .files import DiskSource, NotFound, OutsideRoot, Unreadable, normalize
from .findings import Finding, JSONObject, pointer
from .jsonload import LoadError, loads
from .schema import SUPPORTED_VERSIONS, model_validator_for, validator_for

COLLECTIONS = ("links", "loops", "nodes")  # sorted by name (spec 9.5)
ROOT_ONLY = ("uri", "metadata", "extensions")

# collection -> element ID -> (defining file, pruned element)
Model = dict[str, dict[str, tuple[str, JSONObject]]]


@dataclass
class Result:
    """The outcome of validating one model or view (the result protocol)."""

    errors: list[Finding] = field(default_factory=list)
    warnings: list[Finding] = field(default_factory=list)
    flattened: JSONObject | None = None
    view: JSONObject | None = None
    """The view, when the root file is a view (spec 14)."""
    selection: views.Selection | None = None
    """What a valid view draws (spec 14.4-14.6)."""

    @property
    def valid(self) -> bool:
        return not self.errors

    @property
    def hash(self) -> str | None:
        """The root's identity if it is valid, or None: a model's (spec 11.2)
        or a view's (spec 14.12)."""
        if self.view is not None:
            return jcs.sha256_id(views.normalized(self.view)) if self.valid else None
        return None if self.flattened is None else jcs.sha256_id(self.flattened)

    def to_json(self) -> JSONObject:
        out: JSONObject = {
            "valid": self.valid,
            "errors": [f.to_json() for f in self.errors],
            "warnings": [f.to_json() for f in self.warnings],
            "flattened": self.flattened,
            "hash": self.hash,
        }
        if self.view is not None:
            out["selection"] = None if self.selection is None else self.selection.to_json()
        return out


# -- empty means absent (spec 3.9) -------------------------------------------


def _is_empty(value: object) -> bool:
    return value == {} or value == []


def _prune(obj: JSONObject, keep: frozenset[str] = frozenset()) -> JSONObject:
    """Drop optional core members whose value is an empty array or object.

    Recurses into nested core objects, but never into the value under an
    extension namespace. Members named in ``keep`` are required and kept.
    """
    out = {}
    for key, value in obj.items():
        if key == "extensions" and isinstance(value, dict):
            pruned: object = dict(value)
        elif isinstance(value, dict):
            pruned = _prune(value)
        else:
            pruned = value
        if _is_empty(pruned) and key not in keep:
            continue
        out[key] = pruned
    return out


def _prune_element(collection: str, element: JSONObject) -> JSONObject:
    return _prune(element, frozenset({"links"}) if collection == "loops" else frozenset())


def _drop_defaults(link: JSONObject) -> JSONObject:
    """Remove ``"delay": false``, the only core default (spec 11.1)."""
    if link.get("delay") is False:
        link = {k: v for k, v in link.items() if k != "delay"}
    return link


# Arrays whose order means nothing; flattening sorts them (spec 11.1, D51).
ORDER_FREE = frozenset({"roles", "tags", "sameAs", "dependsOn", "moderatedBy"})


def _utf16(text: str) -> bytes:
    """A sort key that orders strings by UTF-16 code units, as RFC 8785 does."""
    return text.encode("utf-16-be", "surrogatepass")


def _normalize_element(collection: str, element: JSONObject) -> JSONObject:
    """Sort order-free arrays and drop what means the same as absence (D51)."""
    out: JSONObject = {}
    for key, value in element.items():
        if key in ORDER_FREE and isinstance(value, list):
            value = sorted(value, key=_utf16)
        elif key == "ambiguity" and isinstance(value, dict) and "dependsOn" in value:
            value = {**value, "dependsOn": sorted(value["dependsOn"], key=_utf16)}
        out[key] = value
    if collection == "links":
        out = _drop_defaults(out)
    if collection == "loops" and out.get("polarity") == "unknown":
        del out["polarity"]
    return out


# -- the run -----------------------------------------------------------------


class _Run:
    def __init__(self, source: DiskSource, root_name: str, supported: tuple[str, ...]):
        self.source = source
        self.root_name = root_name
        self.supported = supported
        self.result = Result()
        self.loaded: dict[str, JSONObject | None] = {}
        self.order: list[str] = []
        self.root_version: str | None = None
        self.reported_cycles: set[frozenset[str]] = set()
        self.model: Model = {}

    def error(self, code: str, file: str, ptr: str | None, message: str) -> None:
        self.result.errors.append(Finding(code, file, ptr, message))

    def warn(self, code: str, file: str, ptr: str | None, message: str) -> None:
        self.result.warnings.append(Finding(code, file, ptr, message))

    # parse and schema stages, for one file
    def load(
        self,
        norm: str,
        data: bytes,
        *,
        fragment: bool = False,
        named_by: tuple[str, str] | None = None,
    ) -> JSONObject | None:
        """Parse a file and check it against its version's schema.

        A fragment must be a model file (spec 14.1). ``named_by`` is the
        view file and pointer of a view's model path: the file it names
        must not have a ``kind`` member (spec 14.3, D62).
        """
        try:
            value = loads(data)
        except LoadError as exc:
            self.error(exc.code, norm, None, exc.message)
            return None
        if not isinstance(value, dict):
            self.error("schema.invalid", norm, "", "a CLDIF file must be a JSON object")
            return None
        version = value.get("cldif")
        if not isinstance(version, str) or patterns.VERSION.fullmatch(version) is None:
            self.error(
                "schema.invalid",
                norm,
                "/cldif",
                'the cldif member must be a version string such as "0.1"',
            )
            return None
        if version not in self.supported:
            self.error(
                "version.unsupported",
                norm,
                "/cldif",
                f"spec version {version} is not supported by this validator",
            )
            return None
        if named_by is not None and "kind" in value:
            self.error(
                "view.model-not-a-model",
                named_by[0],
                named_by[1],
                f"{norm} is not a model: it has a kind member",
            )
            return None
        check = model_validator_for(version) if fragment else validator_for(version)
        failures = sorted(
            check.iter_errors(value),
            key=lambda e: (pointer(*e.absolute_path), e.message),
        )
        if failures:
            for failure in failures:
                self.error("schema.invalid", norm, pointer(*failure.absolute_path), failure.message)
            return None
        return value

    # include stage
    def visit(self, norm: str, data: JSONObject, stack: list[tuple[str, int]]) -> None:
        self.order.append(norm)
        is_root = not stack
        if is_root:
            self.root_version = data["cldif"]
        else:
            self._check_fragment(norm, data)
        for index, entry in enumerate(data.get("includes", [])):
            self._follow(norm, index, entry, stack)

    def _check_fragment(self, norm: str, data: JSONObject) -> None:
        for member in ROOT_ONLY:
            if member in data and not _is_empty(data[member]):
                self.error(
                    "include.document-member-in-fragment",
                    norm,
                    pointer(member),
                    f"{member} may appear only in the root file",
                )
        if not _versions_agree(self.root_version, data["cldif"]):
            self.error(
                "include.version-mismatch",
                norm,
                "/cldif",
                f"spec version {data['cldif']} does not agree with the root's {self.root_version}",
            )

    def _follow(
        self, norm: str, index: int, entry: JSONObject, stack: list[tuple[str, int]]
    ) -> None:
        at = pointer("includes", index)
        try:
            target = normalize(norm, entry["path"])
        except OutsideRoot:
            self.error(
                "include.outside-root", norm, at, f"{entry['path']} leaves the root directory"
            )
            return
        chain = [f for f, _ in stack] + [norm]
        if target in chain:
            self._report_cycle(chain[chain.index(target) :], dict(stack) | {norm: index})
            return
        if target in self.loaded:
            data = self.loaded[target]
            newly = False
        else:
            try:
                raw = self.source.read(target)
            except OutsideRoot:
                self.error(
                    "include.outside-root",
                    norm,
                    at,
                    f"{entry['path']} leads outside the root directory",
                )
                return
            except NotFound:
                self.error("include.not-found", norm, at, f"no file is named exactly {target}")
                return
            except Unreadable:
                self.error("include.unreadable", norm, at, f"{target} exists but cannot be read")
                return
            data = self.load(target, raw, fragment=True)
            self.loaded[target] = data
            newly = True
        if data is not None and "hash" in entry and jcs.sha256_id(data) != entry["hash"]:
            self.error(
                "include.hash-mismatch",
                norm,
                pointer("includes", index, "hash"),
                f"{target} does not match its pinned hash",
            )
        if newly and data is not None:
            self.visit(target, data, [*stack, (norm, index)])

    def _report_cycle(self, cycle: list[str], edges: dict[str, int]) -> None:
        key = frozenset(cycle)
        if key in self.reported_cycles:
            return
        self.reported_cycles.add(key)
        first = min(cycle)
        self.error(
            "include.cycle",
            first,
            pointer("includes", edges[first]),
            "includes form a cycle: " + " -> ".join([*cycle, cycle[0]]),
        )

    # model stage
    def check_model(self) -> None:
        defs: dict[str, list[tuple[str, str]]] = {}
        # The model stage runs only when every file loaded, so none is None.
        files: dict[str, JSONObject] = {}
        for norm in self.order:
            data = self.loaded[norm]
            assert data is not None
            files[norm] = data
        for norm, data in files.items():
            for collection in COLLECTIONS:
                for element_id in data.get(collection, {}):
                    defs.setdefault(element_id, []).append((norm, collection))
        model: Model = {c: {} for c in COLLECTIONS}
        for element_id, places in sorted(defs.items()):
            places.sort()
            for norm, collection in places[1:]:
                self.error(
                    "model.duplicate-id",
                    norm,
                    pointer(collection, element_id),
                    f"{element_id} is also defined in {places[0][0]} ({places[0][1]})",
                )
            # Each collection keeps its first definition, so a node is not
            # lost because a link shares its ID (that would add spurious
            # dangling references to the one real fault).
            for norm, collection in places:
                if element_id not in model[collection]:
                    element = _prune_element(collection, files[norm][collection][element_id])
                    model[collection][element_id] = (norm, element)

        self.model = model
        root = files[self.root_name]
        self._check_extensions(self.root_name, (), _prune(root).get("extensions", {}))
        self._check_nodes(model)
        self._check_links(model)
        self._check_loops(model)
        if self.result.valid:
            self.result.flattened = _flatten(root, model)

    def _check_extensions(self, norm: str, base: tuple[str, ...], extensions: JSONObject) -> None:
        for key in extensions:
            if not patterns.valid_namespace(key):
                self.error(
                    "extension.invalid-namespace",
                    norm,
                    pointer(*base, "extensions", key),
                    f"{key!r} is not a valid or permitted extension namespace",
                )

    def _check_nodes(self, model: Model) -> None:
        nodes, links = model["nodes"], model["links"]
        targets = {link["target"] for _, link in links.values()}
        seen_labels: dict[str, str] = {}
        for node_id in sorted(nodes):
            norm, node = nodes[node_id]
            at = pointer("nodes", node_id)
            for i, role in enumerate(node.get("roles", [])):
                if not patterns.valid_role(role):
                    self.error(
                        "node.invalid-role",
                        norm,
                        pointer("nodes", node_id, "roles", i),
                        f"{role!r} is not a core role or a permitted extension role",
                    )
            label = node["label"]
            if label in seen_labels:
                self.warn(
                    "node.duplicate-label",
                    norm,
                    at,
                    f"label {label!r} is also used by node {seen_labels[label]}",
                )
            else:
                seen_labels[label] = node_id
            if "exogenous" in node.get("roles", []) and node_id in targets:
                self.warn(
                    "node.exogenous-has-inputs",
                    norm,
                    at,
                    f"{node_id} is exogenous but is the target of a link",
                )
            self._check_extensions(norm, ("nodes", node_id), node.get("extensions", {}))

    def _check_links(self, model: Model) -> None:
        nodes = model["nodes"]
        for link_id in sorted(model["links"]):
            norm, link = model["links"][link_id]
            at = pointer("links", link_id)
            for end in ("source", "target"):
                if link[end] not in nodes:
                    self.error(
                        "link.unknown-endpoint",
                        norm,
                        pointer("links", link_id, end),
                        f"{end} {link[end]!r} is not a node",
                    )
            ambiguity = link.get("ambiguity")
            if ambiguity is not None:
                if link["polarity"] != "ambiguous":
                    self.error(
                        "link.ambiguity-without-ambiguous",
                        norm,
                        at,
                        'an ambiguity object needs polarity "ambiguous"',
                    )
                depends = ambiguity.get("dependsOn")
                if depends is not None:
                    if ambiguity["reason"] != "interaction":
                        self.error(
                            "link.depends-on-without-interaction",
                            norm,
                            pointer("links", link_id, "ambiguity", "dependsOn"),
                            'dependsOn is allowed only with reason "interaction"',
                        )
                    for i, node_id in enumerate(depends):
                        if node_id not in nodes:
                            self.error(
                                "link.depends-on-unknown-node",
                                norm,
                                pointer("links", link_id, "ambiguity", "dependsOn", i),
                                f"{node_id!r} is not a node",
                            )
                if ambiguity["reason"] == "opposing-mechanisms":
                    self.warn(
                        "link.opposing-mechanisms-unsplit",
                        norm,
                        at,
                        "consider splitting this link into one link per mechanism",
                    )
            for i, node_id in enumerate(link.get("moderatedBy", [])):
                if node_id not in nodes:
                    self.error(
                        "link.moderated-by-unknown-node",
                        norm,
                        pointer("links", link_id, "moderatedBy", i),
                        f"{node_id!r} is not a node",
                    )
            if "delayDetail" in link and link.get("delay") is not True:
                self.error(
                    "link.delay-detail-without-delay", norm, at, 'delayDetail needs "delay": true'
                )
            self._check_extensions(norm, ("links", link_id), link.get("extensions", {}))

    def _check_loops(self, model: Model) -> None:
        links = model["links"]
        good: dict[str, frozenset[str]] = {}
        for loop_id in sorted(model["loops"]):
            norm, loop = model["loops"][loop_id]
            at = pointer("loops", loop_id)
            self._check_extensions(norm, ("loops", loop_id), loop.get("extensions", {}))
            members = loop["links"]
            if not members:
                self.error("loop.empty", norm, at, "a named loop must list at least one link")
                continue
            unknown = [i for i, link_id in enumerate(members) if link_id not in links]
            for i in unknown:
                self.error(
                    "loop.unknown-link",
                    norm,
                    pointer("loops", loop_id, "links", i),
                    f"{members[i]!r} is not a link",
                )
            if unknown:
                continue
            chain = [links[link_id][1] for link_id in members]
            closed = all(
                chain[i]["target"] == chain[(i + 1) % len(chain)]["source"]
                for i in range(len(chain))
            )
            if not closed:
                self.error(
                    "loop.not-closed",
                    norm,
                    at,
                    "the links do not join end to end into a closed cycle",
                )
                continue
            sources = [link["source"] for link in chain]
            if len(set(sources)) != len(sources):
                self.error("loop.not-elementary", norm, at, "the loop visits a node more than once")
                continue
            good[loop_id] = frozenset(members)
            self._check_loop_polarity(norm, at, loop, chain)
        first_with: dict[frozenset[str], str] = {}
        for loop_id in sorted(good):
            cycle = good[loop_id]
            if cycle in first_with:
                norm, _ = model["loops"][loop_id]
                self.warn(
                    "loop.duplicate-cycle",
                    norm,
                    pointer("loops", loop_id),
                    f"describes the same cycle as loop {first_with[cycle]}",
                )
            else:
                first_with[cycle] = loop_id

    def _check_loop_polarity(
        self, norm: str, at: str, loop: JSONObject, chain: list[JSONObject]
    ) -> None:
        derived = derive_polarity([link["polarity"] for link in chain])
        asserted = loop.get("polarity")
        definite = derived in ("reinforcing", "balancing")
        if asserted in ("reinforcing", "balancing"):
            if definite and derived != asserted:
                self.error(
                    "loop.polarity-mismatch",
                    norm,
                    at,
                    f"asserted {asserted}, but the links make it {derived}",
                )
            elif not definite:
                self.warn(
                    "loop.polarity-unverifiable",
                    norm,
                    at,
                    f"asserted {asserted}, but the links make it {derived}",
                )
        elif asserted == "ambiguous":
            if definite:
                self.error(
                    "loop.polarity-mismatch",
                    norm,
                    at,
                    f"asserted ambiguous, but the links make it {derived}",
                )
            elif derived == "unknown":
                self.warn(
                    "loop.polarity-unverifiable",
                    norm,
                    at,
                    "asserted ambiguous, but the links make it unknown",
                )


def derive_polarity(link_polarities: list[str]) -> str:
    """The derived polarity of a loop from its links' polarities (spec 8.5)."""
    if "unknown" in link_polarities:
        return "unknown"
    if "ambiguous" in link_polarities:
        return "ambiguous"
    negatives = link_polarities.count("-")
    return "reinforcing" if negatives % 2 == 0 else "balancing"


def _versions_agree(root: str | None, other: str) -> bool:
    """Spec 9.6: same major and minor below 1.0, same major from 1.0."""
    if root is None:  # pragma: no cover - the root is always visited first
        return True
    root_major, root_minor = root.split(".")
    major, minor = other.split(".")
    if root_major == "0" or major == "0":
        return (root_major, root_minor) == (major, minor)
    return root_major == major


def _flatten(root: JSONObject, model: Model) -> JSONObject:
    """The flattened model (spec 11.1)."""
    out: JSONObject = {"cldif": root["cldif"]}
    pruned_root = _prune(root)
    for member in ROOT_ONLY:
        if member in pruned_root:
            out[member] = pruned_root[member]
    for collection in COLLECTIONS:
        elements = {}
        for element_id, (_, element) in model[collection].items():
            elements[element_id] = _normalize_element(collection, element)
        if elements:
            out[collection] = elements
    return out


def _sort_findings(findings: list[Finding]) -> list[Finding]:
    return sorted(findings, key=lambda f: (f.file, f.pointer or "", f.code, f.message))


def validate(root: str | Path, supported: tuple[str, ...] = SUPPORTED_VERSIONS) -> Result:
    """Validate the model whose root file is ``root``.

    ``supported`` is the set of spec versions accepted; it exists so that
    tests can exercise version agreement, and should normally be left as is.
    """
    root = Path(root)
    run = _Run(DiskSource(root.parent), root.name, supported)
    try:
        raw = root.read_bytes()
    except OSError as exc:
        raise FileNotFoundError(f"cannot read root file {root}: {exc}") from exc
    data = run.load(root.name, raw)
    if data is not None and "kind" in data:
        _validate_view(run, root.name, data)
    else:
        run.loaded[root.name] = data
        if data is not None:
            run.visit(root.name, data, [])
        if run.result.valid:
            run.check_model()
    run.result.errors = _sort_findings(run.result.errors)
    run.result.warnings = _sort_findings(run.result.warnings)
    return run.result


def _validate_view(run: _Run, view_norm: str, view: JSONObject) -> None:
    """Validate a view's model, then the view against it (spec 14)."""
    run.result.view = view
    at = pointer("model", "path")
    path = view["model"]["path"]
    try:
        target = normalize(view_norm, path)
        raw = run.source.read(target)
    except OutsideRoot:
        run.error("include.outside-root", view_norm, at, f"{path} leaves the root directory")
        return
    except NotFound:
        run.error("include.not-found", view_norm, at, f"no file is named exactly {path}")
        return
    except Unreadable:
        run.error("include.unreadable", view_norm, at, f"{path} exists but cannot be read")
        return
    data = run.load(target, raw, named_by=(view_norm, at))
    run.loaded[target] = data
    if data is None:
        return
    run.root_name = target
    run.visit(target, data, [])
    if not run.result.valid:
        return
    run.check_model()
    flattened, run.result.flattened = run.result.flattened, None
    if flattened is None:  # the model is not valid
        return
    pin = view["model"].get("hash")
    if pin is not None and pin != jcs.sha256_id(flattened):
        run.warn(
            "view.model-changed",
            view_norm,
            pointer("model", "hash"),
            "the model's identity no longer matches the pinned hash",
        )
    model = {c: {k: element for k, (_, element) in run.model[c].items()} for c in COLLECTIONS}

    def report(code: str, ptr: str, message: str) -> None:
        run.error(code, view_norm, ptr, message)

    views.check_references(view, model, report)
    views.check_namespaces(view, report)
    if not run.result.valid:
        return
    selection = views.select(view, model)
    views.check_warnings(
        view, model, selection, lambda code, ptr, msg: run.warn(code, view_norm, ptr, msg)
    )
    run.result.selection = selection


def flatten(root: str | Path) -> JSONObject:
    """Flatten a valid model; raises ``ValueError`` if it is not valid or
    is a view, which has no flattened form."""
    result = validate(root)
    if result.view is not None:
        raise ValueError("a view has no flattened form")
    if not result.valid:
        raise ValueError("the model is not valid")
    assert result.flattened is not None
    return result.flattened


def model_hash(root: str | Path) -> str:
    """The identity of a valid model: ``sha256:`` and hex (spec 11.2)."""
    return jcs.sha256_id(flatten(root))
