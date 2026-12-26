# AGENTS.md

Guidance for AI coding agents (and people) working in this repository.

## What this repository is

CLDIF, the Causal Loop Diagram Interchange Format: a proposed open
standard for causal loop diagrams in JSON. Version 0.1 was released
on 2026-12-21; names may still be renamed before 1.0 (D48). The
repository holds the design documents, the v0.1 prose specification,
the v0.1 JSON Schema, the Python reference validator, the conformance
suite and a second implementation in Java.

## Layout

| Path | Contents |
|---|---|
| `docs/spec/cldif-0.1.md` | Normative prose specification for v0.1 |
| `docs/spec/cldif-0.2.md` | Working draft of the v0.2 specification: 0.1 plus view documents (Section 14) |
| `docs/design-decisions.md` | Scope, non-goals and every decision (D1, D2, …) with its reasoning |
| `docs/conformance-suite-design.md` | Conformance suite design and the error-code registry |
| `docs/risk-assessment.md` | Risks, deferred items, and claims still to verify |
| `docs/release-checklist.md` | Readiness review and the steps of a release |
| `docs/release-notes-0.1.md` | Release notes for v0.1 |
| `docs/release-notes-0.2.md` | Draft release notes for v0.2 |
| `docs/reviewer-guide.md` | What outside reviewers should read and answer, and how to send feedback |
| `docs/expressiveness-review.md` | What CLDIF 0.1 can and cannot express, tested on example models |
| `docs/cold-read-review.md`, `docs/cold-reads/` | Four AI cold reads of the 0.1 draft, and how each finding was handled |
| `docs/cold-read-review-0.2.md` | Two AI cold reads of the 0.2 views (in `docs/cold-reads/0.2-*.md`), and how each finding was handled |
| `docs/prior-art-review.md` | Existing formats and research, with verification status |
| `docs/publication-venues.md` | Where the standard could be published |
| `docs/views-design.md` | Design questions for view documents (v0.2), with the options and reasoning behind D60 |
| `docs/cld-schema-and-lean.md` | The initial discussion (partly superseded; see D27) |
| `src/cldif/` | Python reference validator and `cldif` command |
| `src/cldif/schemas/cldif-0.1.schema.json` | JSON Schema for v0.1 |
| `src/cldif/schemas/cldif-0.2.schema.json` | Draft JSON Schema for v0.2: the 0.1 model part unchanged, plus view files |
| `conformance/` | Language-neutral conformance suite and the code registry (`error-codes.json`) |
| `tests/` | pytest suite for the validator, schema and conformance suite |
| `examples/` | Made-up example models (system archetypes and common practices) and two 0.2 views, checked by `tests/test_examples.py` |
| `implementations/` | Second implementation (`java/Cldif.java`, written from the spec) and `differential_fuzz.py`, which compares it with the reference validator |
| `pyproject.toml` | Package metadata for pip and PyPI; ruff and mypy settings |
| `.github/workflows/ci.yml` | CI: lint, type check, tests, conformance suite (Python and Java), Error Prone on the Java code, differential fuzzing, package build |
| `.github/workflows/pages.yml` | Publishes each released version's JSON Schema to GitHub Pages (D59) |
| `.github/workflows/publish.yml` | Publishes a release to PyPI by Trusted Publishing |
| `CHANGELOG.md` | Notable changes, newest first |
| `CLAUDE.md` | Imports this file for Claude Code |

## Sources of truth

- The **prose specification** defines meaning; the **JSON Schema**
  defines syntax. The order of authority is the prose; then, where the
  prose is unclear, the conformance suite, until the prose is fixed;
  then the schema (D27, D32.1, D58). A Lean formalization is planned
  but not normative.
- **Decisions live in `docs/design-decisions.md`.** Don't change
  behavior in the spec without a decision that says so. A new decision
  gets the next free number (`D56`, …), a "Decided YYYY-MM-DD" line, and
  a *Why:* paragraph. Decisions are never renumbered; a later decision
  that changes an earlier one says "Refines Dn" or "Supersedes Dn", and
  the earlier one gets a short pointer to it.
