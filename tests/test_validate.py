"""The validator's stages, model checks and flattening (spec 3-12)."""

import importlib
import os
import sys

import pytest

from cldif import derive_polarity, flatten, model_hash, validate
from cldif.jcs import sha256_id
from cldif.schema import validator_for

from .conftest import ROOT_NAME, codes, nodes

validate_module = importlib.import_module("cldif.validate")

M = ROOT_NAME
V = "0.1"


def doc(**members):
    return {"cldif": V, **members}


def link(source, target, polarity="+", **extra):
    return {"source": source, "target": target, "polarity": polarity, **extra}


# -- parse and schema stages -------------------------------------------------


def test_minimal_model_is_valid(model):
    result = validate(model({M: doc()}))
    assert result.valid and result.errors == [] and result.warnings == []
    assert result.flattened == {"cldif": V}


@pytest.mark.parametrize(
    "content, expected",
    [
        ("[]", ("schema.invalid", M, "")),
        ('{"nodes": {}}', ("schema.invalid", M, "/cldif")),
        ('{"cldif": 0.1}', ("schema.invalid", M, "/cldif")),
        ('{"cldif": "0.01"}', ("schema.invalid", M, "/cldif")),
        ('{"cldif": "9.0"}', ("version.unsupported", M, "/cldif")),
    ],
)
def test_version_bootstrap(model, content, expected):
    assert codes(validate(model({M: content})).errors) == [expected]


def test_schema_errors_have_pointers_and_stop_validation(model):
    result = validate(model({M: doc(nodes={"a": {"label": ""}}, links={"l": link("a", "ghost")})}))
    assert codes(result.errors) == [("schema.invalid", M, "/nodes/a/label")]


def test_parse_error_in_a_fragment_is_reported_there(model):
    root = model({M: doc(includes=[{"path": "bad.cldif.json"}]), "bad.cldif.json": "{"})
    assert codes(validate(root).errors) == [("json.parse-error", "bad.cldif.json", None)]


def test_includes_of_a_file_failing_the_schema_are_not_followed(model):
    root = model(
        {
            M: doc(includes=[{"path": "a.cldif.json"}]),
            "a.cldif.json": doc(includes=[{"path": "missing.cldif.json"}], bogus=1),
        }
    )
    assert [c for c, _, _ in codes(validate(root).errors)] == ["schema.invalid"]


def test_missing_root_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        validate(tmp_path / "nope.cldif.json")


# -- include stage -----------------------------------------------------------


def test_cycle_of_three_is_located_at_the_first_path(model):
    root = model(
        {
            M: doc(includes=[{"path": "c.cldif.json"}]),
            "c.cldif.json": doc(includes=[{"path": "a.cldif.json"}]),
            "a.cldif.json": doc(includes=[{"path": "x.cldif.json"}, {"path": "b.cldif.json"}]),
            "x.cldif.json": doc(),
            "b.cldif.json": doc(includes=[{"path": "c.cldif.json"}]),
        }
    )
    assert codes(validate(root).errors) == [("include.cycle", "a.cldif.json", "/includes/1")]


def test_file_including_itself(model):
    root = model(
        {
            M: doc(includes=[{"path": "a.cldif.json"}]),
            "a.cldif.json": doc(includes=[{"path": "a.cldif.json"}]),
        }
    )
    assert codes(validate(root).errors) == [("include.cycle", "a.cldif.json", "/includes/0")]


def test_root_including_itself(model):
    root = model({M: doc(includes=[{"path": M}])})
    assert codes(validate(root).errors) == [("include.cycle", M, "/includes/0")]


def test_valid_hash_pin(model):
    fragment = doc(nodes=nodes("a"))
    root = model(
        {
            M: doc(includes=[{"path": "n.cldif.json", "hash": sha256_id(fragment)}]),
            "n.cldif.json": fragment,
        }
    )
    assert validate(root).valid


