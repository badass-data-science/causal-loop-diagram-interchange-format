# A JSON standard for causal loop diagrams, and checking it with Lean

Notes on three related ideas, and how they fit together:

1. Replace the text-based `.cld` format used by
   an earlier private prototype renderer with a formal JSON schema that could be
   published as a standard, split into a **model** document and a
   **view** (rendering) document.
2. Use **Lean** to validate CLD models, and to detect loops and their
   polarity.
3. Use Lean to identify **system archetypes**.

In short, the JSON schema gives a CLD a precise format, and Lean gives
that format a precise meaning.

## 1. A JSON standard, split into model and view

### Why split it

Mature standards that have both a model and a picture of it usually
keep the two separate:

- **XMILE** keeps the model and its `<views>` apart.
- **BPMN 2.0** has its process semantics, plus a separate Diagram
  Interchange part for the drawing.
- **SBML** keeps layout and rendering in optional packages, outside the
  core model.

The current `.cld` format mixes the two. Colors sit inline on edges
(`Births -> Population: + delay #ff8800`), and a loop line carries both
its node list and an icon color (`loop Growth: Population, Births;
#6a1b9a`). That's fine for a hand-written DSL, but a standard should
pull them apart.

### Proposed layers

- **Model document:** nodes with **stable IDs** separate from their
  labels (today nodes are keyed by their label text, so renaming a node
  changes its identity). Links carry source, target, polarity and an
  optional delay. Plus metadata such as title, version and provenance.
- **View document:** references model IDs and adds positions, colors,
  shapes, curvature, where loop icons go, and theme defaults. One model
  can have many views.
- **Analysis layer (worth considering):** loop names ("R1 Growth"), loop
  polarity and archetype labels. These are *claims about* the model that
  can be computed or checked, so they belong in neither of the other
  two. Today's `loop Growth: ...` line mixes all three layers: the cycle
  (model), the name (analysis) and the color (view).

The `.cld` DSL then becomes a friendly way to write diagrams by hand
that compiles to the JSON, and the renderer reads the JSON.

### Decisions the spec has to make early

- **What does polarity mean?** The usual formal definition is the sign
  of the partial derivative ∂target/∂source, all else held equal. George
  Richardson's papers in *System Dynamics Review* show where this
  breaks: nonlinear links whose sign depends on the operating point, and
  links into stocks. Should the schema allow `unknown` or `ambiguous`
  polarity?
- **Are self-loops and parallel links allowed?** Parallel links are two
  links between the same pair of nodes, standing for different
  mechanisms.
- **Are loops stored or derived?** Derived is the better default.
  Declared loops then become assertions that a validator checks.
- **Prior art:** before calling this a standard, search for existing CLD
  interchange formats. Vensim, Kumu, LOOPY and XMILE's CLD support are
  the places to look, even if they turn out to be thin.
- **Adoption:** uptake will depend less on how formal the spec is and
  more on whether it ships with a versioned JSON Schema, a conformance
  test suite and a reference validator.

## 2. Lean: what it can do, and what it actually adds

Lean can *run* checks: Lean 4 compiles to native code, and its
`Lean.Json` library with derived `FromJson` can read the model document
directly. But Python already runs checks fine. What Lean adds is
**proofs that the checks are correct**, plus **definitions that can't be
misread**.

### Validating models: yes, and easy

The model maps onto a Lean `structure`, and well-formedness becomes
decidable propositions:

- IDs are unique.
- Every link references real nodes.
- There are no forbidden duplicate links.
- Every declared loop really is a cycle in the graph.

JSON Schema handles the syntax. Rules that cross-reference elements,
like "this ID exists", are beyond JSON Schema and are a good fit for
Lean. A clean way to split the spec: **JSON Schema is the normative
syntax, and a Lean file is the normative semantics.**

> **Superseded (2026-12-19):** the prose specification is the normative
> semantics, and Lean is a verified formalization of it. See D27 in
> [design-decisions.md](design-decisions.md).

### Loop polarity: yes, and it makes a nice first theorem

Signs form the group {+1, −1}. Loop polarity is the product of a loop's
link signs, and the theorem "polarity = (−1)^(number of negative links)"
is short to prove. You can also prove that polarity doesn't depend on
which node you start the loop from.

### Loop detection: yes, but "verified" is a spectrum

- **Soundness is easy.** Every reported loop is a genuine elementary
  cycle. A cheap pattern is to let Python (for example networkx's
  `simple_cycles`) find the loops and have Lean check each one as a
  certificate.
- **Completeness is the hard part.** Proving no loop was missed means
  verifying an algorithm like Johnson's, which is real work, likely
  weeks. A middle step: verify a simple brute-force enumerator and
  accept that it's exponential. Real CLDs are small, so that's
  acceptable in practice.
- **Library support is thin.** Mathlib's support for directed graphs is
  much thinner than its support for undirected graphs, so expect to
  build some of your own definitions.

### A showcase theorem: balance in signed digraphs

This comes from Harary's balance theory for signed graphs, adapted to
directed graphs:

> Within a strongly connected component, every loop is reinforcing if
> and only if the nodes can be split into two camps, where + links stay
> inside a camp and − links cross between camps.

The argument: in a strongly connected digraph, the directed cycles span
the cycle space, and Harary's theorem does the rest. In practice this
means you can answer "are there *any* balancing loops?" in polynomial
time without listing loops, which matters because the number of loops
can grow exponentially. It's a real, useful result, and well sized for
a Lean project.

## 3. Archetypes: possible, but structure alone isn't enough

- **Lean can make archetypes precise.** Today the Senge archetypes are
  defined by pictures. Writing them as Lean predicates (a small
  signed-graph template plus delay constraints) turns them into
  precise, publishable definitions. That may be the most original
  contribution in this whole set of ideas.
- **Matching against templates exactly is too strict.** In real models,
  one link of an archetype is usually a chain of several variables.
  Matching should therefore allow a path to stand in for a single link,
  with the path's polarity being the product of its signs. Subgraph
  matching is NP-hard in general, but archetype templates have at most
  about 6 nodes, so it's tractable in practice.
- **The catch is meaning.** Archetypes carry meaning that the graph's
  structure doesn't capture:
  - *Shifting the Burden* needs one fix to be "symptomatic" and another
    to be "fundamental".
  - *Tragedy of the Commons* needs a shared resource and several actors.
  - Some archetypes are nearly identical in structure and differ mainly
    in roles and delays.

  So structure can only produce *candidates*. Confirming one needs
  either optional `role` annotations in the schema or human (or LLM)
  judgment.
- **Lean can prove things about the archetypes themselves**, for
  example "every instance of Fixes that Fail contains a balancing loop
  and a reinforcing loop that share a node", or which archetype
  definitions overlap.

## The caveat that matters most

No formalism can check whether a link's polarity is actually *true* of
the real system. That's the hard part of drawing CLDs, and it stays
human work. Lean guarantees that the reasoning applied to a model is
correct, not that the model is right.

## Suggested order

1. Draft the model and view JSON Schemas. Make `.cld` compile to them,
   and make the renderer read them.
2. In Lean: write the structures, derive `FromJson`, add decidable
   well-formedness checks, and prove the polarity theorem.
3. Loop detection: start with certificate checking, then add a verified
   brute-force enumerator.
4. Prove the balance theorem above.
5. Write 2–3 archetypes as Lean predicates using path-based matching,
   and see where structure runs out.

Step 1 comes first, since everything else depends on the model schema.
