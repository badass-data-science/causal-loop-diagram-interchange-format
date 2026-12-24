# Prior art: existing formats for exchanging causal loop diagrams

Review dates: 2026-12-19 (first and second pass). Status: source material
for a paper. Each finding is tagged with how it was checked:

- **[V]** verified directly against the primary source (spec text, official
  docs, source code, or arXiv abstract page), with location given.
- **[D]** stated in official documentation or a paper's body text, read
  through a summarizing fetch rather than in the raw text; believed
  accurate, re-check before citing.
- **[K]** background knowledge, not re-checked in this review; must be
  verified before citing.
- **[U]** unverified or inferred; must be checked before publication.

The provenance of every source (URL, commit, SHA-256 of the copy read)
is listed at the end. Design decisions taken in response to this review
are recorded separately in [design-decisions.md](design-decisions.md).

## Goal this review serves

A JSON standard an organization can use to **formalize, track and
version** CLD models, which later supports **rigorous computation**, and
which **scales to hundreds or thousands of nodes and edges**. The
question for each format: what does it get right, and what gap would a
new standard fill?

## System dynamics and CLD tools

### XMILE 1.0 (OASIS Standard, December 2015)

An open, vendor-neutral XML standard for system dynamics (stock-and-flow)
models.

- **CLD support is incidental, and polarity is a display attribute.**
  [V] Section 6.1.6 defines `polarity="+ | - | none"` (default `none`)
  and `delay_mark="true|false"` (default `false`) as attributes of the
  `<connector>` display object. The spec describes polarity as "drawn as
  a symbol at the end of a connector arrowhead". Connectors live inside
  `<views>`, so **polarity and delay are properties of the drawing, not
  of the model**. A model with no views, or two views that disagree, has
  no well-defined polarity.
- **No loop objects.** [V] Searching the full spec text for "loop"
  finds only macro and iteration material; there are no loop,
  loop-identifier or R/B-marker objects.
- **No CLD view type.** [V] Section 5.1: view types are `stock_flow`
  (the default), `interface`, `popup`, or vendor-specific.
- **Equations are optional, so CLD-only variables are legal.** [V]
  Section 4.1: "If the intent is to simulate the model, the equation is
  also required."
- **Model and views are separated well.** [V] Section 5 places `<views>`
  inside `<model>`, with display objects linking to model variables by
  `name`. Display objects referenced elsewhere need a `uid` [D].
- **Identity is the normalized name.** [V] Section 3.2.2.2: names are
  case-insensitive, and space, non-breaking space, newline and `_` are
  equivalent. Renaming a variable changes its identity.
- **Modularity and metadata are strong.** [V] Submodels and modules with
  qualified names (3.7.4, 4.7), macros (4.8), file includes (2.11), and a
  header with vendor, product, version, author, created/modified dates
  and an RFC 4122 `uuid` (2.2).
- **Per-variable docs and units.** [V] Documentation (3.3.5), unit
  equations (3.3.6).

### Stella (isee systems)

The commercial SD tool most closely associated with XMILE. It has a
dedicated CLD mode.

- **A separate CLD document type.** [D] "use the New CLD command on the
  File Menu", which opens a CLD window, "a much simplified interface
  relative to the Model Window". In a CLD, "stocks aren't distinguished
  from other elements; everything is simply represented by its name".
  CLDs can also be drawn inside a regular model, using modules or delay
  converters.
- **Polarity is optional, `+` or `-`.** [D] Set by right-clicking a
  connector. A display option, "Use lettered polarity(s/o)", shows s/o
  instead. The help pages don't say whether polarity is stored as model
  or display data [U].
- **Loop polarity is computed, with an explicit "Unknown" type.** [D]
  The CLD Loops panel lists loops with type "Balancing, Reinforcing,
  Unknown", computes polarity "based on the polarities of the
  connectors", is "updated automatically as you edit your CLD", and
  "does not require any simulation". Loops are reported across nested
  modules.
- **Loop labels are named loops stored with their members.** [D] A loop
  label stores its inner text (usually R or B), rotation direction,
  name, "the variables and connectors" of the loop, and documentation.
  This is the closest existing precedent for **named loops as stored,
  checkable objects**. Note that it stores connectors as well as
  variables.
- **No delay marks found** in the CLD help pages read; the only delay
  construct mentioned is the "Delay Converter" [D]. Whether Stella
  supports XMILE's `delay_mark` is [U].
- **No CLD-to-stock-and-flow conversion found.** [D] "CLDs do not have
  options to control simulation." Model loops can be copied into a CLD
  window by copy-paste.
- **File format for CLDs is undocumented** in the pages read [U]: it is
  likely XMILE with isee extensions, but this needs checking against a
  saved file.

### Vensim `.mdl` (Ventana Systems)

A proprietary text format whose sketch section is partly documented.

- **Polarity is a display character on a sketch arrow.** [D] Arrow
  record `1,id,from,to,shape,hid,pol,thick,hasf,dtype,...`, where `pol`
  is "the ASCII code of the polarity character to be displayed with the
  arrow". So polarity is any displayable character, not a defined
  semantic value. Its encoding for `+`/`-` (presumably ASCII 43/45) is
  [U].
