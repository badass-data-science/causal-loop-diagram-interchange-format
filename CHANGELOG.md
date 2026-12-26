# Changelog

Notable changes to CLDIF: the specification, the design documents and,
later, the schema, reference validator and conformance suite.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Specification versions follow the `cldif` version field (`MAJOR.MINOR`);
before 1.0, a minor version may break compatibility (D29.6).

## [Unreleased]

### Added

- The release checklist records the release candidate 0.2.0rc1: the
  tag, the pre-release, the PyPI upload and the checks after it.

## [0.2.0rc1] - 2026-12-26

The first release candidate of CLDIF 0.2, published for review of
view documents: the 0.2 working draft with Section 14 on views (D60
to D63), the 0.2 JSON Schema, both validators for 0.2 and views, and
198 conformance cases (45 for 0.2). Model documents are unchanged.
Views may still change before 0.2.0.

### Added

- Trusted Publishing to PyPI: `.github/workflows/publish.yml` builds
  the package from a release tag, checks the tag matches the version,
  runs the conformance suite from the wheel and uploads it through
  the protected `pypi` environment, with no stored API token.
- The prior-art review covers CausalJSON 0.2 (Open Causal), the
  closest existing format: a new section, a column in the comparison,
  and a note in the conclusion. It has model-level sign and delay and a
  published schema, but no named loops, includes or edge IDs.
- The prior-art review covers the informal CLD JSON format from Dan
  McCreary's systems-thinking materials: a new section, a column in the
  comparison, and notes in the gaps and the conclusion. It stores sign,
  delay and named loops as data, but has no schema, and nothing checks
  its loops: in its own examples, 9 of 69 checkable loops declare a
  polarity their links contradict.
- D60 decides the view documents of 0.2: a `kind` member and the
  `.cldif-view.json` extension, one view per file pointing to its
  model by path with an optional identity pin, no includes, five style
  properties, display labels, polarity and delay always shown, node
  and loop-icon positions, and conformance cases that test the
  selection rather than drawings. The options and reasoning are in
  [docs/views-design.md](docs/views-design.md).
- Two warning codes reserved for 0.2: `view.model-changed` and
  `view.empty` (D60).
- A working draft of the 0.2 specification,
  [docs/spec/cldif-0.2.md](docs/spec/cldif-0.2.md): the 0.1 text with
  a new Section 14 on view documents (files, the model reference,
  selection, ghost nodes, loop icons, styles, curvature, positions,
  display labels, marks and identity), an example view in Appendix A,
  and ten drafting questions (Q43–Q52), settled as D61. The 0.1
  specification stays the released, normative text.
- A draft JSON Schema for 0.2, `src/cldif/schemas/cldif-0.2.schema.json`:
  a file with `kind` is checked as a view (spec 14), one without as a
  model, with the model part copied unchanged from the 0.1 schema, which
  a test keeps identical. The validator does not use it yet: 0.2 files
  are still `version.unsupported`.
- Conformance cases for 0.2: 32 cases tagged `views` or `version-0.2`,
  with expected selections for valid views (D60.11). The case format
  gains those features and `expect.selection`, the result protocol may
  give a `selection`, and both runners skip cases with features their
  implementation does not support, reporting how many.
- The reference validator supports the 0.2 working draft: model files
  may declare `"0.1"` or `"0.2"`, and a view root (`"kind": "view"`) is
  checked by validating its model, then the view (`src/cldif/view.py`).
  `--json` gives the view's selection, `cldif hash` prints a view's
  identity, and `cldif flatten` refuses a view. A fragment with a
  `kind` member is `schema.invalid`, since model files have none
  (spec 14.1). All conformance cases now run in Python.
- Two 0.1 cases used `"0.2"` as an unsupported version; they now use
  `"0.99"`, with the same IDs and meaning.
- Draft release notes for 0.2, [docs/release-notes-0.2.md](docs/release-notes-0.2.md).
- The reviewer guide covers the 0.2 working draft: a reading path and
  seven questions for views (fit, what a view draws, ghosts, loop
  icons, styles, deferred features, implementing the selection), and
  the decision range D1–D63.
