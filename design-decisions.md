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

### D14. Python for the initial reference validator and conformance suite

Decided 2026-12-19.

The reference validator that ships with the first draft is written in
Python. The conformance suite is language-neutral data (valid models,
invalid models, and a manifest giving each invalid case a stable error
code), so any implementation can run it.

The validator works in two stages: each file is checked against the
JSON Schema; then includes are resolved (D13) and the merged model is
checked for unique IDs, references that resolve, and named loops that
form closed cycles (D10). It can write the flattened canonical model,
and every error reports a file and a JSON Pointer.

Implementation note: Python's standard `json` module silently keeps the
last of two duplicate keys. Files must be loaded with a hook that
rejects duplicates, or a duplicate ID (D3) would be lost without an
error.

*Why Python:* the validator's work is mostly engineering (JSON Schema
validation, file and path handling for includes, error reporting), and
Python has mature libraries for all of it; Lean has no JSON Schema
validator. The model checks are simple and linear, so proofs add
little at this stage. Python is also far more accessible to the people
who will read and run a reference implementation, and it matches
the language of an earlier private prototype renderer.

*Where Lean comes in:* later, for the formal semantics: verified loop
enumeration, loop polarity rules (D17), the balance theorem and
archetype definitions. A Lean implementation of the model checks can
run against the same conformance suite to show it agrees with the
Python validator, and the Lean definitions can then become the
normative semantics, with the suite settling disagreements.

### D15. The conformance suite is designed for later use by a Lean implementation

Decided 2026-12-19. Full design in
[conformance-suite-design.md](conformance-suite-design.md).

Key points: cases are JSON data only; one fault per invalid case, so an
implementation that stops at the first error passes; results compared
by error code, file and JSON Pointer, never by message; every case is
tagged by stage (`parse`, `schema`, `include`, `model`) and features,
so a Lean implementation can start with model semantics only; each
case is a closed set of files, so include resolution is a pure
function; error codes map mechanically to Lean constructor names; every
case lists the spec clauses it tests.

### D16. Named loops must be elementary; duplicate named cycles are warned about

Decided 2026-12-19.

A named loop must be an elementary cycle: no node is visited twice,
except that the loop ends where it starts, so no link appears twice
either. A self-loop is a valid one-link elementary cycle. Loops that
pass through the same nodes over different parallel links are
different loops, because a loop is a list of link IDs (D10). A
non-elementary named loop is an error (`loop.not-elementary`).

Two named loops describing the same cycle (the same links, possibly
listed from a different starting link) produce a **warning**
(`loop.duplicate-cycle`), not an error. Each loop's link order is kept
as written, since the starting point can matter for how a loop is
explained; loops are compared regardless of starting point.

*Why:* an elementary cycle is what "a loop" means in CLD practice. A
closed walk through a node twice is two loops joined together, and its
combined polarity hides whether each part reinforces or balances. With
this rule every named loop is one of the loops an enumeration algorithm
finds, which keeps named and derived loops the same kind of object for
the later Lean work. A duplicate name is almost always a mistake but
doesn't make the model inconsistent, so it warns rather than fails.

### D17. Loop polarity is derived; asserted polarities are checked

Decided 2026-12-19 (formerly P3).

A loop's polarity is derived from its links:

1. if any link is unknown, the loop is unknown;
2. otherwise, if any link is ambiguous, the loop is ambiguous;
3. otherwise, the product of the link signs (positive = reinforcing,
   negative = balancing).

Unknown takes precedence because an unknown link might turn out to be
+, − or ambiguous.

A named loop may optionally assert a polarity. The validator compares:

| Asserted | Derived | Result |
|---|---|---|
| reinforcing or balancing | the opposite, definite | **error** `loop.polarity-mismatch` |
| reinforcing or balancing | unknown or ambiguous | **warning** `loop.polarity-unverifiable` |
| unknown, or none asserted | anything | no check |

*Why:* a definite contradiction is a factual inconsistency inside the
model, which is exactly what the validator exists to catch, and it
should fail a CI check before the change merges. An unverifiable claim
may reflect knowledge the links don't yet record, so it flags the link
for attention without blocking. Validity stays a plain yes or no
decided by errors; warnings never affect it.

### D18. Extensions: one namespaced `extensions` object, strict core

Decided 2026-12-19 (formerly P4).

1. The document, nodes, links and named loops (and view elements,
   later) may carry an `extensions` object. Its keys are namespaces in
   reverse-domain form (for example `org.example.risk`); each value is
   any JSON object.
2. The core is closed: core objects reject unknown fields, so extra data
   can only go in `extensions`. The schema a validator applies is chosen
   by the document's declared spec version, so fields added in later
   minor versions don't break older documents.
3. Tools must preserve extensions they don't understand, on read and on
   write.
4. Extensions must not change the meaning of core fields, and must never
   carry connectivity, polarity or delay (D1). This is a normative rule;
   core fields always win.