- **Delay is a sketch field.** [D] `dtype` "used to indicate the delay
  marking for the arrow"; its values are not documented [U].
- **Model and sketch share one file.** [D] Equations come first, then
  sketch sections separated by a `\\\---///` marker line. Sketch records
  carry pixel coordinates, and the docs say the section is "not intended
  for user modification".
- **Identity is mixed.** [D] Sketch variables reference model variables
  by name. Arrows reference sketch objects by numeric id, which "may
  [have] gaps due to movements and deletions". Whether ids are stable
  across saves is not stated [U].
- **Loop markers are not documented** on the pages read [U]. (They are
  probably stored as comment objects.)
- **Version control is acknowledged.** [D] Vensim 8.2+ documents SVN/Git
  use and recommends saving as `.mdl` with alphabetical equation order.
  Sketch coordinates still make diffs noisy when anything moves [U,
  inference].
- **Multiple views** are supported, one per sketch section [D].
- **Version code** `V300`, shared by Vensim 3–5 [D].

### Insight Maker (Scott Fortmann-Roe)

An open-source, web-based SD and agent-based modeling tool.

- **No polarity or delay marks found.** [D] Links "make two primitives
  ... aware of each other" for equation references. The docs pages read
  mention no polarity attribute, sign, or delay marking.
- **Diagram-only models are common, but CLDs aren't a distinct
  concept.** [D] "many Insight Maker models consist only of the diagram
  itself without a simulation component."
- **Loops are found automatically but not stored.** [D] Tools →
  "Identify Loops" "automatically detects and displays all the feedback
  loops". No R/B labelling or stored loop objects were found.
- **The native format is undocumented.** [D] The successor simulation
  library (github.com/scottfr/simulation) loads Insight Maker exports as
  an opaque text blob, and separately defines **ModelJSON**
  (github.com/scottfr/modeljson), a JSON format for simulation models.
  ModelJSON's treatment of polarity is [U]; not yet read.
- The original repository (github.com/scottfr/insightmaker) is now a
  stub pointing to the simulation library [D].

### Kumu (kumu.io)

A commercial web tool for system and network mapping. It has a JSON
"blueprint" import format.

- **Polarity is a decoration convention on a free-text field.** [V] The
  System Mapping docs offer three ways to show it, and none is a
  semantic field:
  1. typing "same" or "opposite" as the connection's *label*;
  2. typing "same" or "opposite" as the connection *type*, which the
     systems template draws as solid or dashed lines;
  3. typing `+`, `-`, `++`, `--`, `+-` or `-+` as the connection type,
     which adds + or − labels at the "from" and/or "to" end.

  The causal loop template also uses the type values "Adds to / same
  direction" and "Subtracts from / opposite direction" [V, docs line on
  removing them]. One concept therefore has at least four encodings.
- **Delay is a visual decoration.** [V] "Add delay markings" in the
  connection profile, styled with `delay-color`, `delay-position`,
  `delay-visibility` and similar properties.
- **Loops are first-class but curated by hand.** [D] Loops are an item
  type, and a map holds lists of its elements, connections and loops
  [V]. Users build loops by clicking connections. I found no statement
  that Kumu computes loop membership or polarity. The JSON shape of a
  loop is not documented in the blueprint docs [U].
- **Views are well separated, and styled by rules.** [D] Views are
  "a collection of rules" written in a CSS-like language with selectors,
  for example `element { color: scale("net worth", ...) }`. Styling by
  rule rather than per element is the approach that scales to large
  maps.
- **Identity defaults to the label.** [V] Blueprint connections
  reference elements by label. Explicit `id`s are needed only "if you're
  working with multiple elements with the same label".
- **No published schema.** [D] Neither the blueprint nor the full backup
  format has a versioned schema, and the backup format is not accepted
  as a remote blueprint.

### LOOPY v1.1 (Nicky Case, open source)

A playful, browser-based tool for simulating CLDs.

- **The save format is positional arrays.** [V] `Model.js` serializes
  `[nodes, edges, labels, uid]`. A node is `[id, x, y, init, label,
  hue]` and an edge is `[from, to, arc, strength, (rotation)]`. Field
  meaning exists only in code comments, and there is no version field.
- **Polarity is numeric, ±1.** [V] `Sidebar.js` defines the relationship
  slider with `options: [1, -1]`, and `Edge.js` multiplies signals by
  `strength`.
- **Delay and strength are encoded in geometry.** [V] The sidebar text
  says "to make a stronger relationship, draw multiple arrows!" and
  "to make a delayed relationship, draw longer arrows". **Model meaning
  is carried by layout**, the opposite of separating model from view.
- **No loop objects.** [V]
- **The format is mostly URL-safe.** [V] Only `"` and the final `]` are
  percent-encoded, and labels are double URI-encoded.
- **A latent bug.** [V] The optional `rotation` field is never written:
  the guard `dataEdge.f==dataEdge.t` tests properties a positional array
  doesn't have.

### SD-JSON in sd-ai (BEAMS Initiative, University at Buffalo)

The closest existing JSON precedent.