- D63, after two AI cold reads of the 0.2 views
  ([docs/cold-read-review-0.2.md](docs/cold-read-review-0.2.md)): a
  view's identity is computed from a normalized form (empty values and
  `"boundaryLinks": "hide"` dropped); links between two ghost nodes are
  not drawn; `idPrefix: [""]` matches every node and link (the 0.2
  schema allowed only non-empty strings); views stay beside or above
  their model; a display label SHOULD name the same variable; style
  rules may carry a `description` for legends. Both validators and the
  schema follow.
- Clarifications in spec 0.2 from the same reviews: numbers in view
  fields (3.6, 11.2); partial loops (14.6); a model's own findings in a
  view run, the order of checks and the model identity needed for
  `view.model-changed` (14.3); the only `kind` is `"view"`; a formula
  for curvature (14.8); what is left to tools. The registry lists the
  view codes' clauses, and the result schema types `selection`.
- Thirteen new conformance cases for views, 198 in all (45 for 0.2).
  Warnings are compared in any order, as both runners already did.
- Spec 0.2, 14.5: the comparison of ghost nodes with Vensim's shadow
  variables and Stella's ghosts is checked against both vendors'
  documentation and cited; Stella's term is "ghost".
- The sdist includes the spec, the suite design, the examples and
  `LICENSE-docs`, so the tests run from it.
- The release checklist has a readiness review for 0.2 and the steps
  still to do.
- The "Publish schemas" workflow publishes, from a tag `vA.B.C`, only
  the schemas of spec versions up to `A.B` (D59). A 0.1 patch release
  from `main`, which holds the draft 0.2 schema, no longer publishes
  that draft; v0.2.0 will publish both.
- Two example views of the `workshop` model: the staff group's
  diagram, with the managers' variables as ghost nodes, and an
  overview with positions, styles, a display label and a model pin.
  `tests/test_examples.py` checks what each one draws.
- The tests check the 0.2 working draft as well as 0.1: its Appendix A
  examples match their conformance cases, and the patterns of its
  Section 3.8 appear in the 0.2 schema.
- The Java implementation supports the 0.2 working draft and view
  documents, written from Section 14 of the spec: the view schema,
  the model reference, the selection, the view codes, and a view's
  identity and selection in its output. Both implementations now run
  every conformance case.
- Spec 0.2, Section 14.1: the namespaces in a view's `extensions`
  objects, its own and its style objects', are checked as in Section
  10.2. Section 14.2 and 14.7 already applied Section 10; the Python
  validator did not check them, which writing the Java implementation
  from the spec found. A new case,
  `invalid/view-extension-invalid-namespace`, brings the 0.2 cases to
  32.
- D62: a view whose model path names another view, or any file with a
  `kind` member, gets the new include-stage error
  `view.model-not-a-model`.
