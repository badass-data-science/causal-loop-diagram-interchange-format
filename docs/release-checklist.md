# Release checklist for v0.1

What has to happen before CLDIF 0.1 is released, and the steps of the
release itself. The readiness review below was done on 2026-12-19,
after decision D47. Tick items as they are done, and keep this file
for later releases.

Nothing here is published without the maintainer's go-ahead: no tag,
no GitHub release and no upload to PyPI.

## Readiness review, 2026-12-19

Checked and ready:

- **Checks.** On `main`: ruff, ruff format, mypy (strict), 533 tests on
  Python 3.11–3.14 and on macOS and Windows, the conformance suite in
  Python and Java (151 of 151), Error Prone, differential fuzzing, and
  the package build. All pass in CI.
- **No open questions.** The decisions log has no proposals awaiting
  decision, and every question in spec Appendix B is settled.
- **Consistency.** Error codes agree across spec 12.5–12.7, the suite
  design and `conformance/error-codes.json` (checked by
  `tests/test_registry.py`). Decision ranges (D1–D55) agree in the
  README, the spec and the suite design.
- **Examples.** The README's example model and spec Appendix A both
  validate. The Appendix A example is a conformance case
  (`valid/spec-example`), and a test keeps it equal to the spec.
- **Links.** Every relative link and heading anchor in the Markdown
  files resolves.
- **Package.** `uv build` produces a wheel and an sdist that pass
  `twine check`. The wheel holds the package and the JSON Schema;
  the sdist also holds the tests and the conformance suite. The name
  `cldif` was free on PyPI on 2026-12-19.

Gaps found, to settle before the release:

1. **Outside review.** The spec, both validators and the tests were
   all written by the same AI model, so they may share blind spots.
   Since D48 (2026-12-19), error codes and clause names freeze at 1.0,
   not at 0.1, so this no longer has to happen before 0.1: review is
   sought through the release itself (see
   [reviewer-guide.md](reviewer-guide.md)). It still has to happen
   before 1.0. Meanwhile the
   [expressiveness review](expressiveness-review.md) and AI cold
   reads stand in for it, as weaker checks.
2. ~~**Provenance stripping.**~~ Settled 2026-12-19: D23 said the
   reference tool "can strip provenance before sharing", but `cldif`
   had no command for it. The maintainer chose to add one:
   `cldif strip-provenance`.
3. ~~**An unchecked citation in the spec.**~~ Settled 2026-12-19: spec
   7.3 and its References cited *Business Dynamics* (Sterman 2000),
   Table 5-1, from secondary sources. The maintainer chose to drop the
   citation; the spec relies on Sterman (2001), which has been
   checked.
4. ~~**The README on PyPI.**~~ Settled 2026-12-19: the README is the
   package's PyPI page, and 17 of its lines used relative links that
   would not resolve there. They are now absolute URLs to the
   repository's `main` branch, and `tests/test_readme.py` keeps them
   absolute and checks that each one names a file, folder or heading
   that exists.

## Release candidate

A release candidate is a tagged snapshot that reviewers can cite and
test, with the "unstable" notes still in place.

- [x] Gaps 2–4 above are settled.
- [x] `src/cldif/__init__.py`: `__version__ = "0.1.0rc1"`.
- [x] `CHANGELOG.md`: a `## [0.1.0rc1] - 2026-12-19` heading above the
      entries so far.
- [x] All checks pass on `main` after merging (2026-12-19, at f484bac).
- [x] Annotated tag `v0.1.0rc1` on `main`, and a GitHub pre-release
      from it, using [release-notes-0.1.md](release-notes-0.1.md).
      Done 2026-12-19.
- [ ] ~~Send the reviewer guide, with the tag, to the reviewers.~~
      Skipped for 0.1.0rc1: the maintainer knows no reviewers to send it
      to. Review is sought through the release itself (D48); outside
      review is still required before 1.0.
- [x] PyPI: published 2026-12-19 with the maintainer's go-ahead, at
      https://pypi.org/project/cldif/0.1.0rc1/ (uploaded by the
      maintainer with an API token; the file hashes match a build from
      the tag, and a clean install passes the suite). TestPyPI was not
      used.

## Final release

