# Design decisions

Decisions for the CLD JSON standard, with the date taken and the
reasoning. The evidence behind them is in
[prior-art-review.md](prior-art-review.md).

The JSON Schema is the normative **syntax**. Lean as the normative
**semantics** comes after the first draft of the schema.

## Decided

### D1. Polarity and delay are model components, not view components

Decided 2026-12-19.

Polarity and delay are properties of a link in the model document. A
view may choose *how* to draw them, but never *whether* a link has
them. A model with no view is complete.

*Why:* in XMILE, Vensim and Kumu, polarity and delay are drawing
attributes, so a model's meaning depends on its picture. LOOPY even
encodes delay as arrow length.

### D2. A model can be split across files with include statements

Decided 2026-12-19.

*Why:* large models edited by several people need to be split to avoid
constant merge conflicts. Only XMILE (Section 2.11) has includes; none
of the JSON or graph formats does.

### D3. Collections are JSON objects keyed by ID; the validator enforces uniqueness and lookups

Decided 2026-12-19.

Nodes, links, loops and other collections are objects whose keys are
the elements' IDs, not arrays. The validator rejects duplicate keys
(JSON parsers don't reliably do this) and checks every reference
resolves.

*Why:* uniqueness by construction, lookup by key, and smaller diffs.
JGF v2 made the same change for nodes in 2020.

### D4. Views select subsets of a model for rendering

Decided 2026-12-19.

*Why:* a diagram of hundreds or thousands of nodes is unreadable. Kumu
maps and XMILE's multiple views are the precedents.

### D5. Only named loops are stored; all other loops are computed on demand

Decided 2026-12-19.

The validator must check that every named loop is represented in the
nodes and edges of the same model (that is, of the model's files taken
together, once includes are resolved).

*Why:* the number of loops can grow exponentially with model size.
Stella's loop labels, which store a loop's variables and connectors, are
the closest precedent.

### D6. Scope is causal loop diagrams only

Decided 2026-12-19. Stock-and-flow models are left to XMILE.

*Why:* XMILE already covers stock-and-flow models as an OASIS standard;
the gap is CLD semantics. A narrow scope also lowers the risk of
creating a format nobody adopts.

### D7. Polarity may be unknown or ambiguous

Decided 2026-12-19.

The polarity vocabulary includes `+` and `-` plus explicit values for
*unknown* (not yet determined) and *ambiguous* (depends on the
operating point or context). Exact spelling of the values is still to
be fixed in the schema draft.

*Why:* XMILE's `none`, Stella's "Unknown" loop type and SD-JSON's
`""`/`?` all show the need; Richardson's work shows that some links
have no single sign.

### D8. Self-loops and parallel links are allowed

Decided 2026-12-19.

A link may have the same source and target. Two or more links may join
the same pair of nodes, for example to record different mechanisms;
each has its own ID.

### D9. Loops are derived unless explicitly named; named loops are validated

Decided 2026-12-19. Restates and confirms D5.

### D10. A named loop is a list of link IDs

Decided 2026-12-19.

The validator checks that the listed links join end to end (each
link's target is the next link's source, and the last link's target is
the first link's source) into a closed cycle. A self-loop is a valid
one-link named loop.

*Why:* a list of node IDs is ambiguous once parallel links are allowed
(D8). Stella's loop labels likewise store the loop's connectors.

### D11. Reuse JSON Graph Format and XMILE conventions where they fit

Decided 2026-12-19, subject to D1: no convention is reused if it would
make polarity or delay a display matter (for example, XMILE's
`polarity` and `delay_mark` attributes on view connectors).

Candidates: JGF v2's nodes-as-map and media-type pattern; XMILE's
header metadata, includes, units and documentation fields.

### D12. Converters later; reference validator and conformance tests with the first draft

Decided 2026-12-19.

Converters from LOOPY, Kumu, SD-JSON and XMILE are planned but not part
of the first release. A reference validator and a conformance test
suite are published alongside the first draft of the schema.

### D13. What include statements mean

Proposed and adopted 2026-12-19 (formerly P1).

1. **A model is a root file plus everything it includes,
   transitively.** Every file uses the same schema. The validator is
   run on a root.
2. **Includes are relative local paths**, resolved against the
   including file. URLs are not allowed in v1, for reproducibility and
   security. An optional SHA-256 per include may pin exact content.
3. **Merging is a union with no overrides.** Each ID is defined in
   exactly one file across the whole resolved model; a second
   definition is an error that names both files. Because nothing
   overrides anything, the order of includes never matters.
4. **One flat ID space for v1.** IDs are unique across the resolved
   model. Teams can avoid collisions with a recommended prefix
   convention (for example `market.price`). Real module namespacing is
   deferred to a later version, which stays backward compatible if
   prefixes are already in use.
5. **References may cross files.** A link in one file may point at
   nodes defined in another, and a named loop may use links from
   several files. Referential integrity, link uniqueness and named-loop
   checks run on the resolved model, never on a single fragment. A
   fragment only has to pass the schema (syntax) on its own.
6. **Diamonds are fine, cycles are errors.** A file reached by two
   include paths is loaded once (by normalized path). An include cycle
   is an error that reports the cycle.
7. **Document metadata lives in the root.** Title, version, authors and
   similar fields come from the root file. Every file declares the spec
   version, and all files in one model must share the same major
   version.
8. **Flattening is a defined operation.** The validator can write the
   resolved model as one canonical file. Its hash identifies a model
   version regardless of how it is split. The flattened form is the
   input to later tools, including the Lean semantics.
9. **Errors point to their source.** Every validation error reports the
   file and a JSON Pointer to the offending element.
10. **Views are separate documents** that reference a model root. Their
    include rules are decided with view design (P2).

## Proposed (awaiting decision)

### P2. How a view selects its subset

Open. By explicit ID lists, by rules (tags, prefixes, selectors), or
both? What happens to links with only one end in the subset?

### P3. How a named loop with an unknown or ambiguous link reports its polarity

Open. Loop polarity is derived (the product of link signs) when every
link is `+` or `-`. Proposed: if any link is unknown, the loop is
unknown; otherwise, if any link is ambiguous, the loop is ambiguous. An
optional asserted polarity may be stored, and the validator reports a
mismatch.