- The schema's permanent address, `https://w3id.org/cldif/schema/0.1`,
  works (perma-id/w3id.org#7635), and SchemaStore lists `*.cldif.json`
  (SchemaStore/schemastore#7026), so editors that use it check CLDIF
  files against the schema. Recorded in the release checklist and the
  publication notes.

### Changed

- `main` now carries version `0.2.0.dev0`.
- The reviewer guide no longer calls 0.1 a draft, and gives the
  maintainer's email address for feedback not meant for the public.
- CI runs its macOS jobs on GitHub's Intel runner (`macos-26-intel`)
  instead of `macos-latest`, whose arm64 runners were short of
  capacity: about 40% of macOS jobs never started and were dropped.

## [0.1.0] - 2026-12-21

CLDIF 0.1, the first release. Since 0.1.0rc1: three renames (D56),
the meaning of delay (D57), the last cold-read findings (D58), a
published address for the JSON Schema (D59), an outcome for every
review finding, and two conformance cases (153 in all).

### Added

- A PyPI badge in the README, now that 0.1.0rc1 is on PyPI.
- Two informative notes from the expressiveness review: how to
  record a figure-eight dynamic such as Escalation's (spec 8.3,
  finding 1), and where to put numeric link weights until
  `cldif.fcm` is defined (spec 10.2, finding 5).
- D56: spec 12.8 says that a code's first segment names what the rule
  is about, not its stage; that a code never changes between error and
  warning; and that a clause split later keeps its name for one part.

- D59: the JSON Schema's `$id` becomes
  `https://w3id.org/cldif/schema/0.1`, its published address, which
  redirects to a copy on GitHub Pages. A new workflow,
  `.github/workflows/pages.yml`, publishes each released version's
  schema from the final release tags.
- D58, settling the last seven cold-read findings: the order of
  authority is prose, then suite, then schema (2.1); a URI or date
  that matches its pattern is conforming, so `2026-02-30` is (3.8);
  flattening and identity are a further conformance class (13.2);
  "unchanged" extensions means an equal JSON value (10.3); only
  validators are barred from fetching `sameAs` and evidence URIs (4.3,
  7.8); archetype roles may be extension roles until v0.3 (6.3); tools
  that import loops SHOULD derive their polarity (13.3).
- Two conformance cases (153 in all): `invalid/json-empty-file` and
  `valid/empty-collections`.
- Spec Appendix D, notes for implementers on known library traps:
  decoders, duplicate keys, whole-value patterns, lookahead, the two
  string orders, number formatting, `__proto__` and file paths.
- D57: a link's delay, and its `delayDetail.magnitude`, are measured
  against the time horizon of the problem, not against the other links
  (spec 7.6).

### Changed

- Every finding of the four cold reads now has a recorded outcome in
  `docs/cold-read-review.md`. The wording fixes among them clarify the
  spec without changing validation: one name for document members,
  the loop checks that are skipped after a failure, which files are
  followed after an error, the pin hash against identity, terms
  defined in 2.3, and informative notes in 3.1, 6.1, 7.5 and 8.5.
- Editorial pass from the cold reads (no change to validation):
  obligations written with a lowercase "may" are now in capitals, and
  every warning is a MUST for validators; the core roles, `confidence`,
  `strength` and the provenance `status` values are defined more
  precisely; spec 12.4 gathers every rule that locates a finding by
  ordering IDs or paths, and 9.5 says a duplicate ID is reported at
  every definition after the first.
- D56 renames, settling the naming findings of the standards cold
  read before 0.1.0. **Reports and test cases that use the old names
  must be updated.**
  - Error code `model.dangling-reference` → `link.unknown-endpoint`.
  - Warning code `link.opposing-mechanisms` →
    `link.opposing-mechanisms-unsplit`.
  - Clause name `validation.order` → `validation.id-order`.
  - Cases `invalid/model-dangling-reference` →
    `invalid/link-unknown-endpoint`,
    `invalid/model-dangling-reference-to-loop` →
    `invalid/link-unknown-endpoint-to-loop`,
    `invalid/model-dangling-source-in-fragment` →
    `invalid/link-unknown-source-in-fragment`, and
    `valid/warning-opposing-mechanisms` →
    `valid/warning-opposing-mechanisms-unsplit`.

## [0.1.0rc1] - 2026-12-19

The first release candidate of CLDIF 0.1, published for review: the
draft specification, the JSON Schema, the reference validator, the
conformance suite (151 cases) and a second implementation in Java.
Everything below is the design work that led to it. Error codes and
clause names may still be renamed before 1.0, but never reused (D48).

### Added

- Decisions D49–D55, accepting proposals P16–P22 from the cold reads
  and the expressiveness test:
  - D49: a link's polarity is the effect through its own mechanism;
    parallel links of opposite sign do not conflict; ratchets,
    reversals over time and missing links are explained (spec 7.1–7.3).
    The Appendix A example is reworked.
  - D50: `moderatedBy` on any link (spec 7.10), with the new error
    `link.moderated-by-unknown-node`; `interaction` now means the sign
    depends on another variable, and `regime-dependent` that it depends
    on the link's own variables.
  - D51: flattening sorts `roles`, `tags`, `sameAs`, `dependsOn` and
    `moderatedBy`, and omits a loop's `"polarity": "unknown"`, so order
    no longer changes a model's hash. **Hashes of models with such
    arrays out of order change.**
  - D52: include paths reject U+007F–U+009F as well as U+0000–U+001F.
  - D53: `metadata.language`, a BCP 47 tag (RFC 5646, checked
    2026-12-19).
  - D54: the error `include.unreadable`, for a file that exists but
    cannot be read.
  - D55: tools SHOULD update named loops when they split a link (spec
    13.3); notes on loop repair (8.1) and disputed signs (7.4).
- Ten conformance cases for D50–D53 (151 in all), and the
  `spec-example`, `all-members`, `roles` and `loop-polarity-agreement`
  cases updated. Both implementations pass all of them, and
  differential fuzzing, extended to the new members, found no
  disagreement on 21,000 models.
- Four AI cold reads of the draft (practitioner, researcher,
  standards editor, implementer), kept in `docs/cold-reads/`, and
  their triage in `docs/cold-read-review.md`. They stand in for
  outside review, weakly.
- Proposals P16–P22 from the cold reads and the expressiveness test,
  awaiting decision (spec Appendix B, Q31–Q37): polarity per
  mechanism, `moderatedBy`, order-free arrays in the hash, control
  characters in include paths, `metadata.language`, a code for
  unreadable files, and keeping named loops through edits.
- Three conformance cases (141 in all) for empty values of the wrong
  type, such as `"nodes": []`, which are `schema.invalid`.
- An expressiveness test, `docs/expressiveness-review.md`, with 15
  made-up example models in `examples/` (eight system archetypes,
  ambiguous and split links, a moderated effect, a contested link, a
  self-loop, a three-file workshop model, multilingual labels), all
  checked by `tests/test_examples.py`. Main findings: a moderated
  effect cannot keep its sign, and figure-eight dynamics such as
  Escalation's cannot be named as loops.
- Decision D48, accepting proposal P15: error codes, warning codes,
  clause names and conformance case IDs freeze at 1.0 rather than at
  0.1. Before 1.0 a release may rename or remove them, listing each
  change in the changelog and the spec; they are never reused. Spec
  2.5 and 12.8, Appendices B and C, the suite design, AGENTS.md, the
  reviewer guide, the release notes and the release checklist say so.
  Outside review no longer has to come before 0.1, only before 1.0.
- `cldif strip-provenance MODEL`, which removes every `provenance`
  member from the nodes and links of a valid model before it is
  shared, as D23 promised and spec 7.9 recommends. It updates the
  include hash pins the change would break (innermost files first),
  rewrites only files that change, and prints the model's new
  identity. `--out DIR` writes a stripped copy instead, and `--check`
  only reports (exit 1 if any provenance is found).
- A reviewer guide, `docs/reviewer-guide.md`: reading paths for CLD
  practitioners, standards reviewers and implementers, 13 questions
  that matter most before codes and clause names freeze, and how to
  send feedback. Linked from the README.
- A release checklist, `docs/release-checklist.md`, with a readiness
  review of v0.1. Four gaps to settle before the release: outside
  review, the provenance stripping D23 promises, the unchecked
  *Business Dynamics* citation, and relative links in the README,
  which is also the PyPI page. Draft release notes,
  `docs/release-notes-0.1.md`.
- Error Prone static analysis of the Java implementation, in CI (a new
  `java-lint` job) and locally with `implementations/java/error-prone.sh`,
  which downloads pinned, checksummed jars from Maven Central. Its
  first run found no bugs; four style findings were fixed (an
  arrow-form `switch`, boolean literals, and `split("/", -1)` to match
  `normalize`). A README badge links to Error Prone.
- Decisions D44–D47, accepting proposals P11–P14 of the sixth
  consistency review:
  - D44: include paths are normalized before lookup, so segments that
    a `..` removes need not exist (spec 9.3).
  - D45: files may nest arrays and objects at most 64 levels deep; a
    deeper file is the new parse-stage error `json.too-deep` (spec
    3.1, 12.5). Both validators measure depth before building deeper
    values, so their answer no longer depends on the parser or the
    Python version.
  - D46: what a validator that reports every error reports for
    several include cycles, hash pins on files that failed the schema
    stage, and duplicated IDs (spec 9.4, 9.5).
  - D47: `expect.hash` in conformance cases and `hash` in the result
    protocol, compared when both are present. Every valid case gives
    it, and `cldif validate --json` now prints it.
- 12 more conformance cases, for 138 in all, for D44–D46, including a
  second `multi-fault` case. The differential fuzzer now also
  generates files on both sides of the nesting limit, and compares
  the `hash` member of the result protocol; 23,000 models showed no
  disagreement.
- A second implementation, `implementations/java/Cldif.java`: a
  complete validator in one dependency-free Java file (Java 21 or
  later), written from the prose specification. It passes all 126
  conformance cases. `implementations/differential_fuzz.py` compares it
  with the reference validator on random models; 18,000 models showed
  no disagreement. CI runs the Java suite on Linux, macOS and Windows,
  and 2000 fuzzed models.
- 90 more conformance cases, for 126 in all: edge cases in every
  stage (byte-order marks, escaped duplicate keys, the edges of the
  double range, trailing newlines against patterns, exact-case and
  trailing-dot include paths, cycle and duplicate-ID locations, JSON
  Pointer escaping, every row of the loop polarity table), RFC 8785
  through include hash pins (`canonical-bytes`), the spec's Appendix A
  example, one `multi-fault` case, and a generated 2000-node `scale`
  case with its generator, `conformance/generators/scale_ring.py`.
  Tests check that include and model errors in cases give a pointer,
  that single-fault cases expect one error, and that the example case
  matches the spec.
- Decisions D42 (error codes that a single-version validator cannot
  reach, starting with `include.version-mismatch`) and D43 (how the
  conformance runner compares warnings).
- CI on GitHub Actions: ruff, mypy (strict), the tests on Python
  3.11–3.14 and on macOS and Windows, the conformance suite, and a
  package build check. CI badges in the README.
- `.gitattributes`, keeping LF line endings so the conformance files'
  bytes are the same on every platform.
- First draft of the v0.1 JSON Schema,
  `src/cldif/schemas/cldif-0.1.schema.json` (draft 2020-12).
- The Python reference validator, package and command `cldif`:
  `validate` (with `--json` for the result protocol), `flatten`,
  `hash`, `fmt` and `conformance`. It is packaged for pip and PyPI
  but not yet published.
- The first conformance suite: 36 cases, with one invalid case for
  every v0.1 error code except `include.version-mismatch`, which no
  single-version validator can reach. Also a valid case for each
  warning, and `error-codes.json`.
- A pytest suite of 308 tests, including the RFC 8785 number examples
  and checks that the spec, the design document and
  `error-codes.json` agree.
- Draft of the normative v0.1 prose specification,
  `docs/spec/cldif-0.1.md`, covering model documents, includes,
  extensions, flattening, hashing, validation and conformance.
- Stable clause names for every normative section of the spec (D35).
- Decisions D30–D35: specific error codes come only from validator
  checks (D30); document members are root-only (D31); answers to the
  spec's drafting questions (D32); extension role names (D33); files
  must be I-JSON, and how RFC 8785 applies (D34); clause names (D35).
- Error codes `version.unsupported`, `json.not-i-json`,
  `include.document-member-in-fragment`,
  `link.depends-on-without-interaction` and `node.invalid-role`.
- `AGENTS.md`, with guidance for contributors and coding agents, and
  this changelog.
- A provenance table in `AGENTS.md` recording the Claude model and
  Claude Code version that created each file, and `CLAUDE.md`, which
  imports `AGENTS.md` for Claude Code.
- README, CC BY 4.0 license for the specification and documentation,
  Apache-2.0 license for code, and `.gitignore`.
- Design documents: prior-art review, decisions D1–D29 with the scope
  and non-goals, conformance suite design with the error-code registry,
  risk assessment, and publication venues.

### Changed

- The README is rewritten as the PyPI page: installing with
  `pip install --pre cldif`, a first model with its real output, a table
  of commands, the Python API, where to get the conformance suite, and
  development steps. `tests/test_readme.py` now checks that the example
  is valid and that the output shown is what the validator prints.
- Editorial fixes from the cold reads, none changing what is valid:
  spec 3.9 says empty values count as absent only when of the member's
  own type; 3.4 and 9.7 agree with 3.9 on empty root-only members;
  11.1 no longer overstates which documents hash the same; 14 no
  longer defers the `interaction` reason that 7.5 defines; 3.1 says
  brackets in strings don't count towards depth; 12.1 and the suite
  README say multi-fault cases are only for validators that report
  every error; the reviewer guide and suite README name the JSON
  Schema.
- README links are now absolute URLs to the repository, so they work
  on PyPI, where the README is the package page (gap 4 of the release
  checklist). A test keeps them absolute and checks that each names a
  file, folder or heading that exists.
- Spec 7.3 no longer cites *Business Dynamics* (Sterman 2000), Table
  5-1, which had only been cited from secondary sources; it relies on
  Sterman (2001), which was checked. Appendix B, the risk assessment
  and the release checklist record this, and gaps 2 and 3 of the
  checklist as settled.
- Risk assessment brought up to date: every risk now ends with a
  status line (resolved, by which decision, or still open). Sources
  checked for the "To verify before citing" list: the two polarity
  definitions and Richardson's critique (through Schaffernicht 2007
  and Sterman 2001; Richardson 1997 itself now needs a login), fuzzy
  cognitive maps (Osoba and Kosko 2019), and Levins' loop analysis
  (signed digraphs confirmed; the claim that self-loops are central
  only partly). *Business Dynamics* Table 5-1 still needs the book.
