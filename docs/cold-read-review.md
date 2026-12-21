# Cold reads of CLDIF 0.1, and what was done about them

On 2026-12-19, with no outside reviewers available, four Claude models
were each asked to read the draft in one reviewer role from
[reviewer-guide.md](reviewer-guide.md) and answer its questions. Each
had read-only access to a snapshot of the repository and wrote a
review. The reviews are kept as written in
[cold-reads/](cold-reads/):

| Role | Model | Review |
|---|---|---|
| CLD practitioner and teacher | Claude Opus 5.5 | [practitioner.md](cold-reads/practitioner.md) |
| CLD researcher | Claude Sonnet 5.5 | [researcher.md](cold-reads/researcher.md) |
| Standards editor | Claude Sonnet 5.5 | [standards.md](cold-reads/standards.md) |
| Implementer (Rust or JavaScript) | Claude Haiku 5.5 | [implementer.md](cold-reads/implementer.md) |

**These are not human reviews.** The reviewers come from the same
family of models that wrote the spec, so they may share its blind
spots, and they report some things from memory. They are a cheap first
pass, not a substitute for the outside review that is still needed
before 1.0 (D48, [release-checklist.md](release-checklist.md) gap 1).

Every finding below was checked against the spec, the schema or the
validators before being acted on. Findings that more than one review
raised independently are marked with the reviews that raised them.

## Findings that did not hold

- **"A first-error validator fails the multi-fault cases"**
  (implementer, as a blocker). The suite design already says that
  those cases test only validators that report every error
  ([conformance-suite-design.md](conformance-suite-design.md),
  principle 3). Spec 12.1 and `conformance/README.md` did not say so;
  they do now (fix E6).
- **"`deprecated` in the case schema is undefined"** (implementer). It
  is defined in the suite design. The snapshot left that out.
- **"`conformance/generators/` is missing"** (implementer). It is in
  the repository; the snapshot left it out.
- **"`include.version-mismatch` can never fire"** (standards, as a
  blocker; implementer). True, but already known and recorded (D42,
  `conformance/README.md`). The cost the standards review pointed
  to, a code nothing can emit frozen for ever, is gone since D48: the
  code can be removed before 1.0 if it is still unreachable.

## Fixed now (no change to what is valid)

| | Finding | Raised by | Fix |
|---|---|---|---|
| E1 | Spec 3.9 read literally makes `"nodes": []` and `"delay": {}` valid; the schema rejects them | implementer (blocker) | 3.9 says the rule applies only to empty values of the member's own type; three new suite cases (`schema-empty-array-for-object`, `-for-string`, `schema-empty-object-for-boolean`) |
| E2 | Spec 3.4 and 9.7 say root-only members may not appear in a fragment, while 3.9 says empty ones are absent | implementer | 3.4 and 9.7 say "with a non-empty value" |
| E3 | Spec 11.1 claims that documents which mean the same thing hash the same; reordering `roles` or `tags` changes the hash | standards (blocker) | 11.1 says exactly what the omission rule covers and lists what still changes the hash; P18 proposes going further |
| E4 | Spec 14 defers "interaction effects" while 7.5 defines `interaction` | researcher | 14 says what is deferred: interaction effects beyond naming the variable an ambiguous link depends on |
| E5 | Spec 3.1 item 5 does not say that brackets inside strings don't count | implementer | Added |
| E6 | Spec 12.1 allows stopping at the first error, and the suite README requires the full set for multi-fault cases | implementer | Both say multi-fault cases apply only to validators that report every error |
| E7 | The normative JSON Schema is not named in the reviewer guide or the suite README | implementer | Both name it |

## Proposed, then accepted

Findings that would change meaning or validity became proposals
P16–P22, each with a recommendation. The maintainer accepted all seven
on 2026-12-19 as D49–D55 (questions Q31–Q37 in spec Appendix B are
settled).

| | Proposal (decision) | Raised by |
|---|---|---|
| P16 (D49) | Polarity is the effect through each link's mechanism; parallel links of opposite sign are not a contradiction; ratchets and reversing effects; a missing link claims nothing; rework Appendix A | practitioner (blocker), researcher (blocker) |
| P17 (D50) | `moderatedBy` on any link, so a moderated effect keeps its sign; sharper `interaction` and `regime-dependent` | practitioner, researcher, [expressiveness review](expressiveness-review.md) |
| P18 (D51) | Order-free arrays (`roles`, `tags`, `sameAs`, `dependsOn`) are sorted when flattening, so their order does not change the hash | standards (blocker) |
| P19 (D52) | Include paths reject every Unicode control character, as the prose says; the pattern misses U+007F–U+009F | implementer |
| P20 (D53) | `metadata.language`, a BCP 47 tag for the labels | practitioner |
| P21 (D54) | A code for a file that exists but cannot be read | implementer |
| P22 (D55) | Tools SHOULD update named loops when they split a link; how to record a disputed sign | researcher, practitioner |

## Not changed now

**Already deferred** (spec 14, risk assessment): variants and competing
models (all four reviews touch on this), multilingual labels, links to
XMILE models, reference modes, archetype instances (v0.3), numeric
weights for fuzzy cognitive maps (`cldif.fcm` stays reserved).

**Extension roles until there is demand:** `flow`, `latent`, and a
"problem variable" role (practitioner, researcher). Extension roles
already carry them; a core role can be added in a later 0.x release.

**Decided, with reasons in the log:** loops as lists of link IDs (D10;
the practitioner agrees, the researcher would prefer node lists, which
break under the same edit; P22 softens the cost); an asserted loop
polarity that does not match is an error (D17); the include rules for
symlinks and exact names (D39, D40).

**Editorial pass** (done 2026-12-21, before 0.1.0):

- Obligations written with a lowercase "may" (standards A10): now in
  capitals, and every warning is stated as something a validator MUST
  report (spec 3.1, 6.3, 7.5, 8.5, 10.2, 12.3, 13.2).
- Unclear wording on `goal`, `policy`, `exogenous`, `stock`, delay
  `magnitude`, `confidence` and `strength` (practitioner, researcher):
  reworded in spec 6.3 and 7.7, with the provenance `status` values
  defined in 7.9. Delay and its magnitude are now measured against the
  problem's time horizon (D57, spec 7.6). The role and `policy`
  definitions take the practitioner's suggested readings: `goal` is
  the desired state, and `policy` covers both decision rules and
  levers.
- Whitespace-only labels, and duplicate-label checks that ignore case
  and spacing (practitioner): **deferred past 0.1**. A later 0.x
  release can add them as warnings without making any valid model
  invalid. Listed in the risk assessment.
- The ordering rules of 9.4, 9.5 and 12.4 (standards A7): gathered in
  spec 12.4, which now lists every finding located by an order. 9.5
  says that every definition after the first is reported, and 12.1
  says that validity is the result validators always agree on.
- Notes for implementers on known library traps (implementer): spec
  Appendix D.

**Names** (standards N1–N12): settled on 2026-12-21 by D56, before
0.1.0. Three names were changed: `model.dangling-reference` became
`link.unknown-endpoint` (N2), `link.opposing-mechanisms` became
`link.opposing-mechanisms-unsplit` (N5), and the clause
`validation.order` became `validation.id-order` (N10). Spec 12.8 now
says what a code's first segment means (N3), that a code never changes
severity (N7), and how a clause is split (N12). The rest are kept,
with reasons in D56, including clause names that look like their error
codes (`loop.closed` and `loop.not-closed`, N11).
