# Views for CLDIF 0.2: design questions

Status: proposal, awaiting the maintainer's decisions. Nothing here is
decided until it is recorded in
[design-decisions.md](design-decisions.md) with a decision number
(D60 onward). Written 2026-12-24.

Version 0.2 adds view documents (D26). A view picks part of a model
and says how to draw it, so a large model can still give readable
diagrams. This note lists what D21 already settles, then the questions
left open, each with options and a recommendation.

## What is already decided

- **Views are separate documents** that point to a model's root file
  and may pin its hash (D13.10, D21).
- **A view never changes what the model means** (D1, D21.5). It may
  choose how to draw polarity and delay, but never whether a link has
  them.
- **Selection is set-based:** everything any `include` selector
  matches, minus everything any `exclude` selector matches. The
  selectors are `ids`, `loops`, `roles`, `tags` and `idPrefix`.
  Selecting a link brings both its end nodes (D21.1–2).
- **Boundary links:** `boundaryLinks` is `"hide"` (the default) or
  `"ghost"`, which adds the outside node as a ghost, drawn differently
  (D21.3).
- **Styling** works by rules that match elements and set their style,
  with a few per-element overrides. Positions are optional. The set of
  style properties is small and fixed; it is not a styling language
  (D21.4, Scope).
- **Codes:** one error, `view.unknown-reference`, and two warnings,
  `view.unused-position` and `view.partial-loop` (D21.6). They are
  registered in the spec (12.7) and `conformance/error-codes.json`,
  but not yet tested.
- **Deferred:** ordered reveal steps (D21.7).
- **Views are hashed separately** from models (D24.1). Non-integer
  numbers in view positions bring in RFC 8785's number formatting
  (D24.2).

The prior-art review supports keeping views out of the model file. Kumu
keeps views apart from the elements they show, and Kumu and Cytoscape
both style by rules rather than element by element. CausalJSON and the
informal CLD JSON format both keep layout in the model file, and the CLD
JSON format shows the cost: it has a helper node that exists only to
shape the drawing ([prior-art-review.md](prior-art-review.md)).

## Open questions

### V1. How a file says it is a view

A model file is recognized today by its `cldif` member alone, and its
core is closed (spec 3.5). A view needs something that says what kind
of document it is.

- **(a)** A top-level `kind` member: `"kind": "view"`. Absent means
  `"model"`, so every 0.1 model stays valid.
- **(b)** A different version member, such as `"cldifView": "0.2"`.
- **(c)** The file name alone, such as `*.cldif-view.json`.

*Recommendation:* (a), with the file extension `.cldif-view.json`
(SHOULD, like `.cldif.json`). A member inside the file is what a
validator can trust; the file name is a hint. A separate extension
matters for editors: the SchemaStore entry matches `*.cldif.json` to
the model schema, so a view named `*.cldif.json` would be checked
against the wrong schema. The analysis documents of 0.3 would use
`"kind": "analysis"` the same way.

### V2. How a view names its model

- **(a)** `"model": {"path": "model.cldif.json"}`, a relative path
  under the same rules as include paths (spec 9.3), with an optional
  `"hash"`.
- **(b)** Also allow a URI, matched against the model's `uri`
  member (spec 4.2).

*Recommendation:* (a) only. A path can be checked; a URI would
need fetching or a catalog. Two details need deciding with it:

- **The root directory.** Include paths may not leave the root
  directory (spec 9.3). For a view, the natural root is the view's
  own directory. Then a view in `views/` could not reach
  `../model.cldif.json`. *Recommendation:* the root directory is the
  view's directory, the same rule as for models; keep views next to
  the model or above it.
- **The hash.** It is the model's identity (spec 11.2), the hash of
  the flattened model, not of the root file. A different identity
  means the model has changed since the view was made. *Recommendation:*
  a warning, a new code `view.model-changed`, not an error. A view
  over a changed model is usually still useful, and the other view
  codes report what actually broke.

### V3. One view per file, or several

- **(a)** One view per file.
- **(b)** A `views` object keyed by view ID, so one file holds a
  model's whole set of diagrams.

*Recommendation:* (a). Each view then has its own identity, its own
history in git and its own file to review. A set of views is a
directory.

### V4. Includes in views

D13.10 left this to view design.

*Recommendation:* no includes in 0.2 views. A view is small: some
selectors, some style rules and some positions. Splitting it adds the
include rules' complexity for little gain. It can be added later
without breaking a 0.2 view.

