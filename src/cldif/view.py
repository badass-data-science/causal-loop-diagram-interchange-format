"""View documents (spec 0.2, Section 14; D21, D60, D61, D62).

A view selects part of a valid model and says how to draw it. This
module checks a view against its model (``view.unknown-reference``, the
namespaces of its extensions, and the view warnings) and computes its
**selection**: the selected nodes, the links drawn between them, the
boundary links drawn to ghost nodes, the ghost nodes, and the loops
whose icons are drawn (spec 14.4-14.6).
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass

from . import patterns
from .findings import JSONObject, pointer

# collection -> element ID -> pruned element (the resolved model)
Elements = dict[str, dict[str, JSONObject]]

Report = Callable[[str, str, str], None]  # (code, pointer, message)


@dataclass(frozen=True)
class Selection:
    nodes: frozenset[str]
    links: frozenset[str]
    boundary_links: frozenset[str]
    ghosts: frozenset[str]
    loops: frozenset[str]

    def to_json(self) -> JSONObject:
        return {
            "nodes": sorted(self.nodes),
            "links": sorted(self.links),
            "boundaryLinks": sorted(self.boundary_links),
            "ghosts": sorted(self.ghosts),
            "loops": sorted(self.loops),
        }


def _normalize(value: object, key: str = "") -> object:
    if isinstance(value, dict):
        if key == "extensions":
            return dict(value)  # namespace values are kept as they are
        out = {}
        for k, v in value.items():
            n = _normalize(v, k)
            if n in ({}, []) and k != "style":  # a style rule's style is required
                continue
            out[k] = n
        return out
    if isinstance(value, list):
        return [_normalize(item) for item in value]
    return value


def normalized(view: JSONObject) -> JSONObject:
    """The form a view's identity is computed from (spec 14.12, D63.1):
    empty optional arrays and objects removed at any depth outside
    extension values, and the default ``"boundaryLinks": "hide"``
    removed. Nothing is sorted."""
    out = _normalize(view)
    assert isinstance(out, dict)
    if out.get("boundaryLinks") == "hide":
        del out["boundaryLinks"]
    return out


def _selectors(view: JSONObject) -> Iterator[tuple[tuple[str | int, ...], JSONObject]]:
    """Every selector in the view, with the pointer parts of its location."""
    for member in ("include", "exclude"):
        for i, selector in enumerate(view.get(member, [])):
            yield (member, i), selector
    for i, rule in enumerate(view.get("styles", [])):
        yield ("styles", i, "match"), rule["match"]


def check_references(view: JSONObject, model: Elements, error: Report) -> None:
    """``view.unknown-reference``, wherever the view names an ID (spec 14.4,
    14.7, 14.9; D61.10)."""
    nodes, links, loops = model["nodes"], model["links"], model["loops"]
    for base, selector in _selectors(view):
        for i, element_id in enumerate(selector.get("ids", [])):
            if element_id not in nodes and element_id not in links:
                error(
                    "view.unknown-reference",
                    pointer(*base, "ids", i),
                    f"{element_id!r} is not a node or link of the model",
                )
        for i, loop_id in enumerate(selector.get("loops", [])):
            if loop_id not in loops:
                error(
                    "view.unknown-reference",
                    pointer(*base, "loops", i),
                    f"{loop_id!r} is not a named loop of the model",
                )
    keyed: list[tuple[str, set[str], str]] = [
        ("elementStyles", set(nodes) | set(links), "a node or link"),
        ("positions", set(nodes), "a node"),
        ("loopPositions", set(loops), "a named loop"),
    ]
    for member, known, what in keyed:
        for key in view.get(member, {}):
            if key not in known:
                error(
                    "view.unknown-reference",
                    pointer(member, key),
                    f"{key!r} is not {what} of the model",
                )


def check_namespaces(view: JSONObject, error: Report) -> None:
    """``extension.invalid-namespace`` in a view (spec 10.2): Section 10
    applies to the view's own ``extensions`` and to each style object's
    (spec 14.2, 14.7)."""
    places: list[tuple[tuple[str | int, ...], JSONObject]] = [((), view)]
    for i, rule in enumerate(view.get("styles", [])):
        places.append((("styles", i, "style"), rule["style"]))
    for element_id, style in view.get("elementStyles", {}).items():
        places.append((("elementStyles", element_id), style))
    for base, obj in places:
        for key in obj.get("extensions", {}):
            if not patterns.valid_namespace(key):
                error(
                    "extension.invalid-namespace",
                    pointer(*base, "extensions", key),
                    f"{key!r} is not a valid or permitted extension namespace",
                )


def _match(selector: JSONObject, model: Elements) -> set[str]:
    """The nodes and links one selector matches (spec 14.4)."""
    nodes, links, loops = model["nodes"], model["links"], model["loops"]
    ((kind, values),) = selector.items()
    wanted = set(values)
    if kind == "ids":
        return {v for v in values if v in nodes or v in links}
    if kind == "loops":
        out: set[str] = set()
        for loop_id in values:
            for link_id in loops[loop_id]["links"]:
                link = links[link_id]
                out |= {link_id, link["source"], link["target"]}
        return out
    if kind == "roles":
        return {n for n, node in nodes.items() if wanted & set(node.get("roles", []))}
    if kind == "tags":
        both = {**nodes, **links}
        return {e for e, element in both.items() if wanted & set(element.get("tags", []))}
    assert kind == "idPrefix"
    return {e for e in (*nodes, *links) if any(e.startswith(prefix) for prefix in values)}


def select(view: JSONObject, model: Elements) -> Selection:
    """The view's selection (spec 14.4-14.6). Every ID the view names
    must exist (``check_references``)."""
    nodes, links, loops = model["nodes"], model["links"], model["loops"]
    include = view.get("include", [])
    if include:
        included: set[str] = set().union(*(_match(s, model) for s in include))
    else:
        included = set(nodes) | set(links)
    for element_id in list(included):
        if element_id in links:
            included |= {links[element_id]["source"], links[element_id]["target"]}
    excluded: set[str] = set().union(*(_match(s, model) for s in view.get("exclude", [])))

    selected = {n for n in included if n in nodes} - excluded
    drawn = {
        link_id
        for link_id, link in links.items()
        if link_id not in excluded and link["source"] in selected and link["target"] in selected
    }
    boundary: set[str] = set()
    ghosts: set[str] = set()
    if view.get("boundaryLinks", "hide") == "ghost":
        for link_id, link in links.items():
            ends = {link["source"], link["target"]}
            if link_id in excluded or len(ends) != 2 or len(ends & selected) != 1:
                continue
            (outside,) = ends - selected
            if outside not in excluded:
                boundary.add(link_id)
                ghosts.add(outside)
    icons = {
        loop_id
        for loop_id, loop in loops.items()
        if all(link_id in drawn for link_id in loop["links"])
    }
    return Selection(
        frozenset(selected),
        frozenset(drawn),
        frozenset(boundary),
        frozenset(ghosts),
        frozenset(icons),
    )


def check_warnings(view: JSONObject, model: Elements, sel: Selection, warn: Report) -> None:
    """The view warnings that depend on the selection (spec 14.4, 14.6,
    14.9)."""
    loops = model["loops"]
    if not sel.nodes:
        warn("view.empty", "", "the view selects no node")
    shown = sel.links | sel.boundary_links

    def partial(loop_id: str) -> bool:
        if loop_id in sel.loops:
            return False
        return any(link_id in shown for link_id in loops[loop_id]["links"])

    for base, selector in _selectors(view):
        for i, loop_id in enumerate(selector.get("loops", [])):
            if partial(loop_id):
                warn(
                    "view.partial-loop",
                    pointer(*base, "loops", i),
                    f"loop {loop_id} is only partly in the view, so its icon is omitted",
                )
    for loop_id in view.get("loopPositions", {}):
        if partial(loop_id):
            warn(
                "view.partial-loop",
                pointer("loopPositions", loop_id),
                f"loop {loop_id} is only partly in the view, so its icon is omitted",
            )
        if loop_id not in sel.loops:
            warn(
                "view.unused-position",
                pointer("loopPositions", loop_id),
                f"the icon of loop {loop_id} is not drawn",
            )
    for node_id in view.get("positions", {}):
        if node_id not in sel.nodes and node_id not in sel.ghosts:
            warn(
                "view.unused-position",
                pointer("positions", node_id),
                f"node {node_id} is neither selected nor a ghost",
            )