- Only record a decision as decided when the maintainer has accepted
  it. Otherwise list it under "Proposed (awaiting decision)".
- The scope and non-goals section at the top of the decisions log is
  the test for any proposal. A proposal that needs to change it must
  say so.

## Rules that must stay consistent across files

When you change one of these, update every place it appears:

- **Error and warning codes:** the spec (Sections 12.5–12.7), the
  registry in `docs/conformance-suite-design.md` and
  `conformance/error-codes.json` (`tests/test_registry.py` checks all
  three). Codes are dotted
  lowercase segments with hyphens (`loop.not-closed`). A code is never
  reused for a different meaning. Before 1.0 a release may rename or
  remove one, listing it in the changelog and the spec's table of
  renames; from 1.0 on, never (D48).
- **Clause names** (`loop.closed`, shown as *Clause:* under each spec
  heading): stable identifiers that conformance cases cite. Never
  reuse one; renaming follows the same rules as codes (D35, D48).
  Renumbering sections is fine.
- **Decision ranges** quoted in `README.md` ("D1–D63") and at the top of
  `docs/conformance-suite-design.md`.
- **Traceability:** spec Appendix C maps sections to decisions; spec
  Appendix B records the questions raised while drafting.

## Writing style

- Plain, short sentences; sentence-case headings.
- Wrap Markdown prose at about 72 characters.
- Links in `README.md` are absolute URLs
  (`https://github.com/badass-data-science/cldif/blob/main/…`), because
  the README is also the PyPI page, where relative links break.
  `tests/test_readme.py` checks this. Other Markdown files use relative
  links.
- Use BCP 14 keywords (MUST, SHOULD, MAY) in capitals only in the
  spec's normative text.
- Never cite a source you haven't checked. Unverified claims are marked
  as such and listed under "To verify before citing" in
  `docs/risk-assessment.md`. Record a full citation, with the URL you
  read, when you verify one.
- Use synthetic examples only; never real organizational models
  (D29.4).

## Code

- Python 3.11 or later, with `jsonschema` as the only runtime
  dependency (D29.11). JSON Schema draft 2020-12 (D29.5).
- Load JSON with a hook that rejects duplicate keys; Python's `json`
  module silently keeps the last one (D14).
- Patterns must match the whole value, as in ECMA-262 (D39).
  `jsonschema` checks `pattern` with `re.search`, and Python's `$` also
  matches before a final newline, so `"abc\n"` would pass `^[a-z]+$`.
  Make sure every pattern check is a whole-string match.
- The conformance suite is JSON data only, one fault per invalid case,
  compared by error code, file and JSON Pointer, never by message
  (D15).
- The command and package are named `cldif` (D28).
- Set up with `uv venv .venv && uv pip install -e '.[test,lint]'`.
  Before committing, run `ruff check .`, `ruff format --check .`,
  `mypy` (strict, on `src/`), `python -m pytest` and
  `cldif conformance`, all from `.venv/bin/`. If you change the Java
  implementation or the suite, also run
  `java implementations/java/Cldif.java conformance conformance`,
  `sh implementations/java/error-prone.sh` (Error Prone; it downloads
  two pinned, checksummed jars on first use) and
  `.venv/bin/python implementations/differential_fuzz.py` (Java 21 or
  later). CI (`.github/workflows/ci.yml`) runs all of these, and the
  tests on Python 3.11–3.14, macOS and Windows.
- Don't publish to PyPI without the maintainer's go-ahead. Publishing
  a GitHub release starts `.github/workflows/publish.yml`, which
  uploads by Trusted Publishing only after the maintainer approves the
  `pypi` environment's deployment; never approve it yourself or work
  around it.

## Git

- Commit and push as the GitHub user `badass-data-science`.
- Don't commit to `main` directly; work on a branch.
- Add an entry to `CHANGELOG.md` under "Unreleased" for every notable
  change.