def test_reformatting_a_pinned_file_keeps_the_pin(model, tmp_path):
    fragment = doc(nodes=nodes("a"))
    root = model(
        {
            M: doc(includes=[{"path": "n.cldif.json", "hash": sha256_id(fragment)}]),
            "n.cldif.json": '{  "nodes": {"a": {"label": "A"}},\n\n "cldif": "0.1" }',
        }
    )
    assert validate(root).valid


@pytest.mark.parametrize(
    "member, value",
    [("uri", "https://e.org/m"), ("metadata", {"title": "T"}), ("extensions", {"org.example": {}})],
)
def test_document_members_in_a_fragment(model, member, value):
    root = model(
        {M: doc(includes=[{"path": "f.cldif.json"}]), "f.cldif.json": doc(**{member: value})}
    )
    assert codes(validate(root).errors) == [
        ("include.document-member-in-fragment", "f.cldif.json", "/" + member)
    ]


def test_empty_document_members_in_a_fragment_are_absent(model):
    root = model(
        {
            M: doc(includes=[{"path": "f.cldif.json"}]),
            "f.cldif.json": doc(metadata={}, extensions={}),
        }
    )
    assert validate(root).valid


def test_case_mismatch_is_not_found(model):
    root = model({M: doc(includes=[{"path": "nodes.cldif.json"}]), "Nodes.cldif.json": doc()})
    assert codes(validate(root).errors) == [("include.not-found", M, "/includes/0")]


_NO_PERMISSIONS = sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0)


@pytest.mark.skipif(_NO_PERMISSIONS, reason="needs POSIX permissions and a non-root user")
def test_unreadable_file_is_not_reported_as_missing(model):
    """D54: a file that exists but cannot be read gets its own code."""
    root = model({M: doc(includes=[{"path": "f.cldif.json"}]), "f.cldif.json": doc()})
    target = root.parent / "f.cldif.json"
    target.chmod(0)
    try:
        assert codes(validate(root).errors) == [("include.unreadable", M, "/includes/0")]
    finally:
        target.chmod(0o644)


@pytest.mark.skipif(_NO_PERMISSIONS, reason="needs POSIX permissions and a non-root user")
def test_unlistable_directory_is_unreadable(model):
    root = model({M: doc(includes=[{"path": "d/f.cldif.json"}]), "d/f.cldif.json": doc()})
    directory = root.parent / "d"
    directory.chmod(0)
    try:
        assert codes(validate(root).errors) == [("include.unreadable", M, "/includes/0")]
    finally:
        directory.chmod(0o755)


def test_moderated_by_keeps_the_sign_and_names_nodes(model):
    """D50: moderatedBy works with any polarity and must name nodes."""
    links = {
        "l1": {"source": "a", "target": "b", "polarity": "+", "moderatedBy": ["c"]},
        "l2": {"source": "b", "target": "a", "polarity": "+"},
    }
    loops = {"R1": {"links": ["l1", "l2"], "polarity": "reinforcing"}}
    good = validate(model({M: doc(nodes=nodes("a", "b", "c"), links=links, loops=loops)}))
    assert good.valid and good.warnings == []
    links["l1"]["moderatedBy"] = ["c", "x"]
    bad = validate(model({M: doc(nodes=nodes("a", "b", "c"), links=links)}))
    assert codes(bad.errors) == [("link.moderated-by-unknown-node", M, "/links/l1/moderatedBy/1")]


def test_flattening_sorts_order_free_arrays_by_utf16(model):
    """D51: sorted by code units, so upper case before lower; authors keep order."""
    n = {"a": {"label": "A", "tags": ["b", "a", "B", "a-1"]}}
    flat = flatten(model({M: doc(nodes=n, metadata={"authors": ["Zed", "Abe"]})}))
    assert flat["nodes"]["a"]["tags"] == ["B", "a", "a-1", "b"]
    assert flat["metadata"]["authors"] == ["Zed", "Abe"]