- **Polarity is model-level.** [D] Relationships carry `from`, `to`,
  `polarity` (`"+"`, `"-"` or `""`), an optional `delay` boolean (a
  diagram mark that "changes no equation"), and optional `reasoning`
  and `polarityReasoning`. This is the only format reviewed that
  **records why a link is believed**.
- **Loops live outside the model.** [D] They appear only in a separate
  "feedback" input to an analysis engine, with polarity `+|-|?` and
  optional loop-dominance figures.
- **No layout and no stable IDs.** [D] Variables are keyed by `name`.
- **An API wire format, not a standard.** [D] No versioned schema. It is
  consumed by Stella and CoModel.

### CLD JSON (Dan McCreary's systems-thinking materials)

An informal JSON format used across two open educational sites,
*Systems Thinking* and *Learning Sciences*, each with a vis-network
viewer. Reviewed 2026-12-24 from the GitHub repositories
`dmccreary/systems-thinking` and `dmccreary/learning-sciences` at
pinned commits: both viewers' code, the viewer pages, and all 66
`*-cld.json` files, which hold 35 distinct models once copies are
removed. Every count below comes from a script run over those files.

- **No schema or specification.** [V] The viewer page says each file
  has "`metadata`, `nodes`, `edges`, and `loops` sections", and its
  link "CLD JSON schema reference" leads to an example file, not a
  schema. No file has a `$schema` member. The format is defined by its
  examples and by what the viewers read.
- **Polarity is model data, with two values.** [V] `polarity` is
  `positive` or `negative` on 589 of 590 edges. The other has `none`
  and joins a node of `type` `pullup`, an empty-labeled helper whose
  description is "pullup edge to create balancing loop layout", so a
  drawing aid sits among the model's variables. The viewers in both
  repositories draw a sign with `edge.polarity === 'positive' ? '+' :
  '-'`, so a missing or unknown polarity is shown as negative. There is
  no unknown or ambiguous value.
- **Delay is model data.** [V] `delay` is an object with `present`
  (boolean), `duration` (free text, such as "weeks to months") and
  `description`; 133 of 590 edges have one.
- **Named loops, stated but not checked.** [V] Each loop has an `id`,
  a `type` (`reinforcing` or `balancing`), a `label` and a `path`: a
  list of node IDs, not link IDs. The viewers display the path and
  draw an R or B marker; neither checks it. Across the 35 distinct
  models there are 92 loops. 69 can be checked: their path is closed
  (first node equals last) and each step matches exactly one edge. In
  9 of those 69, the declared `type` disagrees with the link signs by
  the even-or-odd rule. In *Accidental Adversaries*, for example, the
  `undercutting_loop` has two negative links but is declared
  `balancing`. Of the other 23 loops, 9 have open paths, 12 have a
  step with no edge (or more than one), and 2 have no path. This is
  the failure that CLDIF's `loop.closed` and `loop.polarity` checks
  (spec 8) exist to catch.
- **Identity.** [V] Node and edge IDs are strings separate from
  labels, and every edge has one (none duplicated within a file).
  `nodes`, `edges` and `loops` are arrays, not maps keyed by ID.
  Because loop paths list nodes, a path cannot say which of two
  parallel edges it uses; one model has parallel edges.
- **Layout in the model.** [V] Every node and loop has a `position`,
  and edges carry a vis-network `curve`; some files explain the layout
  in prose (`metadata.layout_strategy`). The viewer's "Save Positions"
  downloads a copy of the file with the new layout written in. There
  is no separate view.
- **Analysis and teaching content in the same file.** [V] Beside the
  model, most files hold `leverage_points` (59 of 66), `scenarios`
  (55) and `educational_content` (59). Leverage points and scenarios
  refer to nodes and edges by `target_type` and `target_id`. Metadata
  includes an `archetype` name, `version`, dates, `author` and `tags`.
  CLDIF puts such claims in planned analysis documents (version 0.3),
  apart from the model.
- **No includes and no versioning of the format.** [V] Each file is
  one model; `metadata.version` versions the model, not the format.
- **License.** [V] Both sites are CC BY-NC-SA 4.0, by each
  repository's `docs/license.md`, which would limit commercial reuse of
  the examples.

For CLDIF, this format is the strongest evidence for named loops as
claims that a program checks: a loop list without a checker drifts
from its links. Its per-edge prose (`description`, `strength`, delay
`duration`) and its archetype labels are worth keeping in a converter.
Converting it into CLDIF looks mechanical: loop paths become link IDs
where each step matches one edge, `none` and the helper node need a
decision, and layout and teaching content would go to extensions or
later view and analysis documents. Neither direction has been written
or tested.

## Causal-inference graph formats

### CausalJSON 0.2 (Open Causal, hosted by Utrecht University)

The closest existing format to CLDIF, from the causal-inference side
rather than system dynamics. Reviewed 2026-12-22 from the "Open Causal
Graph Data Standard" page and the 0.1 and 0.2 schemas, read in full.

- **One format for several kinds of causal graph.** [V] Version 0.2
  (August 2026, superseding 0.1 of December 2025) covers DAGs, ADMGs,
  MAGs, PAGs, partially directed graphs, Bayesian belief networks and
  CLDs. `graph.type` is `dag`, `admg`, `mag`, `pag`, `pdag`, `cld` or
  `other`, and "decides how the edges are read, and which edge types
  are legal". CLDs were added in 0.2: 0.1's graph types were `dag`,
  `cyclic`, `undirected` and `mixed`.