5. A document may map a namespace to a local extension schema file
   (local paths only, as in D13); validators may check against it.
6. The `cld.*` namespace is reserved for the standard itself, so
   experimental features can graduate into the core without clashes.

Error code: `extension.invalid-namespace`.

*Rejected:* JGF-style free-form `metadata` (no namespacing, so tools
collide); loose core objects (typos pass silently, forward compatibility
becomes guesswork); a "must understand" flag (unnecessary, since rule 4
forbids extensions that change meaning).

### D19. Polarity: one counterfactual definition, four values, typed ambiguity

Decided 2026-12-19 (formerly P6).

**Definition (normative prose; Lean formalization later).** A link
X → Y is *positive* if, all else equal, an increase in X causes Y to be
higher than it would otherwise have been (and a decrease, lower). It is
*negative* if an increase in X causes Y to be lower than it would
otherwise have been. The "than it would otherwise have been" wording
covers links into stock-like variables too (an inflow increase raises a
stock above its counterfactual path even while the stock falls), so one
definition serves all links, and polarity never depends on node roles
(D20). This form is commonly attributed to Sterman's *Business
Dynamics*; the attribution must be verified before citing.

**Values**, one spelling each (authoring tools may accept aliases):
`"+"`, `"-"`, `"unknown"` (not yet determined), `"ambiguous"` (no single
sign applies).

**Typed ambiguity.** An optional `ambiguity` object, allowed only when
polarity is `"ambiguous"`, with:

- `reason`: `regime-dependent` (the sign depends on the operating
  point), `opposing-mechanisms` (several mechanisms push in opposite
  directions) or `interaction` (the effect depends on another
  variable);
- `dependsOn`: optional node IDs, for `interaction`;
- `note`: optional free text.

**Best practice in the spec:** `opposing-mechanisms` usually means the
link hasn't been broken apart yet. Since parallel links are allowed
(D8), the spec recommends splitting it into one link per mechanism,
each with a definite sign.

Codes: errors `link.ambiguity-without-ambiguous` (an `ambiguity` object
on a link whose polarity isn't `"ambiguous"`) and
`link.depends-on-unknown-node`; warning `link.opposing-mechanisms`
(suggests splitting the link).

### D20. Optional node roles: small, descriptive, never change validity

Decided 2026-12-19 (formerly P8).

1. `roles` is an optional array of unique values; a node may have more
   than one role.
2. Core vocabulary: `stock` (accumulates; maps to an XMILE stock when a
   CLD graduates to a simulation model), `exogenous` (deliberately
   outside the model's boundary), `goal` (a desired state that drives
   corrective action), `policy` (a decision variable or lever someone
   controls).
3. More roles through extension namespaces (D18), for example
   `org.example:symptom`.
4. Roles are descriptive: they never change a link's polarity (D19) or
   the model's validity. They may trigger warnings, such as
   `node.exogenous-has-inputs`.
5. Archetype-specific roles ("symptomatic fix", "fundamental solution")
   don't go on nodes: they are roles within a particular archetype
   instance, and the same node can play different roles in different
   archetypes. They belong with archetype labels in the analysis layer
   (P10).

*Why declare `exogenous` when it can be inferred from "no incoming
links":* the declaration records a boundary decision ("we chose not to
model this variable's causes"), which the structure alone can't
distinguish from an unfinished model.

## Proposed (awaiting decision)

### P2. How a view selects its subset

Open. By explicit ID lists, by rules (tags, prefixes, selectors), or
both? What happens to links with only one end in the subset?


The following proposals come from
[risk-assessment.md](risk-assessment.md) (2026-12-19). Each is cheap to
add now and expensive to add after adoption. (P4, P6 and P8 from that
list were decided as D18, D19 and D20.)

### P5. ID rules that allow URIs

The ID grammar admits URIs as well as short local IDs, so a model can
later refer to a variable defined elsewhere ("the same variable as in
that published model"). How variables are aligned across models is
deferred.

### P7. Optional link attributes

Optional fields on a link: confidence that the link exists, evidence
or sources, strength or weight, and delay detail (for example a rough
length or order) beyond the yes/no delay of D1. All stay model data
(D1).

*Why:* practitioners record these (SD-JSON's `reasoning`, LOOPY and
Kumu strength), and weights open the format to fuzzy cognitive maps.

### P9. Separate canonical forms for hashing and storage

A compact canonical form (for example RFC 8785) defines a model's hash.
A pretty-printed storage form (sorted keys, one element per line,
fixed indentation) is what goes into git. The flattened model of D13
uses the hash form for identity.

*Why:* one form can't serve both. The hash form puts everything on one
line, which defeats git diffs.

### P10. Restore an analysis layer for interpretations

A place for claims about the model that aren't structure, such as
archetype labels and other interpretations, referencing model IDs.
Whether named loops (D5, D16, D17) stay in the model or move there is
part of this decision.