## Provenance of files

Record which Claude model and which version of Claude Code created
each file. **When you add a new file, add a row to this table in the
same commit.** Record only the date, since a commit can't contain its
own hash; `git log --diff-filter=A -- <file>` gives the creating
commit. Get the Claude Code version from `claude --version` and the
model from your own model ID; don't guess either. If something is
not known, write "not recorded". Later edits are recorded in each
commit's `Co-Authored-By` trailer, not here.

| File | Created | Model | Claude Code |
|---|---|---|---|
| `docs/cld-schema-and-lean.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | not recorded |
| `docs/design-decisions.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | not recorded |
| `docs/prior-art-review.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | not recorded |
| `docs/publication-venues.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | not recorded |
| `docs/conformance-suite-design.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | not recorded |
| `docs/risk-assessment.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | not recorded |
| `README.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | not recorded |
| `.gitignore` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | not recorded |
| `LICENSE`, `LICENSE-docs` | 2026-12-19 | Standard license texts (Apache-2.0, CC BY 4.0), added with Claude Opus 5.5 | not recorded |
| `docs/spec/cldif-0.1.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `AGENTS.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `CHANGELOG.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `CLAUDE.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `pyproject.toml` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `src/cldif/` (all files, including the schema) | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `tests/` (all files) | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `conformance/` (all files, including every case) | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `.github/workflows/ci.yml` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `.gitattributes` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `implementations/` (all files) | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `docs/release-checklist.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `docs/release-notes-0.1.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `docs/reviewer-guide.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `docs/expressiveness-review.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `docs/cold-read-review.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `docs/cold-reads/practitioner.md` | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`), as a cold-read subagent | 2.1.353 |
| `docs/cold-reads/researcher.md`, `docs/cold-reads/standards.md` | 2026-12-19 | Claude Sonnet 5.5 (`claude-sonnet-5-5`), as cold-read subagents | 2.1.353 |
| `docs/cold-reads/implementer.md` | 2026-12-19 | Claude Haiku 5.5 (`claude-haiku-5-5`), as a cold-read subagent | 2.1.353 |
| `examples/` (all files) | 2026-12-19 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `.github/workflows/pages.yml` | 2026-12-21 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.353 |
| `.github/workflows/publish.yml` | 2026-12-21 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.354 |
| `docs/views-design.md` | 2026-12-24 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.358 |
| `docs/spec/cldif-0.2.md` | 2026-12-25 | Claude Opus 5.5 (`claude-opus-5-5`), copied from `cldif-0.1.md` and extended | 2.1.358 |
| `src/cldif/view.py`, `tests/test_views.py` | 2026-12-25 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.358 |
| `examples/workshop/staff.cldif-view.json`, `examples/workshop/overview.cldif-view.json` | 2026-12-25 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.358 |
| `docs/release-notes-0.2.md` | 2026-12-26 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.358 |
| `docs/cold-read-review-0.2.md` | 2026-12-26 | Claude Opus 5.5 (`claude-opus-5-5`) | 2.1.358 |
| `docs/cold-reads/0.2-implementer.md` | 2026-12-26 | Claude Sonnet 5.5 (`claude-sonnet-5-5`), as a cold-read subagent | 2.1.358 |
| `docs/cold-reads/0.2-practitioner.md` | 2026-12-26 | Claude Opus 5.5 (`claude-opus-5-5`), as a cold-read subagent | 2.1.358 |
| `src/cldif/schemas/cldif-0.2.schema.json`, `tests/test_schema_02.py` | 2026-12-25 | Claude Opus 5.5 (`claude-opus-5-5`); the schema's model part is copied from the 0.1 schema | 2.1.358 |

For files created in earlier sessions, the model comes from their
commits' `Co-Authored-By` trailers; the Claude Code version used for
them was not recorded at the time.

## Licenses

Specification and documentation: CC BY 4.0 (`LICENSE-docs`). Code,
schemas and the conformance suite: Apache-2.0 (`LICENSE`).