- Sixth consistency review, of the spec, schema and reference validator
  against each other. Four questions it raised became proposals P11–P14
  and questions Q26–Q29 in the spec's Appendix B, since accepted as
  D44–D47: segments before a `..` in include paths, a
  nesting-depth limit, what a validator that reports every error
  reports, and model hashes in the conformance suite. Editorial fixes:
  the spec's basis is D1–D43, Appendix C cites D42 and D43, and D40
  points to D41.
- Renamed the GitHub repository to `badass-data-science/cldif`, to
  match the package and command names (D28). The README badge and the
  project URLs in `pyproject.toml` use the new name. GitHub redirects
  the old URLs.
- `extension.invalid-namespace` moved from the schema stage to the
  model stage (D30).
- `include.version-mismatch` compares major and minor versions while
  below 1.0 (D29.6).
- An asserted `"ambiguous"` loop polarity is now checked: an error when
  the derived polarity is definite, a warning when it is unknown
  (D32.12).
- Conformance cases cite spec clause names instead of decision IDs
  (D35).
- The extension-schema mapping of D18.5 is deferred beyond v0.1
  (D32.17).
- The counterfactual link polarity definition (D19) is now cited to
  Sterman (2001), *California Management Review* 43(4), pp. 18–19,
  after checking that source.