def test_root_in_a_subdirectory_reports_paths_from_its_directory(tmp_path):
    from .conftest import write_files

    root = write_files(
        tmp_path / "project",
        {M: doc(includes=[{"path": "sub/a.cldif.json"}]), "sub/a.cldif.json": "{"},
    )
    assert codes(validate(root).errors) == [("json.parse-error", "sub/a.cldif.json", None)]


def test_version_mismatch(model, monkeypatch):
    # A 0.1-only validator reports version.unsupported first (spec 3.3), so
    # pretend to support 0.2 with the 0.1 schema to reach the check.
    monkeypatch.setattr(validate_module, "validator_for", lambda _v: validator_for("0.1"))
    root = model({M: doc(includes=[{"path": "f.cldif.json"}]), "f.cldif.json": {"cldif": "0.2"}})
    result = validate(root, supported=("0.1", "0.2"))
    assert codes(result.errors) == [("include.version-mismatch", "f.cldif.json", "/cldif")]


@pytest.mark.parametrize(
    "root_v, other, agree",
    [
        ("0.1", "0.1", True),
        ("0.1", "0.2", False),
        ("1.0", "1.3", True),
        ("1.0", "2.0", False),
        ("0.9", "1.0", False),
    ],
)
def test_version_agreement_rule(root_v, other, agree):
    assert validate_module._versions_agree(root_v, other) is agree


# -- model stage -------------------------------------------------------------


def test_duplicate_id_across_collections_in_one_file(model):
    root = model({M: doc(nodes=nodes("x"), links={"x": link("x", "x")})})
    assert codes(validate(root).errors) == [("model.duplicate-id", M, "/nodes/x")]


def test_three_definitions_give_two_errors(model):
    root = model(
        {
            M: doc(includes=[{"path": "a.cldif.json"}, {"path": "b.cldif.json"}], nodes=nodes("x")),
            "a.cldif.json": doc(nodes=nodes("x")),
            "b.cldif.json": doc(nodes=nodes("x")),
        }
    )
    assert codes(validate(root).errors) == [
        ("model.duplicate-id", "b.cldif.json", "/nodes/x"),
        ("model.duplicate-id", M, "/nodes/x"),
    ]


def test_dangling_source_and_target(model):
    root = model({M: doc(links={"l": link("p", "q")})})
    assert codes(validate(root).errors) == [
        ("model.dangling-reference", M, "/links/l/source"),
        ("model.dangling-reference", M, "/links/l/target"),
    ]


def test_valid_extension_role(model):
    root = model({M: doc(nodes={"a": {"label": "A", "roles": ["policy", "org.example:lever"]}})})
    assert validate(root).valid


def test_reserved_extension_role(model):
    root = model({M: doc(nodes={"a": {"label": "A", "roles": ["stock", "cldif.fcm:w"]}})})
    assert codes(validate(root).errors) == [("node.invalid-role", M, "/nodes/a/roles/1")]


def test_exogenous_self_loop_counts_as_input(model):
    root = model(
        {M: doc(nodes={"a": {"label": "A", "roles": ["exogenous"]}}, links={"l": link("a", "a")})}
    )
    assert codes(validate(root).warnings) == [("node.exogenous-has-inputs", M, "/nodes/a")]


def test_duplicate_labels_warn_once_per_repeat(model):
    root = model({M: doc(nodes={"c": {"label": "X"}, "a": {"label": "X"}, "b": {"label": "X"}})})
    assert codes(validate(root).warnings) == [
        ("node.duplicate-label", M, "/nodes/b"),
        ("node.duplicate-label", M, "/nodes/c"),
    ]


def test_interaction_with_known_node(model):
    root = model(
        {
            M: doc(
                nodes=nodes("a", "b", "c"),
                links={
                    "l": link(
                        "a",
                        "b",
                        "ambiguous",
                        ambiguity={"reason": "interaction", "dependsOn": ["c"]},
                    )
                },
            )
        }
    )
    assert validate(root).valid