- [x] Findings so far (expressiveness review, cold reads, any outside
      review) are answered: each becomes a decision (D56, …), a fix,
      or a recorded "won't change", with the reasoning. Done
      2026-12-21: D56–D58 and the inventory in
      [cold-read-review.md](cold-read-review.md); expressiveness
      findings 1 and 5 by the notes in spec 8.3 and 10.2 (pull request
      #16). There was no outside review.
- [x] Replace the "working draft" and "unstable" notes with "0.x:
      names may be renamed before 1.0 (D48)". They are in the spec's
      status line, `conformance/README.md`,
      `docs/conformance-suite-design.md` and the README's status box.
      Done 2026-12-21.
- [x] Spec 12.8: list any renames since the previous release, or say
      there are none. Done 2026-12-21: three renames and four case
      IDs since 0.1.0rc1 (D56).
- [x] Spec status line: "Version 0.1, released YYYY-MM-DD"
      (2026-12-21).
- [x] `pyproject.toml`: classifier `Development Status :: 3 - Alpha`.
- [x] `src/cldif/__init__.py`: `__version__ = "0.1.0"`.
- [x] `CHANGELOG.md`: `## [0.1.0] - YYYY-MM-DD`, with links comparing
      tags.
- [x] All checks pass on `main` (64d27da, 2026-12-21).
- [x] Schema address (D59): GitHub Pages turned on for the
      repository, with "GitHub Actions" as its source, and the
      `github-pages` environment allowing tags matching `v*` as well as
      `main`, so the tag can deploy. Done 2026-12-21.
- [x] Annotated tag `v0.1.0`, and a GitHub release with the release
      notes. Done 2026-12-21.
- [x] PyPI upload, with the maintainer's go-ahead, by Trusted
      Publishing from `.github/workflows/publish.yml`. Done 2026-12-21:
      https://pypi.org/project/cldif/0.1.0/, uploaded by
      [run 50906535771](https://github.com/badass-data-science/cldif/actions/runs/50906535771)
      after the maintainer approved it. The files on PyPI match a
      local build from the tag (wheel sha256 `8d191565…`, sdist
      `0e4d6f1c…`), PyPI holds attestations for them, and a clean
      install on Python 3.11 passes the suite. Once, before the
      first upload: add a trusted publisher on PyPI for `cldif` (owner
      `badass-data-science`, repository `cldif`, workflow
      `publish.yml`, environment `pypi`), and protect the `pypi`
      environment on GitHub with a required reviewer. Then publishing
      a GitHub release uploads it; for 0.1.0, whose release came
      first, run the workflow by hand with the tag `v0.1.0`.
- [x] After the release: set `__version__` to `0.2.0.dev0`, and open
      a new "Unreleased" section in the changelog. Done 2026-12-21.
- [x] After the release (D59): check that the "Publish schemas"
      workflow put the schema at
      `https://badass-data-science.github.io/cldif/schema/0.1/cldif.schema.json`.
      Done 2026-12-21: served as JSON, byte-for-byte the repository's
      schema.
- [x] Then, with the maintainer's go-ahead, open the w3id.org pull
      request for `https://w3id.org/cldif/` and, once that redirect
      works, the SchemaStore catalog entry for `*.cldif.json`. Done:
      w3id.org pull request perma-id/w3id.org#7635, merged
      2026-12-24; `https://w3id.org/cldif/schema/0.1` redirects (302)
      to the Pages copy, which is byte-for-byte the repository's
      schema. SchemaStore pull request SchemaStore/schemastore#7026,
      merged 2026-12-25; the entry is in the live catalog at
      `https://www.schemastore.org/api/json/catalog.json`.

## Version 1.0

- [ ] Gap 1 (outside review) is closed.
- [ ] The freeze (D48): from 1.0 on, codes, clause names and case IDs
      are never renamed. Spec 2.5 and 12.8 say so without the "before
      1.0" allowance.

## Versions

The package version follows the spec version it implements: `cldif`
0.1.x implements spec 0.1, with PEP 440 pre-release suffixes
(`0.1.0rc1`) and patch releases for fixes that do not change the spec.
Git tags add a `v` (`v0.1.0`). Between releases, `main` carries the
next version with a `.dev0` suffix (`0.2.0.dev0`).

## Publishing a later release

From 0.1.0 on, publishing the GitHub release for a tag starts
`.github/workflows/publish.yml`. It checks the tag against
`__version__`, builds, runs the suite from the wheel and waits for the
maintainer to approve the `pypi` environment before it uploads. The
tag itself starts "Publish schemas" (`pages.yml`). A tag `vA.B.C`
publishes the schemas of spec versions up to `A.B` only, so a patch
release of 0.1 from a branch that holds the 0.2 draft schema does not
publish that draft; check the workflow's log, which lists each schema
it published or skipped. After the upload, check that the files on
PyPI match a local build from the tag.
