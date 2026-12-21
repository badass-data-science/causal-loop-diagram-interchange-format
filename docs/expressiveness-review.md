# Expressiveness review of CLDIF 0.1

A test of what CLDIF 0.1 can and cannot say about the causal loop
diagrams practitioners draw, done on 2026-12-19 without outside
reviewers. Each model below was written as a CLDIF file and validated
with the reference validator. The models are in
[examples/](../examples/README.md); all are made up (D29.4).

This review was done by the same AI model that wrote the spec, so it
shares the spec's blind spots. It is a stand-in for practitioner
review, not a substitute for it.

## What was tried

| Model | Expressed? | Notes |
|---|---|---|
| Limits to growth | Yes | Growth and limit loops named; the limit is an `exogenous` node |
| Shifting the burden | Yes | Two balancing loops and the reinforcing "addiction" loop, all checked |
| Fixes that fail | Yes | The delay on the unintended consequence is a link `delay` |
| Drifting goals | Yes | The goal uses the `goal` role |
| Escalation | Partly | The two balancing loops are named; the overall reinforcing dynamic cannot be (finding 1) |
| Success to the successful | Yes | Both reinforcing loops checked, through a shared allocation variable |
| Tragedy of the commons | Yes | Four loops through a shared "gain per unit of activity" |
| Growth and underinvestment | Yes | Goal, policy and stock roles; delayed investment |
| Price and revenue, not yet split | Yes | Ambiguous link with reason `opposing-mechanisms`; gives the intended warning |
| Price and revenue, split | Yes | Parallel mechanisms through "units sold", each with a definite sign |
| A moderated effect | Awkwardly | The known positive sign is lost (finding 2; resolved by D50, see the outcome below) |
| A contested link | Awkwardly | Parallel links marked `disputed`; the format reads both as true (finding 3) |
| Crowding (self-loop) | Yes | A one-link balancing loop |
| Workshop model in three files | Yes | Shared variables in one file; ID prefixes per group (finding 7) |
| Labels in two languages | Only by extension | As spec 14 says (finding 6) |

Probes beyond the examples:

- Naming Escalation's figure-eight loop gives `loop.not-elementary`.
- An archetype-specific role, `org.example:symptomatic-solution`, is
  valid as an extension role.
- `sameAs` accepts the URI of a variable in an XMILE model, such as
  `https://example.org/models/service.xmile#backlog`.
- A loop through the moderated link gives `loop.polarity-unverifiable`.
- `ambiguity` on a link with a definite sign gives
  `link.ambiguity-without-ambiguous`.
- A numeric `strength` (`0.7`) fails the schema, and an extension
  under `cldif.fcm` gives `extension.invalid-namespace`; an extension
  under the user's own namespace is valid.

## Findings

Severity is as in the [reviewer guide](reviewer-guide.md): blocker,
important or minor.

1. **Figure-eight dynamics cannot be named.** *Minor.* Escalation (and
   other archetypes drawn as two loops through one variable) is
   usually explained by an overall reinforcing dynamic that runs
   through the shared variable twice. A named loop must be elementary
   (spec 8.3, D16), so only the two balancing loops can be named. That
   is consistent: the figure eight is a closed walk, not a cycle, and
   its polarity follows from the two loops. But practitioners will try
   it. *Suggestion:* an informative note in spec 8.3 saying how to
   record such a dynamic (as the elementary loops, with a description),
   and leave composite structures to analysis documents (v0.3, D25).
2. **A moderated effect loses its sign.** *Important.* "Training
   raises productivity, more so for experienced staff" is a
   definite positive link whose strength depends on another variable.
   CLDIF can name the moderating variable only through
   `ambiguity.reason: "interaction"` with `dependsOn`, and `ambiguity`
   is allowed only on links whose polarity is `"ambiguous"` (spec 7.5).
   So the known sign is dropped, and every loop through the link
   becomes unverifiable. *Suggestion:* a proposal to let any link name
   the variables that moderate it, separately from ambiguity, so a
   link can be `+` and moderated. Interaction effects proper are
   deferred (spec 14); this would cover the common case cheaply.
3. **A contested link has no way to say "alternatives".** *Minor for
   v0.1.* Two groups' opposite beliefs about one link can be recorded
   as parallel links with `provenance.status: "disputed"` and tags,
   which validates. But the format then says both links hold, and a
   tool that derives loops treats both as real. Competing hypotheses
   are deferred (spec 14, risk assessment section 3); views (v0.2) can
   at least select one group's links by tag.
4. **Archetypes have no core place.** *Minor.* Loop labels and
   extension roles carry archetype information well enough. Archetype
   instances with role bindings are planned for analysis documents
   (v0.3, D25).
5. **Numeric weights must go in a private extension.** *Minor.*
   `strength` is categorical (D23), and `cldif.fcm` is reserved and
   rejected until a later release defines it. Users of fuzzy cognitive
   maps will therefore create their own namespaces now, which may be
   hard to merge later. *Suggestion:* say in spec 10.2 what to do
   meanwhile, for example that weights go under the user's own
   namespace and will be mapped when `cldif.fcm` is defined.
6. **Multilingual labels only by extension.** *Minor.* Works, as
   spec 14 says; each tool will choose its own shape until the core
   has one.
7. **Workshop models need agreed IDs.** *Minor.* Joining groups'
   diagrams works, but shared variables must be defined in exactly one
   file and groups must use separate ID prefixes, as the risk
   assessment's short-term risk 6 predicts. A group's fragment is not
   valid on its own when it refers to variables in other files (by
   design, spec 9.8).
8. **Links to stock-and-flow models have no meaning.** *Minor.*
   `sameAs` accepts the URI of an XMILE variable but gives it no
   meaning (spec 4.3). Deferred (spec 14).
9. **Reference modes and dynamic hypotheses.** *Minor.* Only free text
   in `metadata.description`. Deferred (spec 14).

## What worked well

Every archetype's elementary loops could be named and checked, with
the polarity derived from the links. Roles (`goal`, `policy`, `stock`,
`exogenous`), delays and the split of an ambiguous link into
mechanisms all expressed the intended meaning directly. Splitting a
model across files for a workshop needed no workaround beyond agreed
IDs.

## Follow-ups

- Finding 2 is the one that could change the core. It would need a
  proposal, decided before release if the core is to stay stable.
- Findings 1 and 5 need only informative text.
- The others are already deferred and listed in spec 14 and the risk
  assessment.

## Outcome (2026-12-19)

The findings above are kept as written. What was decided since:

- **Finding 2** is resolved by D50: a link names its moderators in
  `moderatedBy` and keeps its sign. The `moderated-effect` example now
  does so, and its loop is checked with no warning.
- **Finding 3** gets an informative note in spec 7.4 on recording a
  disputed sign (D55). Competing hypotheses stay deferred.
- **Finding 6** is eased by D53: `metadata.language` says what
  language the labels are in. Labels in several languages stay
  deferred.
- The polarity definition now says that parallel links each give the
  effect through their own mechanism (D49), which is how
  `split-price` reads.
- **Finding 1** gets an informative note in spec 8.3 (2026-12-21):
  name the elementary loops, describe the figure-eight dynamic in
  their descriptions, and leave composite structures to analysis
  documents (D25).
- **Finding 5** gets an informative note in spec 10.2 (2026-12-21):
  until `cldif.fcm` is defined, weights go under the user's own
  namespace, as magnitudes, since the core `polarity` gives the sign.