- The hash form's use of RFC 8785 was checked against the RFC (D34).
- First consistency review of the spec (D36): a default JSON Pointer
  for model-stage findings; locations for `include.cycle`,
  `include.hash-mismatch` and `include.version-mismatch`; at most one
  `loop.duplicate-cycle` warning per loop; a corrected I-JSON number
  rule; and editorial fixes.
- Invalid role names are now reported as `node.invalid-role` in the
  model stage, with a pointer, instead of `schema.invalid` (D37).
- Second consistency review of the spec (D38): the schema uses
  patterns, not `format`, for URIs and dates (new Section 3.8);
  `include.outside-root` is checked before `include.not-found`;
  findings report normalized file paths; and editorial fixes.
- Third consistency review of the spec (D39): patterns are ECMA-262
  and must match the whole value; URI patterns are ASCII-only; include
  paths get a pattern; a `..` above the root directory, or a symbolic
  link leading outside it, is `include.outside-root`.
- Fourth consistency review of the spec (D40): a defined error for a
  missing or malformed `cldif` field; include paths must match stored
  names exactly, including case, and have no empty segments; empty
  optional arrays and objects count as absent everywhere (new Section
  3.9); patterns for the include hash and spec version; requirement
  keywords removed from informative sections.
- Fifth consistency review of the spec (D41): `version.unsupported`
  points to `/cldif`; version numbers have no leading zeros; a note
  recommends ASCII file names for shared models.

### Fixed

- The reference validator reported an integer with more than 4300
  digits as `json.parse-error`, because of Python's limit on digits in
  `int()`. It is now `json.not-i-json`, like any other integer too
  large for a double (spec 3.1).
- `cldif hash`, `cldif flatten`, `cldif fmt`, `cldif validate --json`
  and include hash pins crashed on deeply nested extension data
  (Python's recursion limit). The serializer is now iterative.

[Unreleased]: https://github.com/badass-data-science/cldif/compare/v0.2.0rc1...HEAD
[0.2.0rc1]: https://github.com/badass-data-science/cldif/compare/v0.1.0...v0.2.0rc1
[0.1.0]: https://github.com/badass-data-science/cldif/compare/v0.1.0rc1...v0.1.0
[0.1.0rc1]: https://github.com/badass-data-science/cldif/releases/tag/v0.1.0rc1
