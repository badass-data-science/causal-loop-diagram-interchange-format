# Reviewer guide for CLDIF

Thank you for reviewing CLDIF. This guide says what to read, which
questions matter most, and how to send feedback.

## What CLDIF is

CLDIF, the Causal Loop Diagram Interchange Format, is a proposed open
standard for causal loop diagrams (CLDs) in JSON. A CLDIF model
records variables, causal links with their polarity, and named
feedback loops, as model data rather than drawing attributes, so that
tools can validate, version and exchange CLDs. Version 0.1, released,
covers models. The 0.2 working draft adds **views**: separate files
that pick part of a model and say how to draw it. Analysis documents
come later.

## Why your review matters now

Version 0.1 was released on 2026-12-21, but it is not final. Error codes
and clause names can still be renamed in 0.x releases; they freeze at
1.0 (spec 2.5 and 12.8, D48). Changing the meaning of a field gets much
harder once tools depend on it. So the earlier something wrong, missing
or badly named is found, the cheaper it is to fix. This holds most of
all for views, which are still a working draft: nothing about them is
released yet.

The specification, the two validators and the conformance tests were
all written with the same AI model, under the maintainer's decisions.
They agree with each other on every test, but they may share blind
spots. Your reading is the check they cannot give each other.

## What to read

Pick the path that fits you. Each takes about an hour. The released
spec is [docs/spec/cldif-0.1.md](spec/cldif-0.1.md); the 0.2 working
draft, [docs/spec/cldif-0.2.md](spec/cldif-0.2.md), is the same text
plus Section 14 on views.

- **If you build or teach causal loop diagrams:** spec Sections 1
  (what validation does and does not mean), 6 (nodes), 7 (links and
  polarity) and 8 (named loops), and the example in Appendix A.
- **If you work on data formats or standards:** spec Sections 2, 3
  (files and JSON rules), 9 (includes), 10 (extensions), 11 (canonical
  forms and hashing) and 12 (validation and error codes).
- **If you might implement CLDIF:** the JSON Schema
  ([cldif-0.1.schema.json](../src/cldif/schemas/cldif-0.1.schema.json),
  normative for syntax), the conformance suite
  ([conformance/README.md](../conformance/README.md)) and the result
  protocol, then spec Sections 3, 9, 11 and 12. Running the reference
  validator on a few cases is the quickest start:

  ```
  uv venv .venv && uv pip install -e .
  .venv/bin/cldif validate conformance/cases/valid/spec-example/files/model.cldif.json
  ```

- **If you want to review views (0.2):** Section 14 of the 0.2 draft,
  decisions D60–D63, and the two example views of one model in
  [examples/workshop/](../examples/workshop/): the staff group's
  diagram, with the managers' variables as ghost nodes, and an
  overview with positions and styles. The repository's validator
  checks a view and prints what it draws (the release on PyPI, 0.1.0,
  does not support views yet):

  ```
  .venv/bin/cldif validate --json examples/workshop/staff.cldif-view.json
  ```

  [cold-read-review-0.2.md](cold-read-review-0.2.md) lists what two AI
  cold reads found and what was deferred.

The reasons behind every rule are in
[design-decisions.md](design-decisions.md) (D1–D63); the spec cites
them. Known gaps are in [risk-assessment.md](risk-assessment.md).

## The questions that matter most

Answer any of them; you need not answer all. The clause name after
each question is what to cite in your feedback.

### For CLD practitioners and researchers

1. **Polarity.** A positive link means that an increase in the cause
   makes the effect higher than it would otherwise have been
   (counterfactual, following Sterman 2001). Does that match how you
   label links, including links into stocks? (`link.polarity-meaning`,
   Section 7.3)
2. **Ambiguous links.** An ambiguous link gives one reason:
   `regime-dependent`, `opposing-mechanisms` or `interaction`. Are
   these the right three? Would you use them? (`link.ambiguity`, 7.5)
3. **Node roles.** The core roles are `stock`, `exogenous`, `goal` and
   `policy`. Is one missing, or one you would never use?
   (`node.roles`, 6.3)
4. **Named loops.** A named loop is a list of link IDs, so inserting a
   variable on one of its links breaks it until the loop is edited.
   Is that acceptable, given that tools can repair loops? (`loop.links`,
   8.1)
