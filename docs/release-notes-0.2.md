# CLDIF 0.2: release notes

Draft text for the GitHub release of v0.2.0. The release steps are in
[release-checklist.md](release-checklist.md). Fill in the date, and
update the counts if anything changes before the release.

---

CLDIF, the Causal Loop Diagram Interchange Format, is a proposed open
standard for causal loop diagrams (CLDs) in JSON. Version 0.1 defined
model documents. Version 0.2 adds **view documents**: separate files
that pick part of a model and say how to draw it, so that one large
model can give several readable diagrams. Model documents are
unchanged. Analysis documents come later.

**Version 0.2.0, YYYY-MM-DD.** 0.x: names may be renamed before 1.0
(D48). Error codes, clause names and conformance case IDs may be
renamed in a 0.x release, with each rename listed in spec 12.8, and
are never reused; they freeze at 1.0. There are no renames since 0.1.
Outside review is still needed before 1.0.

## What a view records

A view is one file, `*.cldif-view.json`, with `"kind": "view"`. It
points to its model by path, optionally pinned by the model's
identity, and never changes what the model means: a tool that ignores
every view still has the whole model.

- **What to draw.** Selectors pick nodes and links by ID, by loop, by
  role, by tag or by ID prefix, in `include` and `exclude` lists. The
  links between selected nodes are drawn. Links that leave the
  selection can be hidden, or drawn to **ghost nodes**, an idea close
  to Vensim's shadow variables and Stella's ghosts. A loop's R or B
  icon is drawn only when the whole loop is.
- **How to draw it.** Positions for nodes and loop icons, in abstract
  units; a small set of styles (shape, color, emphasis, curvature and
  a display label), applied by rules and per element, with an optional
  description for a legend; and extensions for anything else.
- **What it can never hide.** Every drawn link shows its polarity and
  its delay mark (D60.8).

The rules are in Section 14 of the spec, and the reasoning in
decisions D60–D63 and [views-design.md](views-design.md). Two example
views of one model are in `examples/workshop/`.

## What is in this release

- **The specification**, [docs/spec/cldif-0.2.md](spec/cldif-0.2.md),
  normative, under CC BY 4.0: the 0.1 text with Section 14 on views,
  and clarifications. Every rule comes from a recorded decision
  (D1–D63 in [design-decisions.md](design-decisions.md)).
- **The JSON Schema** for 0.2, at `https://w3id.org/cldif/schema/0.2`.
  Its model part is the 0.1 schema unchanged; it also checks views.
  The 0.1 schema stays at its own address.
- **The reference validator**, the `cldif` Python package. It
  validates 0.1 and 0.2 models, and views: `cldif validate` checks a
  view's model and then the view, and `--json` adds what the view
  draws; `cldif hash` prints a view's identity.
- **The conformance suite**: 198 language-neutral cases (138 invalid,
  60 valid), 45 of them for 0.2. Every valid view case gives the
  expected selection (the nodes, links, boundary links, ghosts and loop
  icons it draws) and the view's identity. The suite never compares
  drawings.
- **The second implementation** in Java, written from the spec, now
  also for 0.2 and views. It passes every case. Differential fuzzing,
  which now also generates views and 0.2 models, found no disagreement
  with the reference validator.

## For existing 0.1 users

- **Model files need no change.** A 0.2 model file is a 0.1 model file
  with `"cldif": "0.2"`; validators that support 0.2 accept either, as
  long as all files of one model agree (spec 9.6).
- **New codes.** Two errors, `view.unknown-reference` and
  `view.model-not-a-model`, and four warnings, `view.unused-position`,
  `view.partial-loop`, `view.model-changed` and `view.empty`. All but
  `view.model-not-a-model` (D62) were reserved in 0.1 (spec 12.7).
- **Tools that read only models** can ignore view files. Editors that
  use SchemaStore pick the schema by file name, which is why views
  have their own extension.

## Other changes since 0.1.0

- **Clarifications** after two AI cold reads of the views
  ([cold-read-review-0.2.md](cold-read-review-0.2.md)), with no change
  to what is valid in 0.1.
- **The schema site** publishes only the schemas a release covers, so
  a 0.1 patch release can no longer publish a draft of 0.2.
- **The source package** includes the files its tests read, so the
  tests run from it.

## Known limitations

Deferred beyond 0.2: presenting a diagram loop by loop, styling or
relabeling loop icons, annotations and sector boxes, link captions,
drawing one variable more than once, and views kept in a different
folder from their model. The 0.1 deferrals stand (see
[risk-assessment.md](risk-assessment.md)).

The spec, the validators and the tests were written with an AI model,
under the maintainer's decisions (see the provenance table in
`AGENTS.md`). Outside review is still needed before 1.0.

## Trying it

From a clone of the repository:

```
uv venv .venv && uv pip install cldif==0.2.0
.venv/bin/cldif validate --json examples/workshop/staff.cldif-view.json
.venv/bin/cldif conformance conformance
```

## Feedback

Open an issue at <https://github.com/badass-data-science/cldif/issues>,
or comment on the call for review (issue #31). The
[reviewer guide](reviewer-guide.md) lists the questions that matter
most, seven of them on views.
