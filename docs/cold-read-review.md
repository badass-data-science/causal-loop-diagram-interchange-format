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

## Findings not covered above (inventory of 2026-12-21)

Before 0.1.0 every finding in the four reviews was checked against
this page. These had no recorded outcome. Each now has one. Standards
findings are cited by their own numbers (A1–A19, N1–N12) or question
(Q7–Q10); implementer findings by theirs (P1, S1, I1, …);
practitioner and researcher findings by question number or by their
number under "Unclear text" (U1, U2, …).

### Fixed in the text (no change to what is valid)

| Finding | Raised by | Fix |
|---|---|---|
| "The one such checks" in 12.1 (A14) | standards | "The only such checks" |
| Three names for root-only members: "Root only", "Document-level members", `document-member` (Q7) | standards | 3.4 and 9.7 both say **document members**; the code and clause keep their names (D56) |
| `include.not-found` also covers a case mismatch and a directory (Q7) | standards | Said in 12.5 |
| A node ID in a loop's `links` (A11) | standards | 8.1 says it is `loop.unknown-link`, as the case `loop-unknown-link-names-node` already showed |
| Whether a loop that fails 8.1–8.3 gets later checks, and whether each bad item is reported (A5) | standards | Section 8: no later checks; every bad item reported. Both validators already did this |
| Whether a file that failed the schema, or has an include-stage error, is followed (A6, I7) | standards, implementer | 12.1: a file that fails `parse` or `schema` is not followed; one with an include-stage finding is. Both validators already did this |
| The pin hash and identity share a format with different inputs (Q10) | standards | 9.2 says the inputs differ |
| "Permitted" namespace undefined; `cldif` alone is redundant; extension roles and extension keys (Q9) | standards | 10.2 and 6.3 |
| Normative text without a keyword in 11.2 item 4 (A9, part) | standards | MUST added |
| Terms used without definition: collection, definite sign, stage (A13) | standards | Defined in 2.3 |
| A fragment with a document member is a "conforming file" (A15) | standards | 13.1 says this is a property of the model, checked in the `include` stage |
| Requirements on meaning rather than on documents (A17) | standards | 6.3 rewritten in the editorial pass; 7.3 and 7.6 are definitions |
| The byte-order mark rule differs from RFC 8259 | implementer | Note in 3.1 |
| Empty file not covered (P3) | implementer | New case `invalid/json-empty-file` |
| No case drops empty `nodes`, `links` and `loops` when flattening (F1) | implementer | New case `valid/empty-collections` |
| `{}` for `ambiguity` on a definite link, and `interaction` without `dependsOn` (S7, S8) | implementer | Note in 7.5 |
| Exact-name matching needs a method; Windows drops trailing dots (I2) | implementer | Appendix D |
| `expect.flattened` is a path; output for an invalid model (R2, F2) | implementer | `conformance/README.md` |
| 1.3 "real elementary cycles" (U18; researcher U17) | practitioner, researcher | "elementary cycles of the model's links" |
| A label should name a quantity (Q1.3) | practitioner | Note in 6.1 |
| The inflow sentence in 7.3 is an illustration (Q1.4; researcher U20) | practitioner, researcher | Marked informative |
| "Usually" in 7.5 rule 4; no split possible when mechanisms are unknown (U7) | researcher | "Where the mechanisms are known" |
| Whether a rotation counts as reordering (Q4, U14) | researcher | 8.1: it does (D16) |
| What an asserted polarity means over an ambiguous link; why `"unknown"` is not checked (Q5, U15, U16) | researcher | Note in 8.5 |

### Deferred past 0.1

Each can be added in a later 0.x release. Those that are new here are
also listed in [risk-assessment.md](risk-assessment.md).

- **Including files from outside the root directory** (standards Q8).
  The root directory is a validator's sandbox (D39); allowing other
  places needs an explicit, configured list, which is a design of its
  own.
- **Metadata or a license in fragments** (standards Q8). Shared
  fragments under their own license need a design for how fragment
  metadata combines with the root's.
- **Refining an imported element** (standards Q8): part of variants
  and overrides, already deferred.
- **Namespace labels starting with a digit** (standards Q9), such as
  `com.3m`. Loosening the grammar later is compatible.
