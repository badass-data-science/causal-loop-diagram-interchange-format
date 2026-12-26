# Cold reads of the CLDIF 0.2 views, and what was done about them

On 2026-12-26, during the readiness review for 0.2, two Claude models
were each asked to read the 0.2 working draft, Section 14 above all,
in one reviewer role. Each had read-only access to a snapshot of
`main` at 0cbd4cb: the spec, the decisions log, the views design note,
the reviewer guide, the conformance suite and the `workshop` example,
but not the schema or any implementation. The reviews are kept as
written in [cold-reads/](cold-reads/):

| Role | Model | Review |
|---|---|---|
| Implementer of a validator and viewer (TypeScript) | Claude Sonnet 5.5 | [0.2-implementer.md](cold-reads/0.2-implementer.md) |
| CLD practitioner who maintains a diagram tool | Claude Opus 5.5 | [0.2-practitioner.md](cold-reads/0.2-practitioner.md) |

**These are not human reviews.** As with the
[0.1 cold reads](cold-read-review.md), the reviewers come from the
same family of models that wrote the spec, so they may share its blind
spots. They are a cheap first pass, not a substitute for outside
review.

Every finding was checked against the spec, the schema or the
validators before being acted on. "I" below marks the implementer's
review and "P" the practitioner's, with their section numbers.

## Decided: D63

The maintainer chose among options for six findings, recorded as
[D63](design-decisions.md):

1. **A view's identity is normalized** (I 1.1). The suite expected the
   hash of the file as written, while spec 3.9 says an empty value
   means the same as none. Empty optional values and the default
   `"boundaryLinks": "hide"` are now removed before hashing; nothing is
   sorted (spec 14.12).
2. **No links between two ghosts** (P 2b, I 3d). The example's own
   staff view leaves out the managers' delayed link, which joins two
   ghosts. The rule stays, and spec 14.5 and the example now say so.
3. **`idPrefix: [""]` matches everything** (P 1, I 1.9). The prose
   allowed it and the schema did not; the schema now follows the
   prose, which makes "mute all, then emphasize one loop" possible.
4. **Views stay beside or above their model** (P 4). Spec 14.3 now
   states the consequence for a `views/` folder.
5. **Display labels SHOULD name the same variable** (P 3), spec 14.10.
6. **Style rules may have a `description`** (P 1, legend), spec 14.7.

## Fixed without a new decision

These follow from rules already decided, or only say what the text
meant:

- **Numbers in core fields** (I 1.2). Spec 3.6 still said no core
  field holds a number; views have `curvature`, `x` and `y`. Spec 3.6
  and 11.2 now say so.
- **A link both included and excluded** (I 1.4). It still brings its
  nodes; spec 14.4 says so, and a case tests it.
- **Partial loops** (I 1.5, 1.6; P 2d). Spec 14.6 now says that a
  boundary link counts only when drawn (with `"ghost"`), that every
  `loops` selector counts, in `include`, `exclude` or a style rule,
  with one warning for each place that names the loop, and that a
  `loopPositions` key for a partial loop also gets
  `view.unused-position`.
- **A model's own findings** (I 1.7). They are reported for a view, in
  the model's files (spec 14.3, and a case).
- **Order of checks** (I 4). A view that fails its parse or schema
  stage is not checked further and its model is not read (spec 14.3);
  12.1 lists the model path under the `include` stage.
- **`view.model-changed` needs the model's identity** (I 5). A
  validator that implements Section 14 computes it for this check,
  whatever classes it claims (spec 14.3).
- **Other `kind` values** (I 1.9). `"view"` is the only `kind` in 0.2;
  a file with another is checked as a view and fails (spec 14.1).
- **Schema-stage faults** (I 1.8). Cases now cover an empty selector
  array, an empty display label, a bad color, a curvature out of range
  and a position without `y`; all are `schema.invalid`.
- **The registry** (I 2). The view codes now list their clauses, and
  `view.unknown-reference` means "an ID that is not, in its model, an
  element of the kind that place accepts", which covers a loop ID in
  `ids`.
- **The result schema** (I 2.6) now types `selection` and says what
  `hash` and `flattened` are for a view.
- **Warnings are compared in any order** (I 4.3), as both runners
  already did; `conformance/README.md` says so.
- **Wording** (P 5): "outside end" is defined (14.5); 14.3 separates
  rules for authors from the validator's order; 14.8 gives the
  curvature offset as a formula; Section 14 points to the worked
  example at the end of Appendix A and to `examples/workshop/`.
- **Left to the tool, now said** (P 3, I 5): where a `color` is
  applied, how moderators are shown, how a loop icon shows an unknown
  or ambiguous polarity; styles do not apply to loop icons; marks on a
  muted link stay legible.
- **Tags change the model** (P 1). Tagging elements only for a view
  changes the model's identity; a note in 14.4 says so and suggests
  `ids` or `idPrefix` instead.
- **"Show loop R1" also draws other links among its nodes** (P 2a).
  This is D61.5, kept; a note in 14.4 explains it and how to exclude
  the extra links.

Thirteen new conformance cases cover the decisions and fixes above.

## Findings that did not hold

- **"`docs/views-design.md` is not in the snapshot"** (I, header). It
  was; the review did not find it.
- **"Two case descriptions disagree on how a file with `kind` is
  checked"** (I 2.5). They describe different versions: a 0.2 file
  with `kind` is checked as a view; a 0.1 file has no views, so `kind`
  is an unknown member there. Both give `schema.invalid`.
- **"The ghost comparison with Vensim and Stella is unchecked"** (P 1).
  True when written; it was checked the same day against both vendors'
  documentation. Stella calls them ghosts, not shadow variables, so the
  sentence in 14.5 was corrected and both pages are cited.

## Deferred to a later release

Recorded here so that tools can use extensions meanwhile, and so the
next design round starts from them:

- Loop-by-loop presentation (D60.13, P 1), and guidance on decks of
  one view per step that share positions.
- Styling or relabeling loop icons (P 1, P 3; I 5).
- Annotations, text boxes, sector boxes (P 1); view-defined named sets
  of elements, so that sectors need no model tags (P 1).
- Link captions showing `mechanism` (P 1).
- One variable drawn more than once in a view (P 1).
- A per-view choice to draw only included links (P 2a).
- A recommendation that tools keep style rules they do not edit (P 4).
- Minimum shapes for polarity and delay marks (I 5); the suite does
  not compare drawings (D60.11).
