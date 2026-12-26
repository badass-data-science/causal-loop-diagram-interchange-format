# Design decisions

Decisions for the CLD JSON standard, with the date taken and the
reasoning. The evidence behind them is in
[prior-art-review.md](prior-art-review.md).

The JSON Schema is the normative **syntax**, and the prose
specification is the normative **semantics**. Lean is a verified
formalization of the prose, developed after the first draft of the
schema (D27).

## Scope and non-goals

Adopted 2026-12-19. Every future proposal is judged against this
section; a proposal that needs to change it must say so explicitly.

**In scope:** describing causal loop diagrams as signed directed graphs
(nodes, links, polarity, delay, named loops), with the annotations,
multi-file structure, views and analysis documents decided below.

**Non-goals:**

- Stock-and-flow structure, equations and simulation. These belong to
  XMILE (D6). The `stock` role (D20) is a descriptive marker only.
- Time-series data, including the data behind reference modes.
- Fuzzy cognitive map semantics (numeric weights, activation dynamics).
  The `cldif.fcm` namespace is reserved, and nothing is promised there.
- Aligning variables across models beyond the `uri` and `sameAs` fields
  of D22.
- Checking that an archetype's structure actually matches (left to the
  later Lean work; D25 checks names and IDs only).
- A general-purpose styling language. Views (D21) start with a small,
  fixed set of style properties.

**Near the edge, to be watched:** the `hypotheses` slot in analysis
documents (D25), the reserved `cldif.fcm` namespace (D23), and the scope
of the evidence and provenance vocabularies (D23).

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

Decided 2026-12-19. Refined by D49 (what parallel links mean).

A link may have the same source and target. Two or more links may join
the same pair of nodes, for example to record different mechanisms;
each has its own ID.

### D9. Loops are derived unless explicitly named; named loops are validated

Decided 2026-12-19. Restates and confirms D5.

### D10. A named loop is a list of link IDs

Decided 2026-12-19. Refined by D55 (keeping loops through edits).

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
   similar fields come from the root file (refined by D31). Every
   file declares the spec version, and all files in one model must
   share the same major version.
8. **Flattening is a defined operation.** The validator can write the
   resolved model as one canonical file. Its hash identifies a model
   version regardless of how it is split. The flattened form is the
   input to later tools, including the Lean semantics.
9. **Errors point to their source.** Every validation error reports the
   file and a JSON Pointer to the offending element.
10. **Views are separate documents** that reference a model root. Their
    include rules are decided with view design (P2); D60 settles them
    for 0.2: no includes.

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
Python validator. The Lean definitions formalize the prose
specification; they do not replace it as the normative text (D27).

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
case lists the spec clauses it tests. How warnings are compared is
refined by D43; what an all-errors validator reports by D46; model
hashes in cases by D47.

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
   Deferred beyond v0.1 by D32.
6. The `cldif.*` namespace is reserved for the standard itself, so
   experimental features can graduate into the core without clashes.

Error code: `extension.invalid-namespace`.

*Rejected:* JGF-style free-form `metadata` (no namespacing, so tools
collide); loose core objects (typos pass silently, forward compatibility
becomes guesswork); a "must understand" flag (unnecessary, since rule 4
forbids extensions that change meaning).

### D19. Polarity: one counterfactual definition, four values, typed ambiguity

Decided 2026-12-19 (formerly P6). The definition is refined by D49, and
the ambiguity reasons by D50.

**Definition (normative prose; Lean formalization later).** A link
X → Y is *positive* if, all else equal, an increase in X causes Y to be
higher than it would otherwise have been (and a decrease, lower). It is
*negative* if an increase in X causes Y to be lower than it would
otherwise have been. The "than it would otherwise have been" wording
covers links into stock-like variables too (an inflow increase raises a
stock above its counterfactual path even while the stock falls), so one
definition serves all links, and polarity never depends on node roles
(D20). The counterfactual reading is confirmed in Sterman (2001),
pp. 18–19: an increase in the cause makes the effect "rise above the
number that would have occurred without the increase", and a decrease
makes it "fall below what it would have been". Citation: Sterman, J. D. (2001). System dynamics modeling: tools for learning in a
complex world. *California Management Review*, 43(4), 8–25;
reprint read 2026-12-19 at <https://faculty.sites.iastate.edu/tesfatsi/archive/tesfatsi/SystemDynamics.JohnSterman2001.pdf>.
Secondary sources place the fuller form in *Business Dynamics* (2000),
Table 5-1, which has not been checked against the book. The spec does
not cite it: the citation was dropped on 2026-12-19, at the
maintainer's request, rather than checked.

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
(suggests splitting the link; renamed
`link.opposing-mechanisms-unsplit` by D56).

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

### D21. Views select subsets with set-based selectors

Decided 2026-12-19 (formerly P2). Refined by D60 (view documents for
0.2) and D61 (their details).

A view is a separate document that points to a model's root file and
may pin the model's hash.

1. **Selection is set-based:** everything matched by any `include`
   selector, minus everything matched by any `exclude` selector. Order
   never matters.
2. **Selectors:** `ids` (nodes or links), `loops` (all nodes and links of
   named loops), `roles` (D20), `tags` (D23) and `idPrefix` (D13's
   prefix convention). Selecting a link brings both its end nodes.
