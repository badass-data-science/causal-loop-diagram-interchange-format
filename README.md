# CLDIF: Causal Loop Diagram Interchange Format

CLDIF is a proposed open standard for describing **causal loop diagrams
(CLDs)** in JSON, so they can be formalized, versioned, reviewed and
computed on, and exchanged between tools.

> **Status: design phase, pre-release.** The design decisions are
> recorded in [`docs/`](docs/). The v0.1 schema, reference validator and
> conformance suite are being drafted. Nothing here is stable yet.

## Why a new format

Existing tools mostly treat a CLD as a drawing. In XMILE, Vensim and
Kumu, link polarity and delay are display attributes rather than part of
the model, and no open format combines:

- polarity and delay as model data, including explicit `unknown` and
  `ambiguous` polarity;
- stable IDs separate from labels, so renames don't break history;
- named feedback loops that a validator can check against the model;
- models split across several files with includes;
- a published, versioned schema with conformance tests.

The evidence is in the [prior-art review](docs/prior-art-review.md).

## What a model looks like

An illustrative sketch only; the v0.1 schema is still being drafted and
field names may change.

```json
{
  "cldif": "0.1",
  "metadata": { "title": "Population growth" },
  "nodes": {
    "population": { "label": "Population", "roles": ["stock"] },
    "births": { "label": "Births" },
    "deaths": { "label": "Deaths" }
  },
  "links": {
    "l1": { "source": "population", "target": "births", "polarity": "+" },
    "l2": { "source": "births", "target": "population", "polarity": "+", "delay": true },
    "l3": { "source": "population", "target": "deaths", "polarity": "+" },
    "l4": { "source": "deaths", "target": "population", "polarity": "-" }
  },
  "loops": {
    "growth": { "links": ["l1", "l2"], "polarity": "reinforcing" },
    "mortality": { "links": ["l3", "l4"], "polarity": "balancing" }
  }
}
```

Collections are keyed by ID, every link states its polarity, and a named
loop lists its links, which the validator checks join into a closed,
elementary cycle with the asserted polarity. All other loops are
computed on demand rather than stored.

## Scope

CLDIF describes causal loop diagrams only. Stock-and-flow models,
equations and simulation are left to
[XMILE](https://docs.oasis-open.org/xmile/xmile/v1.0/xmile-v1.0.html).
The full scope and non-goals are in
[design-decisions.md](docs/design-decisions.md#scope-and-non-goals).

## Planned releases

| Release | Contents |
|---|---|
| v0.1 | Model documents with includes; reference validator; conformance suite |
| v0.2 | View documents (selecting subsets of a model for rendering) |
| v0.3 | Analysis documents (archetype instances) |

The reference validator is written in Python. The conformance suite is
language-neutral JSON, designed so that other implementations, including
a later formalization in Lean, can run the same cases.

## Documents

| Document | Contents |
|---|---|
| [spec/cldif-0.1.md](docs/spec/cldif-0.1.md) | Draft of the normative v0.1 prose specification, with open questions |
| [design-decisions.md](docs/design-decisions.md) | Scope and every design decision (D1–D38), with reasoning |
| [prior-art-review.md](docs/prior-art-review.md) | Review of existing formats and research, with sources and verification status |
| [conformance-suite-design.md](docs/conformance-suite-design.md) | How the conformance suite is structured, and the error-code registry |
| [risk-assessment.md](docs/risk-assessment.md) | Short-term and adoption risks, and known limitations |
| [publication-venues.md](docs/publication-venues.md) | Where a standard like this can be published |
| [cld-schema-and-lean.md](docs/cld-schema-and-lean.md) | The initial discussion that started the project (partly superseded) |

## Normative texts

The JSON Schema defines the syntax and the prose specification defines
the meaning. A Lean formalization is planned as a verified companion to
the prose, not a replacement for it.

## License

- Specification and documentation (including everything in `docs/`):
  [Creative Commons Attribution 4.0 International](LICENSE-docs)
  (CC BY 4.0).
- Code, schemas and the conformance suite: [Apache License 2.0](LICENSE).
