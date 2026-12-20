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
  Python and Java (138 of 138), Error Prone, differential fuzzing, and
  the package build. All pass in CI.
- **No open questions.** The decisions log has no proposals awaiting
  decision, and every question in spec Appendix B is settled.
- **Consistency.** Error codes agree across spec 12.5–12.7, the suite
  design and `conformance/error-codes.json` (checked by
  `tests/test_registry.py`). Decision ranges (D1–D47) agree in the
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
   Error codes and clause names are frozen once v0.1 is released (spec
   2.5, 12.8). See [reviewer-guide.md](reviewer-guide.md).
2. **Provenance stripping.** D23 says the reference tool "can strip
   provenance before sharing", but `cldif` has no command for it. Spec
   7.9 only says tools that publish models SHOULD offer it. Either add
   a command (for example `cldif strip-provenance`) or reword D23.
3. **An unchecked citation in the spec.** Spec 7.3 and its References
   cite *Business Dynamics* (Sterman 2000), Table 5-1, from secondary
   sources. Check it against the book, or drop the citation and rely
   on Sterman (2001), which has been checked.
4. **The README on PyPI.** The README is the package's PyPI page, and
   17 of its lines use relative links (`docs/…`, `LICENSE`,
   `pyproject.toml`) that will not resolve there. Before the first
   upload, make them absolute URLs to the repository, or rewrite them
   at build time (for example with the `hatch-fancy-pypi-readme`
   plugin).

## Release candidate

A release candidate is a tagged snapshot that reviewers can cite and
test, with the "unstable" notes still in place.

- [ ] Gaps 2–4 above are settled, or deliberately left for the final
      release.
- [ ] `src/cldif/__init__.py`: `__version__ = "0.1.0rc1"`.
- [ ] `CHANGELOG.md`: a `## [0.1.0rc1] - YYYY-MM-DD` heading above the
      unreleased entries.
- [ ] All checks pass on `main` after merging.
- [ ] Annotated tag `v0.1.0rc1` on `main`, and a GitHub pre-release
      from it, using [release-notes-0.1.md](release-notes-0.1.md).
- [ ] Send the reviewer guide, with the tag, to the reviewers.
- [ ] PyPI: only with the maintainer's go-ahead. TestPyPI first is a
      cheap rehearsal.

## Final release

- [ ] Reviewers' findings are answered: each becomes a decision (D48,
      …), a fix, or a recorded "won't change", with the reasoning.
- [ ] Gap 1 (outside review) is closed, and gaps 2–4 are settled.
- [ ] The freeze: remove the "unstable" and "working draft" notes.
      They are in the spec's status line, the last sentence of spec
      12.8, `conformance/README.md` and the README's status box.
- [ ] Spec status line: "Version 0.1, released YYYY-MM-DD".
- [ ] `pyproject.toml`: classifier `Development Status :: 3 - Alpha`.
- [ ] `src/cldif/__init__.py`: `__version__ = "0.1.0"`.
- [ ] `CHANGELOG.md`: `## [0.1.0] - YYYY-MM-DD`, with links comparing
      tags.
- [ ] All checks pass on `main`.
- [ ] Annotated tag `v0.1.0`, and a GitHub release with the release
      notes.
- [ ] PyPI upload, with the maintainer's go-ahead. Prefer PyPI Trusted
      Publishing from a GitHub Actions workflow to an API token.
- [ ] After the release: set `__version__` to `0.2.0.dev0`, and open
      a new "Unreleased" section in the changelog.

## Versions

The package version follows the spec version it implements: `cldif`
0.1.x implements spec 0.1, with PEP 440 pre-release suffixes
(`0.1.0rc1`) and patch releases for fixes that do not change the spec.
Git tags add a `v` (`v0.1.0`).