- **A description on links and tags on loops** (standards Q9).
  Adding optional members is compatible.
- **A warning for a bare `"ambiguous"` with no reason** (researcher Q2).
- **Sign confidence**, separate from `confidence` in the link's
  existence (researcher Q6).
- **Kinds of evidence:** experimental, observational, correlational
  (researcher, causal inference).
- **Latent or unmeasured variables, and shared unmodelled causes**
  (researcher): extension roles meanwhile, as for `flow`.
- **Boundary, purpose and time horizon statements, and qualitative
  reference modes** (researcher Q6): `metadata.description`
  meanwhile. Reference modes were already deferred.
- **Information versus material links** (practitioner Q6, researcher
  Q6): an extension meanwhile.
- **Which group proposed or supports a link** (practitioner Q6):
  `provenance.addedBy` or tags meanwhile.
- **Loop storytelling order** (practitioner Q6), with presentation
  order, already deferred.
- **A mapping from Levins' loop analysis**, whose signs act on rates
  of change (researcher). Importers need a documented mapping; it
  belongs with the reserved `cldif.fcm` and other neighbouring
  formats.
- **Converting parallel links to fuzzy cognitive maps, and scales of
  more than three levels** (researcher). A signed weight in an
  extension is answered by the note in spec 10.2 (expressiveness
  finding 5).

### Not changed, with reasons

- **Unused definitions** (standards Q8): an element no loop uses is
  normal, so it is not a finding.
- **Who owns a namespace** (standards Q9): nothing ties a namespace
  to an owner, as with Java packages. Reverse-domain form is a
  convention, not a registry.
- **The hash covers `metadata`, `uri`, provenance and extensions;
  rotating a loop changes it** (standards Q10). Identity is identity
  of content (D24); 11.1 says what changes the hash (E3), and D51
  sorts the order-free arrays. A loop's start is content (D16).
- **SHOULDs with no warning code** (standards A9): storage form and
  integer range are advice to authors and tools, not checks.
- **Code-level findings:** `json.too-deep` against `json.parse-error`
  order (P4) is left open on purpose (3.1 item 5); I3, I8, M2–M4, F3,
  H3, H4, S-C, S-D need nothing.
- **The root directory and symbolic links** (I4): part of the symlink
  rule, decided in D39.
- **A lint for loop IDs `R`/`B` that disagree with the polarity**
  (practitioner Q5): IDs carry no meaning (D32.11); tools may lint.
- **A reason `asymmetric` or `delay-dependent`** (practitioner Q2):
  D49 records asymmetry in `mechanism` and reversals as parallel
  links.
- **"A small, sustained increase"; intervention versus observation**
  (researcher Q1): D49 settled the definition as the effect through
  the link's own mechanism; a formal causal reading is left to the
  planned Lean work.
- **A population whose subgroups respond differently** (researcher
  Q2): recorded as `opposing-mechanisms`, or as parallel links once
  the subgroups are nodes.
- **Why only `opposing-mechanisms` warns** (researcher Q2): it is the
  one reason that points to a fixable modelling step, splitting the
  link.
- **A "draft" validation mode** (researcher Q5): validity is one
  answer; tools may offer softer modes.
- **`dependsOn` naming the link's own source or target** (researcher
  U8): allowed. Under D50 such a link is `regime-dependent`.
- **`sameAs` identity criteria** (researcher U19): `sameAs` has no
  meaning in 0.1 (4.3); aligning models is deferred.

### Decided (D58)

These changed meaning or the order of authority, so they waited for
the maintainer, who accepted the recommendation on each on
2026-12-21:

1. Authority (standards A4): prose, then the suite where the prose is
   unclear, then the schema; a case against clear prose is a suite
   defect.
2. A date such as `2026-02-30` is valid and conforming in 0.1: the
   pattern is the whole rule (A3).
3. Flattening and hashing are a further conformance class (A18).
4. "Unchanged" extensions means an equal JSON value (A12).
5. Validators must not fetch `sameAs` URIs or evidence references;
   other tools may open one when their user asks (A16).
6. Archetype roles can be extension roles until analysis documents
   exist (practitioner Q3.4).
7. Tools that import a loop SHOULD derive its polarity (researcher
   Q5).

With these, every finding of the four cold reads has a recorded
outcome.