5. **Loop polarity.** An asserted loop polarity that contradicts the
   links is an error; one that cannot be checked (because a link is
   `unknown` or `ambiguous`) is only a warning. Is that the right
   line? (`loop.polarity`, 8.5)
6. **Scope.** Is there something you record about a CLD today that
   CLDIF has no place for, even in extensions? Is anything deferred
   (0.1 spec Section 14) that you would need from the start? Views
   now have a draft and questions of their own, below.

### For format and standards reviewers

7. **Names.** Are the error codes (12.5–12.7) and clause names clear,
   and do they say what they mean? They can be renamed until 1.0, but
   every rename costs tools an update. (`validation.errors`, `validation.warnings`)
8. **Includes.** A model can be split across files, but nothing
   overrides anything, and document metadata lives only in the root
   file. Is that too strict for real use? (`include.merge`,
   `include.root-members`, 9.5 and 9.7)
9. **Extensions.** One namespaced `extensions` object per element,
   with a closed core. Is the namespace grammar right? Is anything
   missing that would make people put data in labels instead?
   (`extension.namespaces`, 10.2)
10. **Identity and hashing.** A model's identity is the SHA-256 of its
    flattened form under RFC 8785. Is that the right definition of
    "the same model"? (`hash`, 11.2)
11. **Clarity.** Is any sentence of the normative text open to two
    readings? Those are the bugs we most want to find.

### For implementers

12. **Implementability.** Could you write a validator from the spec
    alone? Where did you have to guess? The conformance cases settle
    what the text leaves unclear (13.4); say where a case surprised
    you.
13. **JSON rules.** Files must be I-JSON, without duplicate keys, and
    at most 64 levels deep (`file.encoding`, 3.1). Can your JSON
    parser enforce these?

### For everyone: views (0.2 working draft)

Clause names and sections below are those of the 0.2 draft.

14. **Fit.** Do views match how you build and present CLDs: one model,
    several diagrams, each picking variables by ID, loop, role, tag
    or ID prefix? Which presentation that you need can a view not
    express? (`view.selection`, 14.4)
15. **What a view draws.** Every link between selected variables is
    drawn, even if the view did not ask for it, so showing one loop
    may also show other links among its variables. Would that surprise
    your readers? (`view.selection`, 14.4)
16. **Ghosts.** With `"boundaryLinks": "ghost"`, a link that leaves the
    selection is drawn to a ghost of the variable outside it. Links
    between two ghosts are not drawn: a view shows its selection and
    one step beyond. Is that the right line? (`view.boundary`, 14.5,
    D63)
17. **Loop icons.** A loop's R or B icon is drawn only when the whole
    loop is drawn, and a view is warned about a cut loop only if it
    names that loop. Right? (`view.loops`, 14.6)
18. **Styles.** A view can set shape, color, emphasis (normal, strong,
    muted), curvature and a display label, but can never hide a
    polarity sign or a delay mark. Is that the right small set? Is
    anything essential missing? (`view.styles`, `view.marks`, 14.7
    and 14.11)
19. **What comes next.** Several features were deferred: loop-by-loop
    presentation, styling loop icons, annotations and sector boxes,
    among others ([cold-read-review-0.2.md](cold-read-review-0.2.md),
    "Deferred to a later release"). Which would you need first?
20. **Implementing views.** Could you compute what a view draws from
    14.4–14.6 alone? The suite's 45 cases for 0.2 give the expected
    selection for every valid view (13.4).

## How to send feedback

- Open an issue at <https://github.com/badass-data-science/cldif/issues>,
  one issue per topic, and cite the clause name (for example
  `link.polarity-meaning`) or the decision number (for example D19).
- Short answers are welcome: "question 3: we also mark variables as
  *auxiliary*, and would want that role" is useful.
- If you would rather not comment in public, email the maintainer,
  Emily Marie Williams, at <emw314159@gmail.com>.
- Please use made-up examples only, not models of real
  organizations: the project uses synthetic models throughout (D29.4).

Every finding is answered: it becomes a decision, a fix, or a recorded
"won't change" with the reason. Answers are recorded in the decisions
log and the changelog.

## Not in scope for this review

Analysis documents (planned after 0.2), converters from other tools,
and the planned Lean formalization. Comments on them are welcome, but
they are not under review yet.