- **Sign and delay are model data.** [V] An edge's `sign` is
  `positive`, `negative` or `ambiguous` ("the sign depends on
  context"); an absent `sign` "means it has not been stated". 0.1 had
  `unknown` instead of `ambiguous`, and 0.2 replaced it with the absent
  field. `delayed` is a boolean, "the hash marks on a causal loop
  diagram arrow", with the length in free text. The schema describes
  `sign` as the "sign of the effect in the direction of the arrow",
  with no counterfactual definition like CLDIF's (spec 7.3).
- **A CLD profile, stated but not enforced by the schema.** [V] The
  page's table says a `cld` allows only `directed` edges, expects
  cycles, and requires a sign on every edge. The schema has no
  conditional rules (its only combining keyword is an `anyOf` in the
  author object), so it accepts a `cld` with unsigned or bidirected
  edges. The page lists the rules "checked separately", outside the
  schema: unique node IDs, declared endpoints, no pair both excluded
  and asserted, no edge backwards in time, and acyclicity of a `dag`.
  The CLD profile is not among them. The schema cites a `SPEC.md` for
  "the normative prose"; it was not found on the site or by a GitHub
  search, so whether a validator checks the profile is [U].
- **No named loops.** [V] Neither schema has a loop object, and the
  page does not mention loops beyond cycles being "expected" in a CLD.
  So loop membership, loop polarity and archetypes have nowhere to go.
- **Identity.** [V] Node IDs are stable and separate from labels,
  matching `^[A-Za-z0-9_]{1,64}$` "so that it survives DOT, R and
  Python without quoting". `nodes` and `edges` are arrays, not maps
  keyed by ID, and edges have no ID, so nothing can refer to an edge
  and two parallel edges are told apart only by position.
- **Reasoning per edge.** [V] `justification` (free text) and
  `references` (CURIEs or URLs) on each edge; `strength` is a number on
  the author's own scale, "state the scale in justification", where
  CLDIF's `strength` is `weak`, `moderate` or `strong` (spec 7.7).
- **Considered absences.** [V] `excluded_edges` records pairs "thought
  about and deliberately left out, with the reasoning", asserting that
  no direct relationship exists in either direction. CLDIF has no
  equivalent: a missing link in CLDIF says nothing.
- **Scholarly metadata.** [V] Required `title`, `description`,
  `type`, `created`, `authors` and `license`; authors with ORCID and
  ROR affiliations, SPDX licences, a DOI, DataCite relation types, so a
  record "maps onto DataCite mechanically". Much richer than CLDIF's
  metadata (spec 5).
- **Layout in the same document.** [V] Node `position` and edge
  `curvature` sit beside the model, in a frame named by `graph.layout`.
  There is no separate view document.
- **Closed, single-file, no extensions.** [V] Unknown fields make a
  document invalid, "rather than quietly carrying data the next tool
  will drop", and "version 0.2 has no extension mechanism". There are
  no includes. `$schema` is required and names the version, the
  reverse of CLDIF, where a `$schema` member is invalid (spec 3.5, D59).
- **Published and versioned.** [V] JSON Schema draft 2020-12 at
  `https://opencausal.org/causaljson/0.2/causaljson.schema.json`
  (served as `application/schema+json`), with files named
  `*.causal.json` and listed on SchemaStore. Pre-1.0, "may still change
  in ways that break earlier files". A stricter publication profile
  adds what the platform requires before minting a DOI.

For CLDIF, the lessons are `excluded_edges` (a considered absence is a
claim worth recording) and the citation metadata, both candidates for
a later version, not 0.1. Converting a CausalJSON `cld` into CLDIF
looks mechanical: link IDs would have to be generated, an absent sign
becomes `unknown`, and `justification` has no exact CLDIF counterpart.
The reverse loses named loops, typed ambiguity, includes and
extensions. Neither mapping has been written or tested.

## Generic graph formats

None of these has a sign field or a CLD notion; they matter as
structural precedents.

### JSON Graph Format (JGF)

- **Nodes are a map keyed by ID (v2).** [V] README: in Version 2 (Jan
  2020), "nodes changed from a Array/List to a Map/Dictionary", "the Map
  key being the node identifier". The v2 schema (draft-07) gives
  `nodes` as an object with `additionalProperties` of node type. The
  schema's `$id` says `v2.1` while the README says Version 2 [V].
- **Edges stay an array** with `id`, `source`, `target`, `relation`,
  `directed`, `label`, `metadata`; only `source` and `target` are
  required [D]. Directed and undirected hyperedges were added in 2021
  [V].
- **No signs, no visual data, no includes.** [D] A sign would have to go
  in the free-text `relation` or in `metadata`. Multiple graphs go in a
  `graphs` array in one document.
- **A registered-style media type**, `application/vnd.jgf+json` with a
  `profile` parameter pointing to the schema [D].
- Not a standards-body specification; a community JSON Schema [D].

### GraphML

- **Typed attributes through `<key>`/`<data>` declarations**, a
  per-graph `edgedefault` (directed or undirected), parallel edges,
  nested graphs, ports and hyperedges, with an XML Schema [K]. Layout is
  added through tool extensions such as yFiles/yEd's [K]. No signed
  edges or include mechanism [K]. (The primer could not be fetched at
  graphml.graphdrawing.org because of a TLS certificate mismatch; it
  needs re-checking from an alternative host.)

### GEXF 1.3 (Gephi)

- **Visual data in a separate namespace.** [D] The viz module "is an
  extension using a different namespace" (`http://gexf.net/1.3/viz`),
  holding color, position, size and shape. This is the cleanest
  model/view separation among the generic formats.
- **Explicit IDs; parallel edges via `kind`.** [D] 1.3 makes edge `id`
  optional and adds a `kind` attribute "to support multi-graph".
- **Time-varying graphs.** [D] `mode="static|dynamic|slice"`, spells,
  timestamps and intervals on nodes and edges. Relevant to versioning:
  GEXF models change over *time*, not over *revisions*.
- **No signs, no includes.** [D] Edge `weight` is the only numeric edge
  value. XML Schema and RelaxNG grammar published on gexf.net [D].

### Cytoscape.js elements JSON

- **Data separated from position and style.** [D] Each element has a
  `data` object (with mandatory string `id`, and `source`/`target` for
  edges), plus optional `position`, `classes` and `style`. Stylesheets
  "separate presentation from data", and per-element `style` is
  discouraged.
- **Compound nodes** through `data.parent` [D].
- **A library format**: no schema, no signs, no includes [D].

## Recent research

### CaLMo (Lahass et al., JSERD 2026; arXiv:2612.01884)

"A Causal Loop Diagram supporting tool to bridge System Thinking and
Software Engineering." Thiago Felippe Neitzke Lahass, Júlia de Souza
Borges, Amanda B. Apolinário, Paulo Sérgio dos Santos Júnior, Monalessa
P. Barcellos. arXiv v1, 1 Dec 2026; published in the Journal of Software
Engineering Research and Development 14(1), DOI 10.5753/jserd.2026.7727
[D].

- **Motivation matches ours.** [V, abstract] "CLDs are typically created
  with generic diagramming tools that treat diagrams as drawings", which
  places "the responsibility for consistency checking and pattern
  recognition on modelers". CaLMo "treats CLDs as structured models,
  ensures conformance with basic modeling rules, and automatically
  identifies reinforcing and balancing feedback loops ... and detects
  instances of eight core archetypes".
- **Archetypes as first-order rules over structure.** [D] One logical
  pattern per archetype (Kim and Anderson's eight: Fixes that Fail,
  Shifting the Burden, Limits to Success, Drifting Goals, Growth and
  Underinvestment, Success to the Successful, Escalation, Tragedy of the
  Commons). The engine "matches only canonical patterns", and results
  are "candidates" needing human validation. This supports the earlier
  assessment that structure alone can only nominate archetype
  candidates.
- **Integrity rules.** [D] Rules IR01–IR07, including a ban on
  contradictory polarities between the same source and target.
- **No delays, no interchange.** [D] Delay representation "is not
  addressed by CaLMo current version"; "CaLMo currently does not provide
  interoperability"; models are stored in PostgreSQL, not a file
  format. The paper's related-work table describes LOOPY's exchange as
  proprietary rather than a standard format.
- Code and data: Zenodo DOI 10.5281/zenodo.18808573; documentation
  figshare DOI 10.6084/m9.figshare.31290505 [D].

### Compositional System Dynamics (Li, Patterson, Mabry, Osgood; arXiv:2509.18475)

"Compositional System Dynamics: The Higher Mathematics Underlying System
Dynamics Diagrams & Practice." Xiaoyan Li, Evan Patterson, Patricia L.
Mabry, Nathaniel D. Osgood. arXiv v1, 22 Sep 2025; venue not stated
[D].

- **CLDs as data with mathematical structure.** [V, abstract] Diagrams
  including CLDs "are formulated as categorical constructs", encoded "as
  data using attributed C-sets", with "structured cospans, pushouts,
  pullbacks, and functor mappings" supporting "modular composition" and
  "structure-preserving mappings between diverse diagram types".
- **Signed categories for polarity.** [D] Section 2.8.1, "Representing
  CLDs Using a Signed Category": the polarity of a path is the product
  of its link polarities. Loops are found by matching induced polarity.
- **Composition by gluing along shared interfaces.** [D] Pushouts glue
  diagrams together. This is the mathematical counterpart of splitting
  a model across files and joining them on shared nodes.
- **Tooling.** [D] StockFlow.jl and Catlab.jl (AlgebraicJulia),
  ModelCollab and CatColab. No interchange file format is proposed.
- **Gap statements.** [D] "no established, mathematically rigorous
  framework to connect diagrams of distinct type"; existing software
  uses general-purpose data structures that "fail[s] to make explicit
  the underlying mathematical relationships".
- **Relevance:** the most important prior art for the later Lean
  semantics work. An attributed C-set schema for CLDs is close to a
  model document with typed collections, so the JSON schema should be
  designed to map onto one cleanly.

## Comparison

| Concern | XMILE | Stella | Vensim | Insight Maker | Kumu | LOOPY | SD-JSON | CLD JSON | CausalJSON | JGF/GraphML/GEXF |
|---|---|---|---|---|---|---|---|---|---|---|
| Polarity is model semantics | No (view attr) | Unclear | No (display char) | No polarity | No (decoration) | Yes (±1) | Yes | Yes (`positive`/`negative`) | Yes (`sign`) | No sign field |
| Unknown/ambiguous polarity | `none` (view) | "Unknown" loop type | — | — | — | — | `""` / `?` | — (drawn as −) | `ambiguous`; unknown is an absent sign | — |
| Delay is model semantics | No (view attr) | Delay converter only | No (sketch) | — | No (decoration) | No (arrow length) | Yes (as a mark) | Yes (free-text duration) | Yes (as a mark) | — |
| Named loops stored with members | No | Yes (loop labels) | Undocumented | No | Hand-curated | No | Analysis input only | Yes (node paths) | No | — |
| Loop polarity computed | — | Yes | — | Loops found | Not found | — | Supplied by caller | No (9 of 69 disagree) | — | — |
| Model/view separation | Good | Unclear | Same file | Undocumented | Good | None | No view | Same file | Same file | GEXF/Cytoscape good |
| Stable IDs separate from labels | No (names) | Unclear | Partial | Undocumented | Optional | Yes (ints) | No (names) | Yes | Nodes only | Yes |
| Collections keyed by ID | No | — | No | — | No | No | No | No (arrays) | No (arrays) | JGF v2 nodes only |
| Rationale/evidence per link | No | Docs field | No | No | Free fields | No | Yes | Free text | Yes | Metadata only |
| Includes / multi-file | Yes | Unclear | No | No | No | No | No | No | No | No |
| Published, versioned schema | Yes (XML) | Via XMILE | Partial | No | No | No | No | No | Yes (JSON Schema) | Yes (community) |
| Designed for git diffs | No | No | Partially | No | No | No | No | No | Not stated | No |

## Gaps a new standard can fill

1. **Polarity and delay as defined model semantics.** In most formats
   reviewed, polarity is something drawn, not something stated, and no
   format treats delay as part of the model's meaning (SD-JSON comes
   closest, but describes it as a mark that "changes no equation"). A
   standard should put polarity and delay on the link in the model
   document, define what they mean, and allow explicit unknown and
   ambiguous polarity (XMILE's `none`, Stella's "Unknown" loops and
   SD-JSON's `""`/`?` all show the need).
2. **Stable identity separate from labels.** Name-based identity (XMILE,
   SD-JSON, Kumu by default) means a rename looks like a delete plus an
   add, which breaks history and per-element tracking. Opaque, stable
   IDs for nodes **and links** are essential for versioning; link IDs
   are also needed for parallel links, for attaching provenance, and
   for naming loops unambiguously.
3. **Loops as checkable claims.** Stella's loop labels and the
   informal CLD JSON format are the only precedents for named loops
   stored with their members. Stella's sit inside a proprietary tool;
   CLD JSON's are never checked, and 9 of the 69 that can be checked
   declare a polarity their links contradict. A standard can store
   named loops in the model and require validators to check that every
   member exists, that they form a cycle, and that the declared
   polarity holds.
4. **Provenance and evidence per element.** For an organization, "who
   added this link, when, and on what evidence" matters as much as the
   link. Only SD-JSON's `reasoning` fields point in this direction.
5. **Version-control-friendly serialization.** None is designed for
   diffs. A standard can define a **canonical form** (key order,
   ordering of elements by ID, number formatting) so that the same
   model always serializes to the same bytes, and so that a semantic
   diff (node added, polarity changed) is well defined.
6. **A real separation of model and view.** XMILE separates them but
   then puts semantics in the view. LOOPY merges them completely. Model
   meaning must never depend on the view.
7. **Multi-file models.** Only XMILE has includes. None of the JSON or
   graph formats does.
8. **CLDs as a first-class target, with bridges.** A CLD standard should
   stand alone but map cleanly to XMILE (to graduate CLDs into
   simulation models), to generic graph formats such as JGF (for graph
   tooling), and to an attributed C-set schema (for formal work).
9. **An open, versioned, testable specification.** Only XMILE is a true
   standard, and it doesn't cover CLD semantics. The JSON formats have
   no published schema, versioning or conformance tests.

## Scaling to hundreds or thousands of elements

Raw size is not the problem: 1,000 nodes and 5,000 links is a few
megabytes of JSON at most. The real problems are these:

- **Diffs and merge conflicts.** One large file that several people edit
  conflicts constantly. Allow a model to be split into modules across
  files, with includes (XMILE precedent, 2.11), and use a canonical
  layout.
- **Lookups and uniqueness.** Store collections as JSON objects keyed by
  ID (JGF v2 precedent for nodes). JSON parsers don't reliably reject
  duplicate keys, so the validator must.
- **Modularity and namespacing.** Large models need submodels with
  qualified IDs and explicit cross-module links (XMILE modules
  precedent; categorical gluing along shared interfaces in Li et al.).
- **Views over subsets.** A diagram with 1,000 nodes is unreadable.
  Views select a subset of the model (Kumu maps, XMILE multi-view
  precedent), and styling is rule-based (Kumu's selectors, Cytoscape
  stylesheets) rather than per element.
- **Never store all loops.** The number of elementary cycles can grow
  exponentially with model size. Store only named loops; compute the
  rest on demand.
- **Streaming and partial reads** probably don't matter at this size;
  revisit if models reach the tens of thousands.

## Is a new standard needed?

**Yes, with a narrow scope.** The evidence:

- No format reviewed combines model-level polarity and delay, stable
  IDs, checkable named loops, multi-file models and a published schema.
  Each requirement is met somewhere, but never together, and never in an
  open JSON format.
- The closest is CausalJSON 0.2 (reviewed 2026-12-22): an open JSON
  format with a published schema, model-level sign and delay, stable
  node IDs and reasoning per edge. It has no named loops, no includes,
  no edge IDs and no extension mechanism, and its CLD rules are not in
  its schema. It shows the need is real, from the causal-inference
  side; it does not yet meet the requirements that make CLDIF a CLD
  format rather than a causal graph format.
- The informal CLD JSON format (reviewed 2026-12-24) stores sign,
  delay and named loops as data, but has no schema, no unknown sign,
  and loops that nothing checks: in its own examples, 9 of 69
  checkable loops declare the wrong polarity for their links. It shows
  the demand for loops in the data, and the need for a checker.
- The two most recent papers independently identify the gap from both
  ends: CaLMo, from the practitioner side, notes that CLD tools "treat
  diagrams as drawings" and offers no interoperability itself; Li et
  al., from the formal side, note the lack of a rigorous framework and
  propose categorical structure but no file format.
- Organizations using Kumu, LOOPY or general diagramming tools have no
  format that would let them version CLDs in git, review changes, or
  compute on them reliably.

The main risk is adding one more format nobody else uses. Mitigations:
keep the scope to CLDs only (not stock-and-flow, which XMILE covers);
publish converters from the formats above (LOOPY, Kumu blueprints,
SD-JSON, XMILE connectors) so existing models can move in; reuse
conventions from JGF v2 and XMILE rather than inventing new ones; and
ship a reference validator and conformance tests with the first draft.
The organizational need does not depend on wider adoption: even used
internally only, the format solves the versioning and tracking problem.

## Open items before publication

- [ ] Vensim: confirm `pol` values for `+`/`-`, the meaning of `dtype`
      values (including the `64` seen in the docs' example), how loop
      markers are stored, and whether sketch ids are stable across
      saves. Best route: inspect real `.mdl` files and PySD's sketch
      grammar.
- [ ] Kumu: obtain a full JSON backup with loops to document the loop
      schema; confirm whether Kumu computes loop polarity.
- [ ] Stella: inspect a saved CLD file (`.stmx`) to see where polarity,
      loop labels and delay marks are stored, and which isee XMILE
      extensions are used.
- [ ] Insight Maker: read the ModelJSON spec (github.com/scottfr/modeljson)
      and inspect an exported model.
- [ ] XMILE: re-read Section 5.1.3 (uid rules) verbatim.
- [ ] GraphML: verify the [K] claims against the primer from a working
      host.
- [ ] SD-JSON: read the sd-ai engine and evaluation docs for a formal
      schema, if one exists.
- [ ] CaLMo: read the full paper (archetype rules, integrity rules
      IR01–IR07, metamodel figure) and the Zenodo code.
- [ ] Li et al.: read Sections 2.2 and 2.8 in full (CLD schema category,
      signed category, double-categorical structure) before the Lean
      work; check whether Catlab offers a JSON serialization of
      attributed C-sets.
- [x] dmccreary's "CLD JSON" format (found 2026-12-19 while checking
      names): a JSON format with metadata, nodes, edges and loops, from
      a systems-thinking learning site
      (https://dmccreary.github.io/learning-sciences/sims/cld-viewer/,
      https://dmccreary.github.io/systems-thinking/prompts/cld).
      Reviewed 2026-12-24 from the source repositories: see "CLD JSON
      (Dan McCreary's systems-thinking materials)" above. The "schema
      reference" first noted here is an example file; there is no
      schema.
- [x] CausalJSON, the "Open Causal Graph Format" (found 2026-12-21
      in SchemaStore's catalog while preparing the SchemaStore entry,
      D59). Reviewed 2026-12-22: see "Causal-inference graph formats"
      above. The address first recorded here,
      https://opencausal.org/causaljson/, returns 404; the standard is
      at https://opencausal.org/data-standard/. Still open: its
      `SPEC.md`, which was not found.
- [ ] Wider search still not done: CoModel, Vensim's XMILE export,
      PySD, Powersim, and diagramming tools with CLD templates.

## Sources and provenance

All retrieved 2026-12-19, except where a row says otherwise.

| Source | Location | Notes |
|---|---|---|
| XMILE 1.0 spec | https://docs.oasis-open.org/xmile/xmile/v1.0/xmile-v1.0.html | SHA-256 `b8544b18703b64af9ae6d8c962bfaae0f94d0ab87926bba36b0a0a7801b39d1f`; full text searched |
| Stella: Creating CLDs (v3) | https://iseesystems.com/resources/help/v3/Content/03-BuildingModels/Causal_Loop_Diagrams/Creating_CLDs.htm | summarizing fetch |
| Stella: Creating CLDs (v1.4) | https://www.iseesystems.com/resources/help/v1-4/Content/03-BuildingModels/Causal_Loop_Diagrams/Creating_CLDs.htm | summarizing fetch |
| Stella: CLD window | https://iseesystems.com/resources/help/v3/Content/01-The_Stella_environment/CLDWindow.htm | summarizing fetch |
| Stella: Loop label | https://iseesystems.com/resources/help/v3/Content/08-Reference/01-ObjectsAndProperties/02-Annotations/LoopLabel.htm | summarizing fetch |
| Stella: CLD loops panel | https://iseesystems.com/resources/help/v3/Content/08-Reference/02-AnalysisWindows/CLDLoopsPanel.htm | summarizing fetch |
| Stella: CLD style | https://iseesystems.com/resources/help/v3/Content/08-Reference/01-ObjectsAndProperties/06-ModelAndInterface/CLDStyle.htm | summarizing fetch |
| Vensim sketch format | https://vensim.com/documentation/ref_sketch_format.html | summarizing fetch |
| Vensim sketch object detail | https://vensim.com/documentation/24305.html | summarizing fetch |
| Vensim MDL files | https://vensim.com/documentation/_mdl_model_files.html | summarizing fetch |
| Vensim SVN/Git | https://vensim.com/documentation/svn_git.html | summarizing fetch |
| Insight Maker docs | https://insightmaker.com/help, /docs/links, /docs/identifyloops, /docs/share, /docs/diagramming | summarizing fetch |
| Insight Maker repos | https://github.com/scottfr/insightmaker (stub), https://github.com/scottfr/simulation (README) | summarizing fetch |
| Kumu blueprints | https://docs.kumu.io/guides/import/blueprints | summarizing fetch |
| Kumu full docs | https://docs.kumu.io/llms-full.txt | SHA-256 `03f2a6ab8aa419f2a1618a29596c818946ff0e2e54c5acb5d21ce73d7ffc115f`; polarity, delay and style sections read verbatim |
| LOOPY source | https://github.com/ncase/loopy, branch `gh-pages` at `2d8e13f0a006f4024f27ad1712d7f9c2c1ad7cd9` (2019-04-17), `v1.1/js/` | SHA-256: `Model.js` `2942d159…ed69`, `Edge.js` `1c047857…65df`, `Sidebar.js` `0b14615c…0a03` |
| sd-ai README (SD-JSON) | https://github.com/UB-IAD/sd-ai at `ba9cc742085d0f9422ad10cc53d1f3abf6110393` (2026-12-17) | summarizing fetch |
| sd-ai evaluation paper | Schoenberg et al., "How Well Can AI Build SD Models?", arXiv:2503.15580 | search result only |
| JSON Graph Format | https://github.com/jsongraph/json-graph-specification at `758ab3d0275dc2fa96ddfec9a0d0ca2c5f440b99` (2025-12-16) | SHA-256: `json-graph-schema_v2.json` `9d3cd9dd…f258`, `README.md` `135df49f…b244` |
| GraphML primer | http://graphml.graphdrawing.org/primer/graphml-primer.html | not retrieved (TLS mismatch) |
| GEXF | https://gexf.net/, /viz.html, /history.html | summarizing fetch |
| Cytoscape.js elements JSON | https://js.cytoscape.org/#notation/elements-json | summarizing fetch, partial |
| CaLMo paper | https://arxiv.org/abs/2612.01884 (v1); HTML https://arxiv.org/html/2612.01884v1 | abstract page SHA-256 `2809f4ec…fdb2`; body via summarizing fetch |
| CausalJSON standard page | https://opencausal.org/data-standard/ | retrieved 2026-12-22; SHA-256 `31c269f5…77ab`; read in full |
| CausalJSON 0.2 schema | https://opencausal.org/causaljson/0.2/causaljson.schema.json | retrieved 2026-12-22; SHA-256 `12367e7c…75ab`; read in full |
| CausalJSON 0.1 schema | https://opencausal.org/causaljson/0.1/causaljson.schema.json | retrieved 2026-12-22; SHA-256 `8901ed9f…a1fc`; read in full |
| CLD JSON: *Systems Thinking* repository | https://github.com/dmccreary/systems-thinking, commit `ec08c020` | retrieved 2026-12-24; all 62 `*-cld.json` files surveyed by script, two read in full; `docs/sims/cld-viewer/cld-viewer.js` (SHA-256 `ea89e6e2…56b8`) read in full; license in `docs/license.md` |
| CLD JSON: *Learning Sciences* repository | https://github.com/dmccreary/learning-sciences, commit `39f2273e` | retrieved 2026-12-24; all 4 `*-cld.json` files surveyed by script; `docs/sims/cld-viewer/index.md` (SHA-256 `3d6653f5…f34e`) and `cld-viewer.js` (SHA-256 `7365937f…3ec6`) read in full |
| Li et al. paper | https://arxiv.org/abs/2509.18475 (v1); HTML https://arxiv.org/html/2509.18475v1 | abstract page SHA-256 `863ce7ad…132e`; body via summarizing fetch |