def test_delay_detail_with_delay_false(model):
    root = model(
        {
            M: doc(
                nodes=nodes("a"),
                links={"l": link("a", "a", delay=False, delayDetail={"magnitude": "short"})},
            )
        }
    )
    assert codes(validate(root).errors) == [("link.delay-detail-without-delay", M, "/links/l")]


@pytest.mark.parametrize(
    "where, base", [("node", ("nodes", "a")), ("link", ("links", "l")), ("loop", ("loops", "R1"))]
)
def test_invalid_namespace_on_elements(model, where, base):
    ext = {"extensions": {"Org.Example": {"x": 1}}}
    n = {"a": {"label": "A", **(ext if where == "node" else {})}}
    lk = {"l": link("a", "a", **(ext if where == "link" else {}))}
    lp = {"R1": {"links": ["l"], **(ext if where == "loop" else {})}}
    root = model({M: doc(nodes=n, links=lk, loops=lp)})
    pointer = "/" + "/".join(base) + "/extensions/Org.Example"
    assert codes(validate(root).errors) == [("extension.invalid-namespace", M, pointer)]


def test_pointer_escaping_in_extension_keys(model):
    root = model({M: doc(extensions={"a/b~c": {"x": 1}})})
    assert codes(validate(root).errors) == [
        ("extension.invalid-namespace", M, "/extensions/a~1b~0c")
    ]


def test_loop_with_unknown_links_reports_each(model):
    root = model(
        {
            M: doc(
                nodes=nodes("a"),
                links={"l": link("a", "a")},
                loops={"R1": {"links": ["x", "l", "y"]}},
            )
        }
    )
    assert codes(validate(root).errors) == [
        ("loop.unknown-link", M, "/loops/R1/links/0"),
        ("loop.unknown-link", M, "/loops/R1/links/2"),
    ]


def test_repeated_self_loop_is_not_elementary(model):
    root = model(
        {M: doc(nodes=nodes("a"), links={"l": link("a", "a")}, loops={"R1": {"links": ["l", "l"]}})}
    )
    assert codes(validate(root).errors) == [("loop.not-elementary", M, "/loops/R1")]


def test_loops_over_parallel_links_are_not_duplicates(model):
    root = model(
        {
            M: doc(
                nodes=nodes("a", "b"),
                links={"l1": link("a", "b"), "l2": link("a", "b"), "l3": link("b", "a")},
                loops={"R1": {"links": ["l1", "l3"]}, "R2": {"links": ["l2", "l3"]}},
            )
        }
    )
    result = validate(root)
    assert result.valid and result.warnings == []


def test_three_copies_of_a_cycle_warn_once_each(model):
    root = model(
        {
            M: doc(
                nodes=nodes("a", "b"),
                links={"l1": link("a", "b"), "l2": link("b", "a")},
                loops={
                    "A": {"links": ["l1", "l2"]},
                    "B": {"links": ["l2", "l1"]},
                    "C": {"links": ["l1", "l2"]},
                },
            )
        }
    )
    assert codes(validate(root).warnings) == [
        ("loop.duplicate-cycle", M, "/loops/B"),
        ("loop.duplicate-cycle", M, "/loops/C"),
    ]


def test_loop_links_may_come_from_several_files(model):
    root = model(
        {
            M: doc(
                includes=[{"path": "f.cldif.json"}],
                nodes=nodes("a", "b"),
                links={"l1": link("a", "b")},
                loops={"R1": {"links": ["l1", "l2"], "polarity": "reinforcing"}},
            ),
            "f.cldif.json": doc(links={"l2": link("b", "a")}),
        }
    )
    assert validate(root).valid


@pytest.mark.parametrize(
    "polarities, derived",
    [
        (["+"], "reinforcing"),
        (["-"], "balancing"),
        (["+", "-", "-"], "reinforcing"),
        (["-", "-", "-"], "balancing"),
        (["+", "ambiguous"], "ambiguous"),
        (["ambiguous", "unknown"], "unknown"),
        (["unknown", "-"], "unknown"),
    ],
)
def test_derive_polarity(polarities, derived):
    assert derive_polarity(polarities) == derived