### V5. What an empty selection means

- **(a)** A view with no `include` selects the whole model, and
  `exclude` subtracts from that.
- **(b)** A view with no `include` selects nothing.

*Recommendation:* (a). "The whole model, minus the tagged drafts" is a
common view, and (b) would force an `include` that names everything.

### V6. The fixed set of style properties

The smallest set that covers what practitioners draw. A proposal:

| Applies to | Property | Values |
|---|---|---|
| nodes | `shape` | `plain` (text only), `box`, `ellipse` |
| nodes, links | `color` | `#rrggbb` |
| nodes, links | `emphasis` | `normal`, `strong`, `muted` |
| links | `curvature` | number from −1 to 1; 0 is straight |
| nodes | `label` | a shorter label for this view only (V7) |

Not included: fonts, sizes, line styles, arrowheads, and anything
that hides polarity, delay or a loop icon. Tools may offer more
through extensions (spec 10).

*Recommendation:* adopt this table, and decide V7 and V8 with it.
`emphasis` rather than widths and opacities keeps views portable:
each tool draws "strong" and "muted" its own way.

### V7. Short labels in a view

Crowded diagrams and slides often need "Morale" where the model says
"Staff morale in the support team".

- **(a)** Allow a per-view `label` override, for display only.
- **(b)** Not allowed: change the model's label instead.

*Recommendation:* (a). Labels are not identity (D22), so a display
label cannot change what the model means. A tool should show the
model's label on hover or in a legend.

### V8. Can a view hide polarity or delay marks?

D1 says a view chooses how to draw polarity and delay, never whether
a link has them. A slide for a general audience sometimes leaves the
signs off.

- **(a)** No. Every drawn link shows its polarity and delay.
- **(b)** Yes, with a view-wide switch, such as `"marks": "hidden"`.

*Recommendation:* (a) for 0.2. A picture with the signs left off
reads as a different claim, which is the problem CLDIF exists to
solve. A tool can still export an unsigned picture; the view format
need not describe one.

### V9. Positions

*Recommendation:*

- `positions` is an object keyed by node ID, each `{"x": …, "y": …}`
  in abstract units, with `y` increasing downward (as in SVG and most
  drawing tools).
- `loopPositions` places loop icons, keyed by loop ID. A loop without
  one is placed by the tool.
- Positions are finite numbers and may be fractional (D24.2).
- A ghost node (D21.3) is positioned by its node ID, like any node.
- Link routes beyond `curvature` (waypoints, anchors) are left out.

### V10. New codes

D21.6 registered three codes. The questions above would add:

- warning `view.model-changed` (V2);
- warning `view.empty`: the selection is empty, which is almost
  always a mistake;
- warning `view.unused-style`: a style rule matches nothing.

*Recommendation:* add the first two. Skip `view.unused-style`: a
shared set of rules applied to several views would raise it
constantly.

### V11. What the conformance suite tests

Rendering cannot be compared byte for byte, so the suite should not
test pictures.

*Recommendation:* test validation, as for models, and the
**selection**. Each valid view case gives the set of node and link IDs
the view selects, the ghost nodes, and the loops whose icons are drawn
(those wholly in the view). Implementations compare these sets. This
tests D21's set rules exactly, without saying anything about drawing.

### V12. Version numbers

*Recommendation:* views require `"cldif": "0.2"`. A 0.2 view may
point to a model whose files say `"0.1"` or `"0.2"`, and a 0.2
validator accepts both. Nothing in 0.2 changes model documents, so a
0.1 model stays valid unchanged.

### V13. Reveal steps

D21.7 deferred ordered steps for presenting a diagram loop by loop.
Practitioners do this often (risk assessment, section 3).

- **(a)** Keep it deferred.
- **(b)** Add a `steps` array to 0.2, each step a selector set,
  shown in order.

*Recommendation:* (a). Ship the single view first, then add steps
from what early users ask for. A 0.2 view can be extended with steps
later without change.

## After the decisions

Each accepted answer becomes part of a decision, D60 onward. The work
then follows the order of 0.1:

1. the prose (a new spec section on view documents);
2. the JSON Schema for views, at `https://w3id.org/cldif/schema/0.2`;
3. conformance cases for every view code and for selection results;
4. the reference validator (`cldif validate` on a view checks the view
   and its model);
5. the Java implementation and the differential fuzzer;
6. a second SchemaStore entry for `*.cldif-view.json`.
