# CLDIF 0.1: release notes

Text for the GitHub release of v0.1.0. The release steps are in
[release-checklist.md](release-checklist.md).

---

CLDIF, the Causal Loop Diagram Interchange Format, is a proposed open
standard for causal loop diagrams (CLDs) in JSON. Version 0.1 covers
model documents: the variables, causal links and named feedback loops
of a CLD, split across files if needed. Views (v0.2) and analysis
documents (v0.3) come later.

**Version 0.1.0, 2026-12-21: the first release.** 0.x: names may be renamed
before 1.0 (D48). Error codes, clause names and conformance case IDs
may be renamed in a 0.x release, with each rename listed in spec 12.8,
and are never reused; they freeze at 1.0. Outside review is still
needed before 1.0, and this release is how reviewers are invited.

## What a CLDIF model records

- Nodes (variables) with stable IDs separate from their labels, and
  optional roles: `stock`, `exogenous`, `goal`, `policy`. The model may
  say what language its labels are in (`metadata.language`).
- Links with polarity as model data, defined counterfactually, as the
  effect through each link's own mechanism: `+`, `-`, `unknown`, or
  `ambiguous` with a typed reason (`regime-dependent`,
  `opposing-mechanisms`, `interaction`). Optional moderators, delay,
  mechanism, confidence, strength, evidence and provenance.
- Named loops as lists of link IDs. The validator checks that each is
  a closed, elementary cycle and that an asserted polarity agrees with
  the one derived from its links.
- Models split across files with includes, optionally pinned by hash.
- Namespaced extensions for everything else, preserved by tools.

## What is in this release

- **The specification**, [docs/spec/cldif-0.1.md](spec/cldif-0.1.md),
  normative, under CC BY 4.0. Every rule comes from a recorded
  decision (D1–D59 in [design-decisions.md](design-decisions.md)).
- **The JSON Schema** for v0.1 (draft 2020-12).
- **The reference validator**, the `cldif` Python package (Python
  3.11 or later, one dependency): `cldif validate`, `flatten`, `hash`
  and `fmt`, and `cldif conformance` to run the suite.
- **The conformance suite**: 153 language-neutral cases (115 invalid,
  38 valid), compared by error code, file and JSON Pointer. Every
  valid case gives its expected model hash, and most also give the
  expected flattened model.
- **A second implementation** in Java, written from the spec, which
  passes every case. Differential fuzzing found no disagreement with
  the reference validator on 41,000 random models (18,000 before
  decisions D44–D47 and 23,000 after).

Validation shows that a model is internally consistent, nothing more.
It does not show that its links exist or that their polarities are
right.

## Changes since 0.1.0rc1

- **Renames (D56).** `model.dangling-reference` is now
  `link.unknown-endpoint`, `link.opposing-mechanisms` is now
  `link.opposing-mechanisms-unsplit`, the clause `validation.order` is
  now `validation.id-order`, and four conformance cases are renamed
  with them. Reports and tests that use the old names must be updated.
- **Delay (D57).** A link's delay, and its magnitude, are measured
  against the time horizon of the problem, not against the other
  links.
- **Seven review findings (D58).** The prose wins over the suite and
  the suite over the schema; a URI or date that matches its pattern is
  conforming; flattening and identity are a further conformance class;
  preserved extensions need only an equal JSON value; only validators
  are barred from fetching URIs; archetype roles may be extension
  roles until v0.3; tools that import loops should derive their
  polarity.
- **The JSON Schema's address (D59).** Its `$id` is now
  `https://w3id.org/cldif/schema/0.1`, and it is published to GitHub
  Pages from this release.
- **Clearer text, with no change to what is valid:** an editorial pass,
  an outcome recorded for every finding of the four AI cold reads,
  notes for implementers (spec Appendix D), and informative notes on
  figure-eight loops (8.3) and numeric weights (10.2).
- **Two conformance cases**, 153 in all.

## Known limitations

Deferred beyond v0.1: variants and overrides, module namespaces, labels
in several languages, aligning variables across models, interaction
effects beyond naming moderators, levels of abstraction, and links to
XMILE models. See [risk-assessment.md](risk-assessment.md).

The spec, the validators and the tests were written with an AI model,
under the maintainer's decisions (see the provenance table in
`AGENTS.md`). Outside review
is still needed before 1.0.

## Trying it

From a clone of the repository:

```
uv venv .venv && uv pip install -e .
.venv/bin/cldif validate conformance/cases/valid/spec-example/files/model.cldif.json
.venv/bin/cldif conformance conformance
```

## Feedback

Open an issue at <https://github.com/badass-data-science/cldif/issues>.
The [reviewer guide](reviewer-guide.md) lists the questions that
matter most.