@pytest.mark.parametrize(
    "asserted, link_polarity, expected",
    [
        # spec 8.5's table, with a self-loop whose link has the given polarity
        ("reinforcing", "-", ("error", "loop.polarity-mismatch")),
        ("balancing", "+", ("error", "loop.polarity-mismatch")),
        ("reinforcing", "unknown", ("warning", "loop.polarity-unverifiable")),
        ("balancing", "ambiguous", ("warning", "loop.polarity-unverifiable")),
        ("reinforcing", "+", None),
        ("balancing", "-", None),
        ("ambiguous", "+", ("error", "loop.polarity-mismatch")),
        ("ambiguous", "-", ("error", "loop.polarity-mismatch")),
        ("ambiguous", "unknown", ("warning", "loop.polarity-unverifiable")),
        ("ambiguous", "ambiguous", None),
        ("unknown", "-", None),
        (None, "+", None),
    ],
)
def test_loop_polarity_table(model, asserted, link_polarity, expected):
    loop = {"links": ["l"]} | ({"polarity": asserted} if asserted else {})
    root = model(
        {M: doc(nodes=nodes("a"), links={"l": link("a", "a", link_polarity)}, loops={"R1": loop})}
    )
    result = validate(root)
    findings = [("error", f.code) for f in result.errors] + [
        ("warning", f.code) for f in result.warnings
    ]
    assert findings == ([expected] if expected else [])


# -- flattening and hashing --------------------------------------------------


def test_flatten_drops_defaults_and_empties_but_not_extension_content(model):
    root = model(
        {
            M: doc(
                metadata={},
                extensions={"org.example": {"empty": [], "obj": {}}},
                nodes={"a": {"label": "A", "roles": [], "extensions": {}}},
                links={"l": link("a", "a", delay=False, evidence=[], ambiguity={})},
                loops={},
            )
        }
    )
    assert flatten(root) == {
        "cldif": V,
        "extensions": {"org.example": {"empty": [], "obj": {}}},
        "nodes": {"a": {"label": "A"}},
        "links": {"l": {"source": "a", "target": "a", "polarity": "+"}},
    }


def test_flatten_keeps_delay_true(model):
    root = model({M: doc(nodes=nodes("a"), links={"l": link("a", "a", delay=True)})})
    assert flatten(root)["links"]["l"]["delay"] is True


def test_flatten_invalid_model_raises(model):
    with pytest.raises(ValueError):
        flatten(model({M: doc(links={"l": link("a", "b")})}))


def test_hash_does_not_depend_on_how_the_model_is_split(tmp_path):
    from .conftest import write_files

    single = write_files(
        tmp_path / "one",
        {
            M: doc(
                metadata={"title": "T"},
                nodes=nodes("a", "b"),
                links={"l1": link("a", "b"), "l2": link("b", "a", "-", delay=False)},
            )
        },
    )
    split = write_files(
        tmp_path / "two",
        {
            M: doc(
                metadata={"title": "T"},
                includes=[{"path": "n.cldif.json"}, {"path": "l.cldif.json"}],
                links={"l1": link("a", "b")},
            ),
            "n.cldif.json": doc(nodes=nodes("a", "b")),
            "l.cldif.json": doc(links={"l2": link("b", "a", "-")}),
        },
    )
    assert model_hash(single) == model_hash(split)


def test_flattened_model_is_itself_valid_and_stable(model, tmp_path):
    from .conftest import write_files

    root = model(
        {
            M: doc(includes=[{"path": "f.cldif.json"}], nodes=nodes("a")),
            "f.cldif.json": doc(links={"l": link("a", "a", delay=False)}),
        }
    )
    flat = flatten(root)
    again = write_files(tmp_path / "again", {M: flat})
    assert validate(again).valid
    assert flatten(again) == flat
