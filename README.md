# CLDIF: Causal Loop Diagram Interchange Format

[![CI](https://github.com/badass-data-science/cldif/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/badass-data-science/cldif/actions/workflows/ci.yml)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Checked with mypy](https://www.mypy-lang.org/static/mypy_badge.svg)](https://mypy-lang.org/)
[![Java: checked with Error Prone](https://img.shields.io/badge/java-checked%20with%20Error%20Prone-blue)](https://errorprone.info/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://github.com/badass-data-science/cldif/blob/main/pyproject.toml)
[![License: Apache-2.0 and CC BY 4.0](https://img.shields.io/badge/license-Apache--2.0%20%2F%20CC%20BY%204.0-blue)](https://github.com/badass-data-science/cldif#license)

CLDIF is a proposed open standard for describing **causal loop diagrams
(CLDs)** in JSON, so they can be formalized, versioned, reviewed and
computed on, and exchanged between tools.

> **Status: design phase, pre-release.** The design decisions are
> recorded in [`docs/`](https://github.com/badass-data-science/cldif/tree/main/docs). First drafts of the v0.1 schema,
> reference validator and conformance suite are here. Nothing is
> stable yet. Reviewers: start with the
> [reviewer guide](https://github.com/badass-data-science/cldif/blob/main/docs/reviewer-guide.md).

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

The evidence is in the [prior-art review](https://github.com/badass-data-science/cldif/blob/main/docs/prior-art-review.md).

## What a model looks like

A sketch following the draft v0.1 schema; field names may still
change.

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

## Validating a model

The reference validator needs Python 3.11 or later. It isn't on PyPI
yet, so install it from a clone of this repository:

```
pip install .
cldif validate model.cldif.json
```

`cldif validate --json` prints the result in the conformance suite's
format. `cldif flatten` and `cldif hash` print a valid model's
flattened form and its `sha256:` identity, `cldif fmt` rewrites files
in the canonical storage form, `cldif strip-provenance` removes
provenance (who added a link, and when) before a model is shared, and
`cldif conformance` runs the
[conformance suite](https://github.com/badass-data-science/cldif/tree/main/conformance). Run the tests with
`pip install -e '.[test]'` and `pytest`. CI also runs
[ruff](https://github.com/astral-sh/ruff) and
[mypy](https://mypy-lang.org/) in strict mode
(`pip install -e '.[lint]'`, then `ruff check .`, `ruff format --check .`
and `mypy`).

A valid model is internally consistent. Validation doesn't show that
its links exist or that their polarities are right.

## Scope

CLDIF describes causal loop diagrams only. Stock-and-flow models,
equations and simulation are left to
[XMILE](https://docs.oasis-open.org/xmile/xmile/v1.0/xmile-v1.0.html).
The full scope and non-goals are in
[design-decisions.md](https://github.com/badass-data-science/cldif/blob/main/docs/design-decisions.md#scope-and-non-goals).

## Planned releases

| Release | Contents |
|---|---|
| v0.1 | Model documents with includes; reference validator; conformance suite |
| v0.2 | View documents (selecting subsets of a model for rendering) |
| v0.3 | Analysis documents (archetype instances) |

The reference validator is written in Python. The conformance suite is
language-neutral JSON, designed so that other implementations, including
a later formalization in Lean, can run the same cases. A second
implementation in Java, written from the specification, passes the
same suite and is compared with the reference validator by
differential fuzzing (see [implementations/](https://github.com/badass-data-science/cldif/blob/main/implementations/README.md)).

## Documents

| Document | Contents |
|---|---|
| [spec/cldif-0.1.md](https://github.com/badass-data-science/cldif/blob/main/docs/spec/cldif-0.1.md) | Draft of the normative v0.1 prose specification |
| [conformance/](https://github.com/badass-data-science/cldif/blob/main/conformance/README.md) | The conformance suite and the registry of error codes |
| [implementations/](https://github.com/badass-data-science/cldif/blob/main/implementations/README.md) | A second implementation in Java, and a differential fuzzer |
| [design-decisions.md](https://github.com/badass-data-science/cldif/blob/main/docs/design-decisions.md) | Scope and every design decision (D1–D48), with reasoning |
| [prior-art-review.md](https://github.com/badass-data-science/cldif/blob/main/docs/prior-art-review.md) | Review of existing formats and research, with sources and verification status |
| [conformance-suite-design.md](https://github.com/badass-data-science/cldif/blob/main/docs/conformance-suite-design.md) | How the conformance suite is structured, and the error-code registry |
| [risk-assessment.md](https://github.com/badass-data-science/cldif/blob/main/docs/risk-assessment.md) | Short-term and adoption risks, and known limitations |
| [reviewer-guide.md](https://github.com/badass-data-science/cldif/blob/main/docs/reviewer-guide.md) | What to read and which questions matter most, for outside reviewers |
| [cold-read-review.md](https://github.com/badass-data-science/cldif/blob/main/docs/cold-read-review.md) | Four AI cold reads of the draft (stand-ins for outside review) and how each finding was handled |
| [expressiveness-review.md](https://github.com/badass-data-science/cldif/blob/main/docs/expressiveness-review.md) | What CLDIF 0.1 can and cannot express, tested on [example models](https://github.com/badass-data-science/cldif/tree/main/examples) |
| [release-checklist.md](https://github.com/badass-data-science/cldif/blob/main/docs/release-checklist.md) | Readiness review and the steps of a release |
| [publication-venues.md](https://github.com/badass-data-science/cldif/blob/main/docs/publication-venues.md) | Where a standard like this can be published |
| [cld-schema-and-lean.md](https://github.com/badass-data-science/cldif/blob/main/docs/cld-schema-and-lean.md) | The initial discussion that started the project (partly superseded) |

## Normative texts

The JSON Schema defines the syntax and the prose specification defines
the meaning. A Lean formalization is planned as a verified companion to
the prose, not a replacement for it.

## License

- Specification and documentation (including everything in `docs/`):
  [Creative Commons Attribution 4.0 International](https://github.com/badass-data-science/cldif/blob/main/LICENSE-docs)
  (CC BY 4.0).
- Code, schemas and the conformance suite: [Apache License 2.0](https://github.com/badass-data-science/cldif/blob/main/LICENSE).