3. **Links with one end in the view** follow `boundaryLinks`: `"hide"`
   (default; show a link only if both ends are in the view) or
   `"ghost"` (add the outside node as a ghost, drawn differently, like
   Vensim and Stella's shadow variables).
4. **Styling is rule-based** (a rule matches elements and sets their
   style, as in Kumu and Cytoscape stylesheets), with a few per-element
   overrides. Positions are optional; nodes without one are laid out
   automatically. The first release with views (D26) defines only a
   small, fixed set of style properties; it is not a general styling
   language (see Scope).
5. A view never changes what the model means (D1).
6. Codes: error `view.unknown-reference`; warnings
   `view.unused-position` (a position for a node the view doesn't
   select) and `view.partial-loop` (a named loop only partly in the view,
   so its icon is omitted).
7. Deferred: ordered reveal steps for loop-by-loop presentation.

### D22. Identity: short ASCII local IDs, a model URI, and `sameAs`

Decided 2026-12-19 (formerly P5, revised).

1. **Local IDs** start with an ASCII letter, followed by ASCII letters,
   digits, `.`, `_` or `-`, up to 128 characters. They are
   case-sensitive, compared exactly, and contain no colons. Labels carry
   any Unicode.
2. **A model may declare its own `uri`.** An element's global identity
   is then `model-uri#local-id`, as with RDF and XML namespaces.
3. **Nodes may carry `sameAs`**, a list of absolute URIs naming the same
   variable elsewhere (another model, a Wikidata entry). Cross-model
   alignment later builds on this.

Invalid IDs are reported as `schema.invalid`.

*Why revised:* URIs as IDs would put long strings in every key, link
endpoint and loop link list. ASCII-only local IDs also remove Unicode
normalization questions and sort identically in every canonical form
(D24).

### D23. Optional link and node fields, with no non-integer numbers in the core

Decided 2026-12-19 (formerly P7).

| Field | On | Values |
|---|---|---|
| `mechanism` | links | free text: why the source affects the target |
| `description` | nodes | free text |
| `confidence` | links | `low`, `medium`, `high` (that the link exists at all) |
| `strength` | links | `weak`, `moderate`, `strong` (magnitude only; the sign stays in `polarity`) |
| `delayDetail` | links | `magnitude` (`short`, `medium`, `long`) and optional free-text `timeScale`; only when `delay` is true |
| `evidence` | links | list of `{type, ref, note}`; `type` is `citation`, `data`, `expert`, `interview` or `other`; references are never fetched (by validators, since D58) |
| `provenance` | links, nodes | `addedBy`, `addedOn`, `reviewedBy`, `status` (`draft`, `reviewed`, `disputed`) |
| `tags` | links, nodes | list of short strings, used by views (D21) |

`addedBy` may be a role or pseudonym, and the reference tool can strip
provenance before sharing. Numeric weights for fuzzy cognitive maps go
in a reserved `cldif.fcm` extension (D18). The namespace is only reserved:
nothing is promised there, and fuzzy cognitive map semantics are a
non-goal (see Scope).

Code: error `link.delay-detail-without-delay`.

*Why ordinal scales:* they match how practitioners judge links, avoid
false precision, and keep canonical hashing (D24) and a future Lean
implementation simple.

### D24. Canonical forms: one for hashing, one for storage

Decided 2026-12-19 (formerly P9).

1. **Hash form:** the flattened model (D13) serialized with the JSON
   Canonicalization Scheme (RFC 8785; checked in D34), then SHA-256. A
   model's identity is `sha256:<hex>`. Views and analysis documents are
   hashed separately.
2. With no non-integer numbers in the core (D23), RFC 8785's hardest
   part (number formatting) arises only in view positions and
   extensions.
3. Include pins (D13) hash each file's canonical form, not its raw
   bytes, so reformatting doesn't break pins.
4. **Storage form (in git):** UTF-8, LF line endings, 2-space
   indentation, keys sorted as in RFC 8785, a trailing newline, no
   trailing whitespace. The reference tool provides `fmt` and
   `fmt --check`.
5. Formatting is a lint, not validity; CI may enforce it.

### D25. Analysis documents for interpretations; named loops stay in the model

Decided 2026-12-19 (formerly P10).

Named loops stay in the model: they are structural references with
strict validation (D10, D16, D17), "R1" and "B2" are part of how models
are discussed, and views draw their icons.

Interpretations go in separate analysis documents that reference model
IDs (including loop IDs):

1. **Archetype instances:** an archetype name, a `status` (`candidate`
   from a tool, `confirmed` by a person, `rejected` and kept so tools
   don't suggest it again), role bindings to model IDs, and provenance.
2. **Archetype list:** Kim and Anderson's eight, each with role names,
   plus more through extension namespaces. In v1 the validator checks
   role names and IDs only, not whether the structure matches; that is
   the later Lean work.
3. **`hypotheses`:** reserved for reference modes and dynamic hypotheses
   attached to model elements, but left undesigned in v1 (D26).
   Reference modes involve time-series data, which is a non-goal (see
   Scope), so designing this slot needs care.
4. A model may have several analysis documents (different analysts or
   stakeholders).
5. Analysis never changes the model (as D1 for views).
6. Codes: errors `analysis.unknown-reference` and
   `analysis.unknown-archetype-role`.

### D26. Release in stages

Decided 2026-12-19.

| Release | Contents |
|---|---|
| v0.1 | Model documents with includes; the reference validator and conformance suite for them |
| v0.2 | View documents, with a small, fixed set of style properties |
| v0.3 | Analysis documents with archetype instances only; `hypotheses` still reserved |

The design stays whole, but each release stays small, and early users
test the core before the edges are built. The suite's error codes for
later document types (view and analysis) are registered now but only
tested from the release that introduces them.

*Why:* the design grew to three document types, a styling vocabulary
and cross-model identity. Shipping it all at once would delay feedback
on the core and invite scope creep at the edges.

### D27. The prose specification is normative; Lean is a formalization

Decided 2026-12-19. Supersedes the earlier plan, in
[cld-schema-and-lean.md](cld-schema-and-lean.md), for Lean to be the
normative semantics.

1. **Normative texts:** the JSON Schema defines the syntax; the prose
   specification defines the meaning.
2. **Lean's role:** a verified formalization of the prose. It makes the
   prose precise, proves properties of it (for example loop polarity
   rules, loop enumeration, the balance theorem), and checks that
   implementations mean what the prose says.
3. **Disagreements:** if the Lean formalization and the prose disagree,
   that is a defect to resolve. The conformance suite settles what
   implementations must do in the meantime, and the fix may change the
   prose, the Lean, or both.
4. **Feedback into the prose:** ambiguities that the formalization
   exposes are fixed in the prose, so the normative text gains the
   precision Lean finds.

*Why:* very few practitioners read Lean. If it were normative, few
people could read the authoritative definition, and control of the
standard would concentrate in a small group (risk assessment, community
risk 4).

### D28. The standard is named CLDIF

Decided 2026-12-19.

**CLDIF, the Causal Loop Diagram Interchange Format.** The name mirrors
XMILE ("XML Interchange Language") and says what the format is.

| Item | Value |
|---|---|
| Document version field | `"cldif": "0.1"` |
| File extension | `.cldif.json` |
| Media type (to register later) | `application/vnd.cldif+json` |
| Reserved extension namespace | `cldif.*` (D18), including `cldif.fcm` (D23) |
| Python package and command | `cldif` (for example `cldif validate model.cldif.json`) |

*Name checks (2026-12-19):* no search results, PyPI package or GitHub
repository named CLDIF. Ruled out: OpenCLD (an existing PyPI system
dynamics library), CLDX (a dormant GitHub CLD project, `fabid/cldx`),
"CLD JSON" (an informal format from dmccreary's systems-thinking
materials), CLEF (an evaluation conference) and CLIF (ISO/IEC 24707).
Near-misses to keep distinct by using the full name: CLDF
(Cross-Linguistic Data Formats), LDIF and CDIF. Plain `.cld` is avoided
because IANA has registered `model/vnd.cld` with that extension for an
unrelated format, and because the older `.cld` DSL used it.

*Not done yet:* trademark clearance, and reserving the name on PyPI and
GitHub.

### D29. Choices for drafting v0.1

Decided 2026-12-19.

1. **Licenses:** CC BY 4.0 for the specification text; Apache-2.0 for
   the validator and conformance suite (Apache-2.0 includes a patent
   grant, which matters for a standard others implement).
2. **Polarity is required on every link.** Unknown polarity is written
   explicitly as `"unknown"`, so it is always a deliberate statement.
3. **No converter from the old `.cld` DSL in v0.1.** The authoring gap
   is addressed later.
4. **No real organizational models** are used for testing; the
   conformance suite uses synthetic models only.
5. **JSON Schema version 2020-12.**
6. **Version rule while below 1.0:** all files in one model must match
   on major and minor version (for example `0.1`), since minor releases
   may break compatibility before 1.0. This refines D13 item 7.
7. **Node labels are required but not unique.** Two nodes with the same
   label produce the warning `node.duplicate-label`.
8. **`delay` is optional and defaults to `false`.**
9. **Named loops** may assert a polarity of `"reinforcing"`,
   `"balancing"`, `"unknown"` or `"ambiguous"` (D17).
10. **Top-level shape:** the version field, optional `uri` and
    `metadata`, `includes`, `nodes`, `links`, `loops` and `extensions`.
11. **Python 3.11 or later**, with `jsonschema` as the only runtime
    dependency.
12. **First conformance cases:** valid cases (minimal model, self-loop,
    parallel links, includes, diamond includes) and one invalid case
    per v0.1 error code, in the D15 layout. Refined by D42, for codes a
    single-version validator cannot reach.

### D30. Failures found by the JSON Schema are reported only as `schema.invalid`

Decided 2026-12-19, while drafting the v0.1 spec (open questions Q18
and Q23 of [spec/cldif-0.1.md](spec/cldif-0.1.md)).

Every error code more specific than `schema.invalid` comes from a check
the validator makes itself, not from applying the JSON Schema. So
`extension.invalid-namespace`, `link.ambiguity-without-ambiguous` and
`link.delay-detail-without-delay` are model-stage checks, and their
findings always carry a JSON Pointer. A check made before the schema is
applied (such as `version.unsupported`, D32) may still belong to the
schema stage.

*Why:* off-the-shelf JSON Schema validators locate failures differently
and cannot emit custom codes reliably, so a specific code tied to a
schema failure would differ between implementations.

### D31. Fragments contain only content; document members are root-only

Decided 2026-12-19 (spec questions Q5 and Q16). Refines D13.7.

`uri`, `metadata` and the file-level `extensions` object may appear
only in the root file. In a fragment they are an error,
`include.document-member-in-fragment` (unless empty; D40). Element-level extensions are
allowed in every file.

*Why:* no merge rules are needed for document members, and nothing is
silently ignored.

### D32. Answers to the v0.1 spec's other open questions

Decided 2026-12-19. Each item names its question in
[spec/cldif-0.1.md](spec/cldif-0.1.md).

1. **Q1, prose and schema:** if the prose and the JSON Schema disagree,
   the prose wins. The disagreement is a schema defect, and the
   conformance suite settles behavior until it is fixed (as in D27).
2. **Q2, unsupported versions:** a file whose `cldif` value names a
   version the validator doesn't support is reported as
   `version.unsupported` (schema stage) and not checked further.
3. **Q3, empty models:** a model with no elements is valid; the minimal
   model is `{"cldif": "0.1"}`.
4. **Q4, one ID space:** nodes, links and loops share one ID space. A
   node and a link with the same ID is `model.duplicate-id`. Needed for
   `model-uri#local-id` (D22.2) and view `ids` selectors (D21).
5. **Q5, model URI:** `uri` is an absolute URI with no fragment
   (RFC 3986 `absolute-URI`).
6. **Q6, metadata fields:** `title`, `description`, `version` (the
   model's own version), `authors` (array of strings), `created` and
   `modified` (RFC 3339 dates), and `license` (an SPDX expression). All
   optional. More can be added in minor versions.
7. **Q7, exogenous self-loops:** a self-loop counts as an incoming link
   for `node.exogenous-has-inputs`.
8. **Q8, strings:** labels are non-empty. Tags follow the grammar of
   local IDs (D22.1). Free text has no maximum length.
9. **Q10, ambiguity:** `reason` is required in an `ambiguity` object.
   `dependsOn` is allowed only when `reason` is `interaction`;
   otherwise it is the error `link.depends-on-without-interaction`.
10. **Q11, provenance:** `addedOn` is an RFC 3339 `full-date`; `addedBy`
    and `reviewedBy` are single strings.
11. **Q12, loop text:** loops may carry optional `label` and
    `description` fields.
12. **Q13, asserted `"ambiguous"`:** checked as in D17. If the derived
    polarity is reinforcing or balancing, it is `loop.polarity-mismatch`.
    If it is unknown, it is `loop.polarity-unverifiable`. If it is
    ambiguous, there is no finding. A loop's links fully determine its
    derived polarity, so "ambiguous" against a definite result is a
    contradiction inside the model.
13. **Q14, include entries:** `{"path": ..., "hash": ...}`, with `hash`
    optional and written `sha256:` plus 64 lowercase hex digits, the
    same format as model identity (D24).
14. **Q15, duplicate-ID location:** `model.duplicate-id` is located at
    the definition that sorts later by file (normalized path) and then
    by collection name, comparing code points; the message names both
    files.
15. **Q18, namespace grammar:** two or more dot-separated segments, each
    matching `[a-z][a-z0-9-]*`.
16. **Q19, `cldif.fcm`:** no `cldif.*` namespace, including `cldif.fcm`,
    may be used in v0.1.
17. **Q20, extension schemas:** the namespace-to-schema mapping of D18.5
    is deferred beyond v0.1. A later minor version can add it without
    breaking documents.
18. **Q21, flattening normalizes** (refined by D51): the flattened model omits every
    optional core member whose value is its default (`delay: false`),
    an empty object or an empty array, so models that mean the same
    thing hash the same.
19. **Q24, clause names:** spec clauses get stable names (such as
    `loop.closed`), which conformance cases cite instead of section
    numbers.

Q9 and Q22 were verification tasks; their results are in D19 and D34.
Q17 (the registry's wording for `include.version-mismatch`) is fixed
in [conformance-suite-design.md](conformance-suite-design.md).

### D33. Extension role names

Decided 2026-12-19 (spec question Q25). Refines D20.3.

An extension role is a namespace (D32.15), a colon, and a name that
follows the local-ID grammar (D22.1), such as `org.example:symptom`.
The `cldif` namespaces are reserved for roles as for extensions
(D18.6); v0.1 defines no such roles. A malformed role is
`schema.invalid` (D30); changed by D37 to `node.invalid-role`.

### D34. Files are I-JSON; how RFC 8785 applies

Decided 2026-12-19, after checking RFC 8785 (spec question Q22).

RFC 8785 (Rundgren, Jordan and Erdtman, June 2020; Informational)
sorts object members recursively by the UTF-16 code units of their
names, keeps array order, writes no whitespace, applies no Unicode
normalization, serializes numbers with the ECMAScript algorithm
(integers exact only up to 2^53 − 1), and outputs UTF-8. It requires
I-JSON input (RFC 7493) and rejects unpaired surrogates and values
that are not finite doubles.

1. **Every file must be I-JSON.** An unpaired surrogate escape or a
   number outside the double range is the parse-stage error
   `json.not-i-json`. Otherwise some valid models could not be hashed.
2. Integers in extension data should stay within ±(2^53 − 1); values
   needing more precision should be strings.
3. Core member names and IDs are ASCII, so UTF-16 order equals byte
   order for them; only names inside extension values can sort
   differently.
4. The storage form (D24.4) writes strings and numbers as RFC 8785
   does, so it differs from the hash form only in whitespace.
5. The hash covers the exact UTF-8 bytes RFC 8785 produces, with no
   byte-order mark and no trailing newline.

### D35. Clause names are assigned in the spec

Decided 2026-12-19 (spec question Q24; implements D32.19).

Every normative section of the spec carries a clause name, such as
`loop.closed`, shown under its heading. Clause names are dotted
lowercase ASCII, never renamed or reused after v0.1 (refined by D48:
after 1.0), and kept separate
from error codes. Conformance cases cite them in their `spec` field.

### D36. Fixes from the first consistency review of the spec

Decided 2026-12-19, after reviewing [spec/cldif-0.1.md](spec/cldif-0.1.md)
for consistency. Refined by D46, for validators that report every
error.

1. **Default pointer.** Unless a section says otherwise, a model-stage
   finding points to the whole element (`/loops/R1`), not a member.
2. **Include-stage locations.** `include.cycle`: in the cycle's file
   whose normalized path sorts first, at its include entry that leads to
   the next file in the cycle. `include.hash-mismatch`: in the including
   file, at `/includes/i/hash`. `include.version-mismatch`: in the file
   that disagrees, at `/cldif`.
3. **One duplicate-cycle warning per loop.** `loop.duplicate-cycle` is
   reported once for each loop after the first (in ID order) that
   repeats an earlier loop's cycle, as for `node.duplicate-label`; only
   loops that passed the closed and elementary checks are compared.
4. **Numbers.** A number is valid I-JSON when, rounded to the nearest
   double, it is finite (so `0.1` and `1e-400` are allowed, `1e400`
   is not).

*Why:* the conformance suite compares code, file and pointer, so every
finding needs one location; and the earlier wording of the number rule
rejected ordinary decimals.

### D37. Role names are checked by the validator: `node.invalid-role`

Decided 2026-12-19. Refines D33.

The JSON Schema accepts any string as a role. The validator checks, in
the model stage, that each role is a core role (D20) or a permitted
extension role (D33), and reports any other value as
`node.invalid-role`, with a pointer to the array item. A repeated role
in one array stays a schema failure.

*Why:* under D33 a bad role was `schema.invalid`, while the same
mistake in an extension key was `extension.invalid-namespace` (D30).
As a schema failure, a misspelled role stopped validation before any
model-stage error was reported, gave conformance cases no fixed
pointer, and was invisible to implementations that skip the schema
stage, such as an early Lean implementation. D30's reasons apply to
roles as much as to extension keys.

### D38. Patterns instead of `format`; include check order; reported paths

Decided 2026-12-19, after the second consistency review of
[spec/cldif-0.1.md](spec/cldif-0.1.md).

1. **No `format` in the schema.** In JSON Schema 2020-12, `format` is
   an annotation by default, and Python's `jsonschema` checks `uri`
   only with an extra package, which D29.11 rules out. The schema
   writes URI and date rules as patterns (spec Section 3.8; see D39). Patterns
   check shape only: a value such as `2026-02-30` passes and need not
   be detected in v0.1.
2. **Outside-root before not-found.** A validator checks whether an
   include path leaves the root directory before looking for the
   file, and never looks outside it.
3. **Reported paths are normalized.** Findings name their file by its
   normalized path relative to the root directory, so conformance
   results compare exactly.

*Why:* each closes a way for two correct implementations to report
different results for the same input.

### D39. Portable patterns, and include paths that leave the root

Decided 2026-12-19, after the third consistency review of
[spec/cldif-0.1.md](spec/cldif-0.1.md). Item 4 is refined by D44; the
control characters in include paths by D52.

1. **Patterns are ECMA-262 and match the whole value.** Python's `$`
   also matches before a final newline, and its `\s` covers different
   characters from ECMA-262's, so the same pattern could accept a value
   in one validator and reject it in another. Implementations must give
   ECMA-262 whole-string results (in Python, `re.fullmatch`), and the
   spec's patterns use only explicit character ranges.
2. **URI patterns are printable ASCII**, as RFC 3986 URIs are.
3. **Include paths have a pattern** (spec Section 3.8): not empty, no
   leading `/`, no leading scheme or drive letter, no `\`, no control
   characters.
4. **Leaving the root is decided from the path text.** A `..` that
   would climb above the root directory makes the path
   `include.outside-root`, even if it comes back. Validators must not
   follow symbolic links that lead outside the root directory.

*Why:* D38 moved syntax rules to patterns so that every validator
would agree; that only holds if the patterns mean the same thing in
every engine. Item 4 keeps the promise of spec Section 13.2 that a
validator never looks outside the root directory.

### D40. Version bootstrap, exact-case paths, and empty means absent

Decided 2026-12-19, after the fourth consistency review of
[spec/cldif-0.1.md](spec/cldif-0.1.md). Item 4 relaxes D31 slightly.
Item 1's version pattern is refined by D41, and item 2 by D44.

1. **Version bootstrap.** Before choosing a schema, a validator checks
   that the file is an object and that `cldif` is a string matching
   `^[0-9]+\.[0-9]+$`. If not, it reports `schema.invalid` at `/cldif`
   (or `""` for a non-object). `version.unsupported` is only for a
   well-formed version the validator doesn't support.
2. **Exact-case paths.** Every segment of an include path must match
   the stored name exactly, including case; validators on file systems
   that ignore case must check the actual names and report
   `include.not-found` otherwise.
3. **No empty path segments.** The include-path pattern forbids `//`
   and a leading or trailing `/`, so one file has one normalized path.
4. **Empty means absent.** An optional core member whose value is an
   empty array or object is treated as absent by validation as well as
   flattening (D32.18). So `"metadata": {}` in a fragment is no longer
   an error (relaxing D31), and `"dependsOn": []` is allowed with any
   reason.

*Why:* items 1–3 close ways for validators, or the same validator on
different machines, to disagree; item 4 makes validation and hashing
agree on which documents mean the same thing.

### D41. Fixed pointer for `version.unsupported`; one spelling per version

Decided 2026-12-19, after the fifth consistency review of
[spec/cldif-0.1.md](spec/cldif-0.1.md).

1. `version.unsupported` is reported with the pointer `/cldif`, like
   the other version check (D40).
2. Version numbers have no leading zeros: the `cldif` pattern is
   `^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$`. So `"0.01"` is malformed, and
   comparing versions as text or as numbers gives the same result.

*Why:* both close a way for validators to disagree on the same input.

### D42. Error codes a single-version validator cannot reach

Decided 2026-12-19, while writing the first conformance cases.
Refines D29.12.

1. D29.12 asks for one invalid case per v0.1 error code. The exception
   is `include.version-mismatch`. A validator that supports only 0.1
   checks every file's version first (spec 3.3), so a fragment with any
   other version gets `version.unsupported`. No v0.1 case can reach
   the include check.
2. The case is added in the first release whose validators must
   support two versions that disagree under spec 9.6. Until then, each
   implementation tests the check itself. The reference validator
   takes the supported versions as a parameter for this.
3. `error-codes.json` gives such a code a `note` saying why no case
   tests it. The suite's README lists it under "Not covered".

*Why:* a case that no conforming validator can pass would make every
validator fail the suite. Recording the gap keeps the claim "one case
per error code" honest. A test that applies the rule to 0.1 files
alone would need the spec changed, and the rule is right as written.

### D43. How the conformance runner compares warnings

Decided 2026-12-19, while writing the conformance runner. Refines
D15 and the "expect.warnings" entry in
[conformance-suite-design.md](conformance-suite-design.md).

1. For a case expected to be valid, the reported warnings must equal
   `expect.warnings`, compared by code, file and pointer, ignoring
   order and messages. A missing `warnings` list means no warnings.
2. For a case expected to be invalid, warnings are compared only when
   the case lists them. Otherwise they are ignored, because a
   validator that stops at the first error may never reach the
   warning checks.
3. A warning case is valid apart from its warning, and expects
   exactly that one warning, as an invalid case expects one fault.

*Why:* without item 1, a valid case would pass a validator that
reports spurious warnings, and warnings could never be tested for
their absence. Item 2 keeps D15's allowance for validators that stop
early. Warnings never affect validity (spec 12.2), so the comparison
is separate from `valid`.

### D44. Include paths are normalized before lookup

Decided 2026-12-19, accepting proposal P11 of the sixth consistency
review. Refines D39 and D40.

1. A validator normalizes an include path (spec 9.3) before it touches
   the file system. Only the segments of the normalized path must
   match stored names, exactly and including case (D40).
2. So segments that a `..` removes need not exist:
   `missing/../nodes.cldif.json` and
   `nodes.cldif.json/../nodes.cldif.json` both name
   `nodes.cldif.json`.
3. Spec 9.3 item 4 says "every segment of the normalized path" in
   place of "every segment other than `.` and `..`".

*Why:* read literally, the old wording made both paths
`include.not-found`, as a POSIX `open()` would. But spec 9.3 already
decides from the text alone whether a path leaves the root (D39), a
file is identified by its normalized path (9.4), and the conformance
suite treats a case as a map from paths to file contents, where an
empty directory cannot even be expressed. The reference validator
normalized first, and the Java implementation, written from the prose
without reading the Python, made the same choice. Without a rule, an
implementation that hands the raw path to the operating system
disagrees with one that normalizes.

### D45. Nesting depth is limited to 64

Decided 2026-12-19, accepting proposal P12 of the sixth consistency
review.

1. A file MUST NOT nest arrays and objects more than 64 levels deep,
   counting the file's top-level value as level 1.
2. A validator MUST accept files up to that depth, and MUST report a
   deeper file with a new parse-stage error, `json.too-deep`.
3. A file that is too deep and also breaks another rule of spec 3.1
   may be reported with either code. Depth can be measured on the
   text, before or while parsing, so a validator never has to build a
   value deeper than the limit.

*Why:* RFC 8259 Section 9 lets a parser "set limits on the maximum
depth of nesting", and parsers differ. Before this decision the
reference validator's answer depended on the Python version: Python
3.11's parser reported `json.parse-error` at 1000 levels, Python
3.12's accepted several thousand but not 20,000, and the Java
implementation accepted 20,000. So a deeply nested extension value
could be valid in one validator, or one installation, and invalid in
another. I-JSON (RFC 7493) sets no depth limit, so D34 did not settle
it. The core needs at most 5 levels (file, `links`, link, `ambiguity`,
`dependsOn`), so 64 leaves room for extension data.

### D46. What a validator that reports every error reports

Decided 2026-12-19, accepting proposal P13 of the sixth consistency
review. Refines D15 and D36.

A validator may stop at the first error or report all of them (spec
12.1). For one that reports all of them:

1. **Cycles.** A model whose includes contain a cycle is invalid. The
   validator reports `include.cycle` at least once, at the location
   spec 9.4 gives for one of the cycles. Which other cycles it reports
   is not specified, and a `multi-fault` conformance case contains at
   most one cycle.
2. **Hash pins on broken files.** A pin is checked only when the
   included file passed the `parse` and `schema` stages.
3. **Duplicated IDs.** Within each collection, model-stage checks use
   only the first definition of an ID, in the order of spec 9.5. Later
   definitions get only `model.duplicate-id`.

*Why:* without these, two correct validators that report every error
could give different lists for the same model, and no `multi-fault`
case could cover these situations. Item 1 stops short of naming every
cycle, because that would force every validator to use the same graph
search. The reference validator already did items 2 and 3.

### D47. Model hashes in the conformance suite

Decided 2026-12-19, accepting proposal P14 of the sixth consistency
review. Refines D15.

1. `case.json` may give `expect.hash`: the model's identity (spec
   11.2), only for a case expected to be valid.
2. The result protocol may give `hash`: the identity of a valid model,
   or `null`.
3. A runner compares the two only when both are present, so an
   implementation that does not hash models is unaffected (spec 13.2
   does not require hashing).
4. Every valid case in the suite gives `expect.hash`.

*Why:* the hash is how two tools agree that they hold the same model
version (D24). Before this decision canonicalization was tested only
indirectly, through include hash pins (cases tagged
`canonical-bytes`).

### D48. Codes and clause names freeze at 1.0, not at 0.1

Decided 2026-12-19, accepting proposal P15. Refines D35 and the
stability rule of [conformance-suite-design.md](conformance-suite-design.md)
(design principle 10).

1. Before 1.0, a release may rename or remove an error code, a
   warning code or a clause name, as it may change anything else
   (D29.6).
2. Even before 1.0, a name is never reused with a different meaning,
   so an old report or test case is never misread.
3. Each rename or removal is listed in the changelog and in the spec
   of the release that makes it, in a table giving the old name, the
   new name or "removed", and the version.
4. From 1.0 on, a name is never renamed and never reused.
5. Conformance case IDs follow the same rules.

*Why:* without outside reviewers, releasing 0.1 would have made its
unreviewed names permanent, although the format itself may still break
before 1.0. This makes the cost of releasing 0.1 without review small:
reviews can come from people who use the release, and a bad name can
still be fixed. Item 2 keeps what matters most for old reports and
test results: a name means one thing forever. Tools that read reports
from several versions can map old names with the table of item 3. The
cost is that tools written against 0.x may need updating when a name
changes, which D29.6 already allows for everything else.

### D49. Polarity is a property of each link's mechanism

Decided 2026-12-19, accepting proposal P16 (from the practitioner and
researcher cold reads). Refines D8 and D19.

1. A link's polarity is the direct effect of the source on the target
   through that link's mechanism, with the target's other inputs,
   parallel links included, held fixed. Parallel links of opposite
   sign do not contradict each other; the specification defines no net
   effect of one node on another.
2. A link whose target responds in one direction only (a ratchet)
   takes the sign of the response it has; the asymmetry is described
   in `mechanism` or `description`.
3. An effect that reverses over time ("worse before better") is
   recorded as parallel links, each with its own sign and delay.
4. A missing link claims nothing: a model does not say that no other
   influence exists.
5. The spec's Appendix A example is reworked so that crowding is its
   own node with its own balancing loop, and the long delay sits on a
   link where it makes sense.

*Why:* read as the total effect of X on Y, the old wording contradicted
parallel links of opposite sign, which D8 allows and spec 7.5
recommends, and the spec's own example had such a pair. Practitioners
already read parallel links as separate mechanisms. Nothing in the
schema or in validation changes.

### D50. Moderators on any link

Decided 2026-12-19, accepting proposal P17 (from the expressiveness
review and the practitioner and researcher cold reads). Refines D19.

1. A link MAY carry `moderatedBy`, an array of unique node IDs: the
   variables whose level changes the size of the effect, whatever the
   link's polarity. Each ID must name a node in the resolved model;
   otherwise `link.moderated-by-unknown-node` is reported, with a
   pointer to the array item.
2. Ambiguity reason `interaction` means that the *sign* depends on
   another variable, named in `dependsOn`.
3. Ambiguity reason `regime-dependent` means that the sign depends on
   the level of the link's own source or target, as in an inverted U.

*Why:* to name a moderating variable, a link had to become
`"ambiguous"`, losing a known sign and making every loop through it
unverifiable. Moderation that keeps its sign is the common case.
Items 2 and 3 remove the overlap between the two reasons. Interaction
effects beyond naming the variables stay deferred.

### D51. Order-free arrays hash the same in any order

Decided 2026-12-19, accepting proposal P18 (from the standards cold
read). Refines D32.18.

1. Flattening sorts the items of `roles`, `tags`, `sameAs`,
   `dependsOn` and `moderatedBy`, comparing strings by UTF-16 code
   units, as RFC 8785 sorts keys.
2. Flattening omits a loop's `"polarity": "unknown"`, which means the
   same as no polarity (spec 8.5).
3. `authors` keeps its order, which records credit. So do `evidence`
   and a loop's `links`.
4. Include hash pins are unchanged: they are computed over a file's own
   canonical form, not the flattened model (spec 9.4).

*Why:* these arrays hold unique items whose order means nothing, so
two documents that mean the same thing should have the same identity.
Doing this before any tool stores hashes costs nothing.

### D52. No control characters in include paths

Decided 2026-12-19, accepting proposal P19 (from the implementer cold
read). Refines D39.

The include-path pattern rejects every character of Unicode category
Cc: U+0000–U+001F and U+007F–U+009F. The old pattern rejected only
U+0000–U+001F, although the prose already said "no control
characters".

*Why:* the prose wins over the schema (D27), and no sensible file name
contains these characters.

### D53. The language of a model's text

Decided 2026-12-19, accepting proposal P20 (from the practitioner cold
read).

`metadata` MAY have `language`, a BCP 47 language tag (RFC 5646) for
the language of the model's labels and descriptions. The schema checks
only its general shape: subtags of one to eight ASCII letters or
digits, separated by `-`, the first made of letters. Validators need
not check tags against the language subtag registry, and tags are
compared without regard to case, as RFC 5646 section 2.1.1 says.
Labels in several languages stay deferred.

*Why:* translated workshop models are routine, and a tool that cannot
tell the language of the labels cannot show or search them properly.
Adding one optional member now is cheap; retrofitting it once tools
exist is not.

### D54. A file that exists but cannot be read

Decided 2026-12-19, accepting proposal P21 (from the implementer cold
read).

A new error code, `include.unreadable`: an include path names a file
(or passes through a directory) that the validator finds but cannot
read, for example for lack of permission or because of an I/O error.
It is reported like `include.not-found`, in the including file with a
pointer to the include entry. The conformance suite cannot test it
portably, so it is listed as not covered.

*Why:* telling a user that a file they can see does not exist sends
them looking for the wrong fault.

### D55. Keeping named loops through edits, and recording a disputed sign

Decided 2026-12-19, accepting proposal P22 (from the researcher and
practitioner cold reads). Refines D10.

1. A tool that splits, merges or re-routes a link SHOULD update every
   named loop that uses the link (spec 13.3).
2. Spec 8.1 says, informatively, how hand edits break a loop and that
   the loop's ID survives the repair.
3. Spec 7.4 says, informatively, how to record a sign that
   stakeholders dispute: `"unknown"` with `provenance.status:
   "disputed"`, or parallel links each marked disputed, until variants
   exist.

*Why:* inserting a variable on a link is the most common CLD edit, and
loops listed by node IDs would break under it too (D10), so the fix
belongs in tools. SHOULD rather than MUST, because a tool that does not
offer such edits has nothing to do.

### D56. Names settled before 0.1.0

Decided 2026-12-21, answering the naming findings N1–N12 of the
standards cold read ([cold-reads/standards.md](cold-reads/standards.md)).
Refines D19, D35 and D48.

1. The error code `model.dangling-reference` is renamed
   `link.unknown-endpoint`, like the other codes for a reference that
   does not resolve (`loop.unknown-link`,
   `link.depends-on-unknown-node`). Its three cases are renamed with it
   (N2).
2. The warning code `link.opposing-mechanisms` is renamed
   `link.opposing-mechanisms-unsplit`, so it names the condition
   warned about, not only the `reason` value (N5).
3. The clause name `validation.order` is renamed `validation.id-order`:
   the clause defines how IDs are ordered, not the order of a report
   (N10).
4. A code's first segment names what the rule is about, not its stage,
   which the code tables give separately (N3, spec 12.8).
5. A code never changes between error and warning; a change of
   severity takes a new code (N7, spec 12.8).
6. A clause that later needs splitting keeps its name for one of its
   rules, and the others get new names, so a split is not a rename
   (N12, spec 12.8).
7. Not changed: `schema.invalid` stays one code (N1);
   `link.ambiguity-without-ambiguous` and `json.not-i-json` stay (N4);
   the reserved `view.*` and `analysis.*` codes stay (N6, D26); clause
   names keep their present grammar (N8, N11); `element.provenance`
   stays (N9).

*Why:* renames are cheapest now. From 0.1.0 on, each one costs early
adopters something, and from 1.0 on they are not allowed (D48). Only
the names that mislead were changed. `schema.invalid` stays one code
because JSON Schema libraries disagree on which failure to report
first, so finer codes would make implementations differ on the same
file. Rewriting the clause names to one grammar would rename most of
them for consistency alone. `element.provenance` is accurate, because
provenance applies to both nodes and links.

### D57. Delay is measured against the problem's time horizon

Decided 2026-12-21, answering the practitioner cold read
([cold-reads/practitioner.md](cold-reads/practitioner.md), finding 13
under "Unclear text"). Refines D1 and D23.

1. A link's `delay` is `true` when the causal effect takes significant
   time compared with the time horizon of the problem the model
   addresses, not compared with the other links in the model (spec
   7.6).
2. `delayDetail.magnitude` (`short`, `medium`, `long`) is judged
   against the same time horizon.

*Why:* system dynamics teaching measures a delay against the time
horizon of the problem. Measured against the other links, a model in
which every link is slow would have no delayed links, and the
magnitudes would have no stated reference. Delay is an annotation that
never affects validity, so no model changes validity.

### D58. Seven cold-read findings settled before 0.1.0

Decided 2026-12-21, answering the last findings of the cold reads that
were awaiting decision ([cold-read-review.md](cold-read-review.md)).
Refines D18.3, D23, D27, D32.1, D32.5 and D47.

1. **Authority** (standards A4). The order is: the prose; then, where
   the prose is unclear, the conformance suite, until the prose is
   fixed; then the JSON Schema. A case that contradicts clear prose is
   a defect in the suite (spec 2.1, 13.4).
2. **Patterns are the whole rule** (A3). In 0.1, a URI or date that
   matches its pattern is valid and conforming, so `2026-02-30` is
   both. A later version may add stricter checks under new codes
   (spec 3.8, 4.2).
3. **Flattening and identity are a further conformance class**
   (A18). A conforming validator checks validity; one that also
   flattens and hashes every valid model can claim the class
   "flattening and identity", which the suite's expected flattened
   models and hashes test (spec 13.2, 13.4).
4. **"Unchanged" extensions** (A12) means an equal JSON value: the same
   members and array order, numbers compared as doubles. Whitespace,
   number formatting and member order may change (spec 10.3).
5. **Fetching** (A16). Validators must not fetch `sameAs` URIs or
   evidence references; other tools may open one when their user asks
   (spec 4.3, 7.8). This relaxes D23's "never fetched" for tools.
6. **Archetype roles** (practitioner Q3.4). Until analysis documents
   exist, they can be written as extension roles; a later version will
   say how to move them (informative note in spec 6.3).
7. **Imported loops** (researcher Q5). A tool that imports a named loop
   SHOULD derive its polarity from its links, and keep an imported
   polarity only if it agrees or the user confirms it (spec 13.3).

*Why:* each removes a contradiction or a gap the reviewers found,
choosing the reading the validators and suite already follow where
there is one. The authority order makes the suite a stopgap, not a
second source of rules. Calling `2026-02-30` "not conforming" while no
validator could report it made validity and conformance disagree.
Both implementations flatten and hash, but a validator that only
checks validity, such as an early Lean one, is still useful.
Byte-for-byte preservation is beyond most JSON libraries. A validator must not
reach the network (13.2), but an editor that cannot open a cited
source on request would be worse for users and no safer. Archetype
roles are already written as extension roles in practice. Hand-typed
loop polarities from other tools are a common source of mismatches.

### D59. The JSON Schema at a stable address

Decided 2026-12-21, accepting the proposal in pull request #21.
Refines D29.5.

1. The JSON Schema of spec version `X.Y` has the `$id`
   `https://w3id.org/cldif/schema/X.Y`, and is published there. The
   0.1 schema's `$id` changes from `urn:cldif:schema:0.1`, which no
   tool could fetch.
2. w3id.org redirects the address (HTTP 302) to a copy on the
   project's GitHub Pages site,
   `https://badass-data-science.github.io/cldif/schema/X.Y/cldif.schema.json`.
   If the hosting moves, only the redirect changes.
3. A workflow (`.github/workflows/pages.yml`) builds the site from the
   final release tags only, taking each version's schema from the
   newest final tag that holds it. Pre-releases are not published.
4. A version's address always serves the schema of its newest final
   release. A schema fix within a version (a defect, since the prose
   wins, D58) replaces it at the same address.
5. Documents do not name their schema: the core is closed (spec 3.5),
   so a `"$schema"` member is `schema.invalid`. Editors find the schema
   by file name instead, through a SchemaStore catalog entry for
   `*.cldif.json`, submitted after 0.1.0.

*Why:* a URN names the schema but cannot be fetched, so other
validators and editors must copy it out of the package. A GitHub Pages
address alone would break if the organization or repository were
renamed; w3id.org is a free, permanent redirect service run by the W3C
Permanent Identifier Community Group, and its redirect can be pointed
elsewhere without changing the address. A domain of the project's own
would also work but costs a yearly fee and lapses if not renewed.
Checked 2026-12-21: w3id.org requires the target to be live over HTTPS
before its pull request and a maintainer contact with a GitHub
username, and recommends 302 over 301
(<https://github.com/perma-id/w3id.org>,
<https://docs.w3id.org/guides/create-an-id>,
<https://docs.w3id.org/guides/htaccess>). SchemaStore accepts a
catalog entry pointing to a self-hosted schema, but recommends draft-07
and says later drafts are "not yet recommended"
(<https://github.com/SchemaStore/schemastore/blob/master/CONTRIBUTING.md>),
so editor support for a draft 2020-12 schema may be partial.

### D60. View documents for 0.2

Decided 2026-12-25, accepting every recommendation in
[views-design.md](views-design.md) (questions V1–V13). Refines D13.10
and D21. Refined by D61 (details settled while drafting) and D63 (details settled after the cold reads).

1. **Kind** (V1). A view has a top-level `"kind": "view"`. A file
   without `kind` is a model, so every 0.1 model stays valid. View
   files SHOULD be named `*.cldif-view.json`, so that editors matching
   `*.cldif.json` do not check them against the model schema. Analysis
   documents (0.3) will use `"kind": "analysis"`.
2. **Model reference** (V2). `"model": {"path": …, "hash": …}`. The
   path follows the include-path rules (spec 9.3), with the view's
   directory as the root directory. The optional `hash` pins the
   model's identity (spec 11.2); if it no longer matches, a validator
   reports the warning `view.model-changed`. URIs are not allowed.
3. **One view per file** (V3). A set of views is a directory.
4. **No includes** in 0.2 views (V4). This settles D13.10 for 0.2.
5. **No `include` selects the whole model** (V5); `exclude` subtracts
   from it.
6. **Style properties** (V6), the fixed set of D21.4:

   | Applies to | Property | Values |
   |---|---|---|
   | nodes | `shape` | `plain`, `box`, `ellipse` |
   | nodes, links | `color` | `#rrggbb` |
   | nodes, links | `emphasis` | `normal`, `strong`, `muted` |
   | links | `curvature` | number from −1 to 1; 0 is straight |
   | nodes | `label` | a display label for this view (item 7) |

   No property hides polarity, delay or a loop icon. Tools may add
   more through extensions (spec 10).
7. **Display labels** (V7). A view may give a node a shorter label,
   for display only. Tools should make the model's label available,
   for example on hover or in a legend.
8. **Marks are always shown** (V8). Every link a view draws shows its
   polarity and delay. This applies D1 to views.
9. **Positions** (V9). `positions` is keyed by node ID, each
   `{"x": …, "y": …}` in abstract units with `y` increasing downward;
   `loopPositions` is keyed by loop ID. Numbers are finite and may be
   fractional. Items without a position are placed by the tool. Ghost
   nodes are positioned by their node ID. There are no link waypoints.
10. **New codes** (V10): the warnings `view.model-changed` (item 2)
    and `view.empty` (the view selects nothing). No code for a style
    rule that matches nothing.
11. **Conformance** (V11). The suite tests view validation by code, as
    for models, and gives each valid view case its expected selection:
    the node and link IDs, the ghost nodes, and the loops whose icons
    are drawn. It does not test drawing.
12. **Versions** (V12). Views require `"cldif": "0.2"`. A 0.2 view may
    point to a model whose files say `"0.1"` or `"0.2"`, and a 0.2
    validator accepts both. Model documents do not change in 0.2.
13. **Reveal steps stay deferred** (V13, D21.7).

*Why:* each choice keeps 0.2 small and keeps views from changing what
a model means. A `kind` member is something a validator can trust, and
the separate file extension keeps editors from applying the wrong
schema. A changed model usually leaves a view useful, so it warns
rather than fails. One view per file, without includes, gives each
view its own identity and history at no cost in complexity. Hiding
signs would let a picture make a different claim from its model, which
is the problem CLDIF exists to solve. Testing selection rather than
pictures makes D21's set rules exactly testable across
implementations without standardizing a renderer.

### D61. Details of view documents, settled while drafting 0.2

Decided 2026-12-25, accepting the readings the working draft
[spec/cldif-0.2.md](spec/cldif-0.2.md) proposed for questions Q43–Q52
of its Appendix B. Refines D21 and D60. Refined by D63.

1. **Models have no `kind`** (Q43). A 0.2 model file is a 0.1 model
   file with a different version string; `kind` is for views and,
   later, analysis documents (spec 3.3, 14.1).
2. **View metadata** (Q44): an optional `metadata` object with optional
   `title` and `description` (spec 14.2).
3. **A bad model path** (Q45) is reported with the include codes,
   `include.not-found`, `include.outside-root` and
   `include.unreadable`, in the view file at `/model/path` (spec 14.3).
4. **One member per selector** (Q46). Combinations come from `include`
   minus `exclude` (spec 14.4).
5. **Links between selected nodes are drawn** (Q47), whether or not
   the view included them, unless an `exclude` selector matches them
   (spec 14.4).
6. **No ghost of an excluded node** (Q48). Its boundary links are not
   drawn (spec 14.5).
7. **Partial loops and icons** (Q49). `view.partial-loop` is reported
   only for loops the view names, in a `loops` selector or in
   `loopPositions`. A loop through a ghost node gets no icon (spec
   14.6).
8. **Style rules** (Q50) apply in array order, a later value
   replacing an earlier one; `elementStyles` applies last; a property
   set on an element type it does not apply to is ignored (spec 14.7).
9. **Curvature** (Q51). The curve's midpoint lies `|curvature|` times
   half the link's length off the straight line, to the left of the
   direction from source to target (with `y` increasing downward) when
   positive. The curve's shape is up to the tool (spec 14.8).
10. **References and unused positions** (Q52). Every ID a view names,
    in a selector, `elementStyles`, `positions` or `loopPositions`,
    that does not exist is `view.unknown-reference`.
    `view.unused-position` also covers loop icons that are not drawn
    (spec 14.9).

*Why:* each reading is the smallest one that makes the draft's rules
complete and testable. Keeping `kind` off models keeps 0.1 and 0.2
model files interchangeable. Reusing the include codes keeps one code
per fault, wherever the path appears. Single-member selectors and
ordered rules can be extended later without breaking 0.2 views, while
specificity or combined selectors could not be taken back. Drawing the
links between selected nodes is what a reader expects of a diagram of
those nodes. Warning only about loops the view names keeps a view of
part of a large model from reporting every loop it cuts. A defined
curvature lets two tools draw the same view alike.

### D62. A view's model path must name a model file

Decided 2026-12-25.

If the file a view's `model.path` names has a `kind` member, so that it
is a view or another kind of document and not a model, a validator
reports the include-stage error `view.model-not-a-model`, in the view
file, with the pointer `/model/path`, and checks nothing further. It is
checked after the named file passes the `parse` stage and its `cldif`
member is checked (spec 3.3), before any schema is applied to it.

*Why:* without a rule, a view naming another view would be checked
against whichever schema its `kind` selects, and pass or fail for
reasons unrelated to the fault. One code for the one fault, located
where the mistake is made, tells the author what to fix.

### D63. Views: details settled after the 0.2 cold reads

Decided 2026-12-26, choosing among options from the cold reads of the
0.2 draft ([cold-read-review-0.2.md](cold-read-review-0.2.md)).
Refines D60 and D61.

1. A view's identity is computed from its normalized form: empty
   optional arrays and objects are removed at any depth (never inside
   an extension namespace's value), and so is `"boundaryLinks":
   "hide"`, the default. A style rule's `style` is kept even when
   empty. Nothing is sorted, since style rules are ordered (spec
   14.12).
2. A link whose two ends are both outside the selected nodes is never
   drawn, even when both ends are ghosts. A view shows its selection
   and one step beyond it (spec 14.5).
3. An `idPrefix` string may be empty; `""` matches every node and
   link. The 0.2 schema, which required non-empty strings, follows the
   prose (spec 14.4).
4. The view's directory stays the root directory, so a view lives in
   its model's directory or above it. A view in a sibling directory
   such as `views/` cannot name its model; this may be revisited if
   users need it (spec 14.3).
5. A display label SHOULD name the same variable as the model's
   label, typically in a shorter form (spec 14.10). A validator cannot
   check this, so there is no code.
6. A style rule may have an optional `description`, free text saying
   what the rule shows, so that tools can build a legend (spec 14.7).

*Why:* (1) spec 3.9 says an empty value means the same as no value,
and model identity already follows that (D51); a view's identity
should too, or two views that mean the same would differ. Style rules
are ordered, so sorting would change meaning. (2) Drawing links among
ghosts would pull in structure the view did not select, and repeat at
every step out; saying so in the spec and the example is enough to
stop a reader taking the gap for a missing link. (3) A selector that
matches everything makes "mute all, then emphasize one loop" possible
without a new member; the prose already allowed `""`. (4) Confining a
view's model to the view's directory keeps the safety rule for
includes (D39) without a second notion of root; projects that keep
views apart have not been seen yet. (5) A display label that names a
different variable makes the drawing claim something the model does
not, the harm D60.8 forbids for polarity marks. (6) A legend needs to
say what a color means, and a free-text field costs nothing; leaving
it to extensions would let each tool invent its own.

## Proposed (awaiting decision)

None at present. Deferred items are listed in
[risk-assessment.md](risk-assessment.md).
