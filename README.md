# CLDIF: Causal Loop Diagram Interchange Format

[![PyPI](https://img.shields.io/pypi/v/cldif)](https://pypi.org/project/cldif/)
[![CI](https://github.com/badass-data-science/cldif/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/badass-data-science/cldif/actions/workflows/ci.yml)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Checked with mypy](https://www.mypy-lang.org/static/mypy_badge.svg)](https://mypy-lang.org/)
[![Java: checked with Error Prone](https://img.shields.io/badge/java-checked%20with%20Error%20Prone-blue)](https://errorprone.info/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://github.com/badass-data-science/cldif/blob/main/pyproject.toml)
[![License: Apache-2.0 and CC BY 4.0](https://img.shields.io/badge/license-Apache--2.0%20%2F%20CC%20BY%204.0-blue)](https://github.com/badass-data-science/cldif#license)

CLDIF is a proposed open standard for describing **causal loop diagrams
(CLDs)** in JSON, so they can be formalized, versioned, reviewed,
computed on and exchanged between tools. This package, `cldif`, is its
reference validator and command-line tool.

> **Status: version 0.1, released 2026-12-21.** The
> [specification](https://github.com/badass-data-science/cldif/blob/main/docs/spec/cldif-0.1.md),
> JSON Schema, validator and
> [conformance suite](https://github.com/badass-data-science/cldif/tree/main/conformance)
> are released as 0.1. 0.x: names may be renamed before 1.0 (D48):
> error codes, clause names and case IDs may be renamed in a 0.x
> release, each rename listed, but are never reused. Outside review is
> still needed before 1.0, and feedback is welcome: see the
> [reviewer guide](https://github.com/badass-data-science/cldif/blob/main/docs/reviewer-guide.md)
> or [open an issue](https://github.com/badass-data-science/cldif/issues).
>
> **Release candidate 0.2.0rc1, 2026-12-26,** adds view documents from
> the [0.2 working draft](https://github.com/badass-data-science/cldif/blob/main/docs/spec/cldif-0.2.md),
> for review: files that pick part of a model and say how to draw it.
> Install it with `pip install cldif==0.2.0rc1`. Views may still
> change before 0.2.0; model documents are unchanged.

## Installing

```
pip install cldif
```

The package needs Python 3.11 or later, and its only dependency is
[jsonschema](https://pypi.org/project/jsonschema/).

## A first model

Save this as `model.cldif.json`:

```json
{
  "cldif": "0.1",
  "metadata": { "title": "Population growth", "language": "en" },
  "nodes": {
    "population": { "label": "Population", "roles": ["stock"] },
    "births": { "label": "Births" },
    "deaths": { "label": "Deaths" }
  },
  "links": {
    "l1": { "source": "population", "target": "births", "polarity": "+" },
    "l2": { "source": "births", "target": "population", "polarity": "+" },
    "l3": { "source": "population", "target": "deaths", "polarity": "+" },
    "l4": { "source": "deaths", "target": "population", "polarity": "-" }
  },
  "loops": {
    "R1": { "label": "Growth", "links": ["l1", "l2"], "polarity": "reinforcing" },
    "B1": { "label": "Mortality", "links": ["l3", "l4"], "polarity": "balancing" }
  }
}
```

and validate it:

```
$ cldif validate model.cldif.json
valid
Note: a valid model is internally consistent. Validation does not show that its links exist or that their polarities are right.
```

Collections are keyed by ID, and every link states its polarity: `+`,
`-`, `unknown` or `ambiguous`. A named loop lists its links; the
validator checks that they join into a closed, elementary cycle and
that the asserted polarity matches the one derived from the links.
Change `l4` to `"+"` and the validator reports:

```
error: loop.polarity-mismatch at model.cldif.json#/loops/B1: asserted balancing, but the links make it reinforcing
invalid
```

Links can also record delays, moderating variables, mechanisms,
confidence, evidence and provenance; models can be split across files
with includes; and namespaced extensions carry anything else. A fuller
example is in
[Appendix A of the specification](https://github.com/badass-data-science/cldif/blob/main/docs/spec/cldif-0.1.md#appendix-a-example-informative),
and there are more in
[examples/](https://github.com/badass-data-science/cldif/tree/main/examples),
including the classic system archetypes.

## Command line

| Command | What it does |
|---|---|
| `cldif validate MODEL` | Validate a model from its root file; `--json` prints the result as JSON |
| `cldif flatten MODEL` | Print a valid model as one file, with includes resolved |
| `cldif hash MODEL` | Print a valid model's identity, `sha256:` and hex (for a view, the view's) |
| `cldif fmt FILE...` | Rewrite files in the canonical storage form; `--check` only reports |
| `cldif strip-provenance MODEL` | Remove provenance (who added a link, and when) before sharing; `--check`, `--out DIR` |
| `cldif conformance [SUITE]` | Run the conformance suite (see below) |

`cldif validate` and `cldif hash` also accept a view document from the
[0.2 working draft](https://github.com/badass-data-science/cldif/blob/main/docs/spec/cldif-0.2.md)
(a file with `"kind": "view"`): they validate its model, then the view,
and `--json` adds the view's selection. Model files may declare `"0.1"`
or `"0.2"`.

`cldif validate` exits with 0 for a valid model, 1 for an invalid one
and 2 for a usage or I/O error. Each error names a code, a file and a
JSON Pointer, as above.

## Python API

```python
from cldif import validate

result = validate("model.cldif.json")
if result.valid:
    print(result.hash)  # the model's identity
else:
    for error in result.errors:
        print(error.code, error.file, error.pointer, error.message)
```

`result.warnings` lists warnings, which never make a model invalid,
and `result.flattened` holds the flattened model as a dict. `flatten`
and `model_hash` are shortcuts that raise `ValueError` for an invalid
model.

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

The evidence is in the
[prior-art review](https://github.com/badass-data-science/cldif/blob/main/docs/prior-art-review.md).

## Scope

CLDIF describes causal loop diagrams only. Stock-and-flow models,
equations and simulation are left to
[XMILE](https://docs.oasis-open.org/xmile/xmile/v1.0/xmile-v1.0.html).
The full scope and non-goals are in
[design-decisions.md](https://github.com/badass-data-science/cldif/blob/main/docs/design-decisions.md#scope-and-non-goals).

## Specification and conformance

The JSON Schema defines the syntax and the
[prose specification](https://github.com/badass-data-science/cldif/blob/main/docs/spec/cldif-0.1.md)
defines the meaning. Where they disagree, the prose wins; where the
prose is unclear, the conformance suite settles it until the prose is
fixed. The schema is bundled with this package and published at
`https://badass-data-science.github.io/cldif/schema/0.1/cldif.schema.json`;
its `$id` is `https://w3id.org/cldif/schema/0.1`. A Lean formalization
is planned as a verified companion to the prose, not a replacement for
it.

The [conformance suite](https://github.com/badass-data-science/cldif/blob/main/conformance/README.md)
is language-neutral JSON, 198 cases (45 of them for the 0.2 working
draft) compared by error code, file and JSON Pointer, so other implementations can run the same cases.
Flattening and hashing are a further, optional conformance class. The
suite is not part of the installed package: get it from the
repository (or the source distribution) and run
`cldif conformance path/to/conformance`. A second implementation, in
Java and written from the specification alone, passes the same suite
and is compared with this one by differential fuzzing (see
[implementations/](https://github.com/badass-data-science/cldif/blob/main/implementations/README.md)).

## Planned releases

| Release | Contents |
|---|---|
| v0.1 (released 2026-12-21) | Model documents with includes; reference validator; conformance suite |
| v0.2 (release candidate 0.2.0rc1, 2026-12-26) | View documents (selecting subsets of a model for rendering) |
| v0.3 | Analysis documents (archetype instances) |

## Documents

| Document | Contents |
|---|---|
| [spec/cldif-0.1.md](https://github.com/badass-data-science/cldif/blob/main/docs/spec/cldif-0.1.md) | The normative v0.1 prose specification |
| [spec/cldif-0.2.md](https://github.com/badass-data-science/cldif/blob/main/docs/spec/cldif-0.2.md) | The v0.2 working draft: 0.1 plus view documents (Section 14) |
| [conformance/](https://github.com/badass-data-science/cldif/blob/main/conformance/README.md) | The conformance suite and the registry of error codes |
| [implementations/](https://github.com/badass-data-science/cldif/blob/main/implementations/README.md) | A second implementation in Java, and a differential fuzzer |
| [design-decisions.md](https://github.com/badass-data-science/cldif/blob/main/docs/design-decisions.md) | Scope and every design decision (D1–D63), with reasoning |
| [prior-art-review.md](https://github.com/badass-data-science/cldif/blob/main/docs/prior-art-review.md) | Review of existing formats and research, with sources and verification status |
| [conformance-suite-design.md](https://github.com/badass-data-science/cldif/blob/main/docs/conformance-suite-design.md) | How the conformance suite is structured, and the error-code registry |
| [risk-assessment.md](https://github.com/badass-data-science/cldif/blob/main/docs/risk-assessment.md) | Short-term and adoption risks, and known limitations |
| [reviewer-guide.md](https://github.com/badass-data-science/cldif/blob/main/docs/reviewer-guide.md) | What to read and which questions matter most, for outside reviewers |
| [cold-read-review.md](https://github.com/badass-data-science/cldif/blob/main/docs/cold-read-review.md) | Four AI cold reads of the draft (stand-ins for outside review) and how each finding was handled |
| [cold-read-review-0.2.md](https://github.com/badass-data-science/cldif/blob/main/docs/cold-read-review-0.2.md) | Two AI cold reads of the 0.2 views and how each finding was handled |
| [expressiveness-review.md](https://github.com/badass-data-science/cldif/blob/main/docs/expressiveness-review.md) | What CLDIF 0.1 can and cannot express, tested on [example models](https://github.com/badass-data-science/cldif/tree/main/examples) |
| [release-notes-0.1.md](https://github.com/badass-data-science/cldif/blob/main/docs/release-notes-0.1.md) | Release notes for 0.1.0, including the changes since 0.1.0rc1 |
| [release-notes-0.2.md](https://github.com/badass-data-science/cldif/blob/main/docs/release-notes-0.2.md) | Draft release notes for 0.2.0 |
| [release-checklist.md](https://github.com/badass-data-science/cldif/blob/main/docs/release-checklist.md) | Readiness review and the steps of a release |
| [publication-venues.md](https://github.com/badass-data-science/cldif/blob/main/docs/publication-venues.md) | Where a standard like this can be published |
| [cld-schema-and-lean.md](https://github.com/badass-data-science/cldif/blob/main/docs/cld-schema-and-lean.md) | The initial discussion that started the project (partly superseded) |
| [CHANGELOG.md](https://github.com/badass-data-science/cldif/blob/main/CHANGELOG.md) | Notable changes |

## Development

From a clone of the
[repository](https://github.com/badass-data-science/cldif):

```
pip install -e '.[test,lint]'
pytest
cldif conformance
ruff check . && ruff format --check . && mypy
```

CI also runs the tests on Python 3.11–3.14, macOS and Windows, the
Java implementation, Error Prone and differential fuzzing. The spec,
validators and tests were written with an AI model under the
maintainer's decisions; see the provenance table in
[AGENTS.md](https://github.com/badass-data-science/cldif/blob/main/AGENTS.md).

## License

- Specification and documentation (including everything in `docs/`):
  [Creative Commons Attribution 4.0 International](https://github.com/badass-data-science/cldif/blob/main/LICENSE-docs)
  (CC BY 4.0).
- Code, schemas and the conformance suite:
  [Apache License 2.0](https://github.com/badass-data-science/cldif/blob/main/LICENSE).
