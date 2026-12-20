# CLDIF 0.1 review: system dynamics practitioner and teacher

> **An AI stand-in, not a human review.** Written on 2026-12-19 by a
> Claude model asked to read the draft in this role, with read-only
> access to a snapshot taken before the fixes recorded in
> [cold-read-review.md](../cold-read-review.md). Kept as written,
> except that scratch paths were removed; some claims in it are wrong,
> and the triage says which.

Reviewer role: I build causal loop diagrams with clients and students,
including group model building (GMB) workshops. I read the reviewer
guide, spec Sections 1, 6, 7, 8, 14 and Appendix A closely, skimmed
Sections 2–5, 9, 10, 12 and 13, and read decisions D5–D10, D16–D20,
D23–D25 and the community and "ways of thinking" sections of the risk
assessment. I wrote four synthetic models and ran the reference
validator on them (files under `reviews/practitioner/`).

Severity scale: **blocker** (must change before release),
**important**, **minor**.

---

## Answers to questions 1–6

### Q1. Polarity (`link.polarity-meaning`, 7.3)

**Answer: yes, the counterfactual definition is the right choice, and
it matches how I label links, including links into stocks. But as
written it does not fit two things the spec itself allows: parallel
links of opposite sign, and asymmetric links.**

Reasoning from practice. Students taught the "same direction /
opposite direction" rule get links into stocks wrong (a falling stock
with a rising inflow looks like "opposite"). The 7.3 wording ("higher
than it would otherwise have been ... even while the stock is
falling") is the fix I teach, so I welcome it. Labelling my three
models under it caused no trouble for ordinary links.

Findings:

1. **Blocker: 7.3 defines the total effect of X on Y, but 7.2 lets one
   pair of nodes carry several links with different signs.** 7.3 says
   a link X → Y is positive if "all else equal, an increase in X causes
   Y to be higher than it would otherwise have been". That describes
   the relationship between X and Y as a whole. 7.2 says parallel links
   exist "to record different mechanisms; each is a separate link with
   its own ID and its own polarity", and 7.5 rule 4 RECOMMENDS
   splitting an `opposing-mechanisms` link into "parallel links ...
   one per mechanism, each with a definite sign". Read literally, the
   result is two links that make contradictory statements about the
   same counterfactual (X raises Y; X lowers Y). Appendix A does exactly
   this (`l1` is `"+"` and `l5` is `"ambiguous"` on population →
   births). The same problem arises for "worse before better" links,
   which I draw all the time: preventive maintenance → output is
   negative now (machines offline) and positive later (fewer
   breakdowns). My `probes.cldif.json` records this as two parallel
   links with opposite signs and different delays; it validates, but
   under 7.3 as written the two links contradict each other.
   *Suggestion:* define polarity per link, as the effect transmitted
   through that link's mechanism (the partial effect along that
   pathway), with all other links into Y, including parallel ones,
   held fixed. Add one sentence: "Parallel links of opposite sign are
   not a contradiction; the net effect of X on Y is not defined by
   this specification."

2. **Important: the definition is a conjunction, so asymmetric links
   fit neither sign.** 7.3 requires both "an increase in X causes Y to
   be higher ... *and* a decrease in X causes Y to be lower". Ratchet
   effects (prices follow costs up but not down; trust is lost fast and
   rebuilt slowly or not at all) are common in client work. Under the
   literal text such a link is neither `"+"` nor `"-"`, and none of the
   three ambiguity reasons describes it. In practice everyone labels
   it `"+"`. *Suggestion:* say that a link is positive if a change in X
   moves Y in the same direction, relative to the counterfactual,
   **in at least the direction(s) in which the link responds**, and
   that asymmetry is recorded in `mechanism` (or add a reason, see Q2).

3. **Minor: the definition presumes nodes are quantities.** "An
   increase in X" only makes sense if the node names a variable that
   can rise and fall. Teaching material stresses this ("Trust in the
   clinic", not "Trusting the clinic"; never verbs or events). Section
   6 says nothing about it. *Suggestion:* an informative note in 6.1
   that a label should name a quantity that can increase or decrease,
   because polarity (7.3) is defined in those terms.

4. **Minor:** 7.3 relies on "inflow" and "stock" ("an increase in an
   inflow raises a stock"), but the spec has a `stock` role and no
   notion of a flow. The sentence is fine as an informative
   illustration; it should be marked as such.

### Q2. Ambiguous links (`link.ambiguity`, 7.5)

**Answer: `opposing-mechanisms` and `regime-dependent` are right and I
would use them. `interaction` is mis-placed: it ties moderation to
sign ambiguity. And the most common reason a workshop cannot agree on
a sign, disagreement between participants, has no place.**

1. **Important: `interaction` conflates "the size depends on B" with
   "the sign depends on B".** 7.5 defines it as "the effect depends on
   the level of another variable". Most interactions I draw keep their
   sign: a visit fee always deters visits, but much more so for
   low-income households; price × volume → revenue is positive
   whatever the levels. Because `ambiguity` is only allowed with
   polarity `"ambiguous"` (rule 1, `link.ambiguity-without-ambiguous`),
   the only way to record the moderator is to throw away a sign I know.
   That then makes every named loop through the link derive as
   ambiguous and, if it asserts a polarity, raise
   `loop.polarity-unverifiable` (8.5). My `gmb.cldif.json` shows both
   encodings: `l6` keeps the sign and puts the moderator in an
   extension; `l10` follows the spec and loses the sign. *Suggestion:*
   allow `dependsOn` (or a separate `moderatedBy` array of node IDs)
   on any link, whatever its polarity, and keep `interaction` as an
   ambiguity reason only for sign changes. If that is too late for
   0.1, at least say in 7.5 that `interaction` means the **sign**
   depends on another variable, and that sign-preserving moderation
   goes in `mechanism` or an extension.

2. **Important: `regime-dependent` and `interaction` overlap.**
   "The sign depends on the operating point" does not say the operating
   point of what. If it means the level of the source (an inverted U:
   stress → performance), it is distinct from `interaction`. If it
   means the state of the system, it includes `interaction`. Two
   modelers will code the same link differently. *Suggestion:*
   "`regime-dependent`: the sign depends on the level of the source or
   target itself (a non-monotonic relationship)"; "`interaction`: the
   sign depends on the level of another variable, named in
   `dependsOn`".

3. **Important: no place for "the group disagrees about the sign".**
   7.4 offers `"unknown"` ("has not yet been determined") and
   `"ambiguous"` ("no single sign applies"). A disputed link in GMB is
   neither: each faction is sure of a single sign. Today I would write
   `"unknown"` plus `provenance.status: "disputed"`, and put the
   competing signs in an extension (`gmb.cldif.json`, link `l7`). That
   works, but every tool will invent its own extension. *Suggestion:*
   at minimum an informative note in 7.4 saying contested polarity is
   recorded as `"unknown"` with `provenance.status` `"disputed"`, so
   tools converge. Competing hypotheses are already deferred
   (Section 14), which I accept.

4. **Minor: missing reasons I would actually use.** `asymmetric`
   (see Q1.2) and, possibly, `delay-dependent` (opposite short- and
   long-run effects), although the latter is better handled by
   splitting into parallel links once Q1.1 is fixed.

5. **Minor:** the `link.opposing-mechanisms` warning is a good nudge
   for students. Keep it.

### Q3. Node roles (`node.roles`, 6.3)

**Answer: all four are useful and I would use them. `policy` needs a
sharper definition. The roles I miss are a "flow" marker and a
"problem/outcome variable" marker.**

1. **Important: `policy` has two readings.** "A decision variable or
   lever that someone controls." In SD practice these are different
   things: a *policy lever* is set by the client from outside the
   feedback structure (often also `exogenous`), while a *decision
   rule* is endogenous (hiring responds to schedule pressure). In my
   `workload.cldif.json`, `hours` and `hiring` are endogenous
   decisions, and in `gmb.cldif.json` `fee` is an exogenous lever; both
   readings validate. If a later analysis or view layer (Section 14
   selects by `roles`) uses `policy` to mean "where we can intervene",
   the endogenous reading produces wrong results. *Suggestion:* define
   `policy` as "a quantity that a decision-maker in the system sets or
   can set; it may be endogenous (a decision rule) or exogenous (a
   lever)" and say that a lever outside the model also takes
   `exogenous`.

2. **Minor: no flow role.** If `stock` exists so a CLD can "become an
   XMILE stock", marking rates is equally useful for that path
   (Appendix A's own `births` and `deaths` are flows). An extension role
   covers it, so this is not urgent.

3. **Minor: no "problem variable" / "key outcome" role.** In GMB every
   session starts from the variable whose behavior over time we are
   explaining. It is the most important node in the diagram and I
   would mark it. Again, an extension role works.

4. **Minor: archetype roles.** 6.3 says roles within an archetype "are
   not node roles; they belong in analysis documents", but analysis
   documents are v0.3. The validator accepts
   `org.example.archetype:symptomatic-fix` (my `burden.cldif.json`),
   so in 0.1 people will do exactly what the spec says not to.
   *Suggestion:* say what to do until v0.3 (for example, "use an
   extension namespace; a later version will provide a migration").

5. **Minor:** `stock` is defined counterfactually ("would become an
   XMILE stock if the CLD were turned into a simulation model"). I
   would prefer the plain "the variable is an accumulation", which is
   how I explain the stock box in a CLD.

I would use every core role; none is superfluous.

### Q4. Named loops as link lists (`loop.links`, 8.1)

**Answer: acceptable.** Inserting an intermediate variable ("unpacking
a link") is the most common edit in a workshop, so loops will break
often. But any stored representation breaks under that edit: a list of
node IDs would also miss the new node, and D10's argument (node lists
are ambiguous with parallel links) is sound. Loop IDs survive, which
is what matters for "R1" in reports.

**Minor suggestion:** add an informative note to 8.1 that when a tool
splits a link X → Y into X → Z → Y it SHOULD update every named loop
that lists the link, and that a hand edit produces `loop.unknown-link`
(if the old link is deleted) or `loop.not-closed` (if its target is
changed), so people editing JSON in git know which error to expect.

### Q5. Loop polarity (`loop.polarity`, 8.5)

**Answer: yes, the line is right.** A definite contradiction is a
mistake I want CI to catch: when a student flips one link sign, every
named loop through it should fail. My `burden-flip.cldif.json` did
exactly that (`loop.polarity-mismatch` at `/loops/R1`). An unverifiable
assertion is a normal state of a draft, and a warning is right. The
precedence of unknown over ambiguous is correct.

Two consequences to note:

- **Important (follows from Q2.1):** sign-preserving interactions
  force `"ambiguous"`, so loops that are clearly reinforcing or
  balancing raise `loop.polarity-unverifiable`. Fix Q2.1, not 8.5.
- **Minor:** 8 says loop IDs like `R1` "are conventional ... Neither
  affects validation." A loop called `R2` asserting `"balancing"` gets
  no finding. That is consistent and I would not change it, but tools
  might usefully lint it.

### Q6. Scope (Section 14)

Things I record today and where they went in CLDIF:

| What I record | Where it went | Severity |
|---|---|---|
| Language of the labels; bilingual labels in multilingual workshops | Nowhere in core; extension (`gmb.cldif.json`, `wait`) | **important** |
| Contested sign between groups | `"unknown"` + `disputed` + extension | important (Q2.3) |
| Moderating variable on a definite-sign link | Forced to `"ambiguous"` | important (Q2.1) |
| Reference mode and dynamic hypothesis | Free text in `metadata.description` | minor (deferred, accepted) |
| Which breakout group proposed or supports a link | `provenance.addedBy` (one string) or extension | minor |
| Loop storytelling order | Not representable; deferred | minor |
| Material versus information links | Extension | minor |
| Sectors / subsystems | `tags` | fine |
| Unconnected "parking lot" variables | Nodes with no links; valid | fine |

**Important: multilingual labels and a model language.** Section 14
defers multilingual labels. I accept deferring multiple labels, but
there is not even a way to say what language the labels are in.
Translating labels is routine in international GMB, and a tool that
ignores an extension will show only one language with no hint. Adding
`metadata.language` (a BCP 47 tag) to Section 5 now is cheap, and
Section 5 already says "Later minor versions may add members", so it
could also come in 0.2 — but it is much cheaper to add before tools
exist.

Of the deferred items, variants ("base model plus group A's
additions") are what I would want first for GMB. Additive includes
already cover "base plus additions"; removals and overrides are what is
missing. I accept that for 0.1.

---

## Modeling attempts

All files are under
a scratch directory (not kept).

### 1. `workload.cldif.json`: overtime, burnout and hiring

A standard teaching model: backlog → schedule pressure → hours →
completion (B1 "Work harder"); hours → fatigue → productivity (R1
"Burnout"); fatigue → errors → rework (R2 "Haste makes waste");
pressure → hiring → staff (B2 "Add people", long delay). 12 nodes, 15
links, 4 named loops, roles `stock`, `exogenous`, `goal`, `policy`.

Result: `valid`, no warnings. Everything expressed naturally.
Awkward only in that `hours` and `hiring` are endogenous "policy"
nodes (Q3.1) and `hiring` is a flow with no role to say so (Q3.2).

### 2. `burden.cldif.json`: shifting the burden

Symptom, symptomatic fix, fundamental solution, side effect and the
"dependence" loop. Archetype roles written as extension roles
(`org.example.archetype:symptom`, etc.).

Result: `valid`, no warnings. The structure is easy. The archetype
itself cannot be expressed in 0.1 (analysis documents are v0.3), and
the spec's guidance (6.3) says not to put archetype roles on nodes,
which leaves no sanctioned place (Q3.4).

`burden-flip.cldif.json` flips link `e` to `"+"`. Result:
`error: loop.polarity-mismatch at burden-flip.cldif.json#/loops/R1` —
exactly the check I want.

### 3. `gmb.cldif.json`: GMB session output from two breakout groups

Clinic waiting times, with: a Spanish label (extension only); a
sign-preserving moderation (fee → visits, moderated by income); a link
whose sign two groups disputed (waiting time → trust); a
regime-dependent link (waiting time → staff); a node that is both
`policy` and `exogenous`; a parking-lot node with no links.

Result: `valid` with two warnings:
`loop.polarity-unverifiable` on `T1` (derives unknown because of the
disputed link) and on `X1` (derives ambiguous). Both warnings are
correct given the encoding. Awkward or not expressible:

- the moderated link: either keep `"-"` and put the moderator in an
  extension (`l6`), or encode it as `"ambiguous"` / `interaction`
  (`l10`), which discards a sign I know (Q2.1);
- the disputed link: `"unknown"` + `disputed` + extension for the two
  signs (Q2.3);
- the label language: extension only (Q6).

### 4. `probes.cldif.json`: edge cases

- Worse before better as two parallel opposite-sign links with
  different delays: valid, but contradicts 7.3 as written (Q1.1).
- An asymmetric (ratchet) link labelled `"+"` with the asymmetry in
  `mechanism`: valid, but strictly not `"+"` under 7.3 (Q1.2).
- A label of a single space `" "`: **valid**. 6.1 requires "a
  non-empty string", which `" "` is. **Minor:** a whitespace-only label
  is always a mistake in practice; consider requiring at least one
  non-whitespace character, or warning.
- A label containing a newline: valid. That is fine (multi-line labels
  are common in diagrams), but worth saying explicitly in 6.1.

Also noted: `node.duplicate-label` compares labels exactly (6.1,
"Labels are compared exactly"), so "Staff burnout" and "staff burnout "
are not flagged. Transcribed workshop output is full of exactly these
near-duplicates. **Minor:** since it is only a warning, comparing after
trimming and case folding would catch more real mistakes without
affecting validity.

---

## Unclear text

Each entry: section, clause, verbatim quote, the two readings, severity.

1. **7.3, `link.polarity-meaning`** — "an increase in X causes Y to be
   higher than it would otherwise have been". Reading A: the total
   effect of X on Y. Reading B: the effect through this link's
   mechanism only. Parallel links (7.2) and 7.5 rule 4 need B; the text
   says A. **Blocker.**

2. **7.3, `link.polarity-meaning`** — "an increase in X causes Y to be
   higher ..., and a decrease in X causes Y to be lower". Reading A:
   both must hold (asymmetric links have no sign). Reading B: the
   usual sense, direction of response. **Important.**

3. **7.3, `link.polarity-meaning`** — "higher than it would otherwise
   have been" does not say *when*. For a delayed link with opposite
   short- and long-run effects, the sign at which time? **Important**
   (resolved by fixing item 1, so that each pathway is its own link).

4. **7.5, `link.ambiguity`** — "`regime-dependent`: the sign depends on
   the operating point." Operating point of the source, the target, or
   the system? Overlaps with `interaction`. **Important.**

5. **7.5, `link.ambiguity`** — "`interaction`: the effect depends on
   the level of another variable". "The effect" may mean its size or
   its sign; only the sign makes the link ambiguous. **Important.**

6. **7.4, `link.polarity-values`** — "`"unknown"` | the polarity has not
   yet been determined" and "`"ambiguous"` | no single sign applies".
   A sign disputed between stakeholders fits either reading.
   **Important.**

7. **6.3, `node.roles`** — "`policy` | A decision variable or lever
   that someone controls." Endogenous decision rule, or exogenous
   intervention lever? "Someone" inside or outside the model?
   **Important.**

8. **6.3, `node.roles`** — "`goal` | A desired state that drives
   corrective action." Is the node the goal itself, or may it be the
   gap between goal and actual state? I believe the former, but
   students often mark the gap. **Minor.**

9. **6.3, `node.roles`** — "`stock` | ... It would become an XMILE stock
   if the CLD were turned into a simulation model." Whose judgment,
   and does it imply the CLD must be convertible? **Minor.**

10. **6.3, `node.roles`** — "A valid role MUST NOT change the polarity
    of any link". The subject of the MUST NOT is a piece of data, not a
    tool or document. Presumably "tools MUST NOT infer or alter
    polarity from roles". **Minor.**

11. **6.3, `node.roles`** — "adding or removing one never makes a model
    valid or invalid (D20.4); only a role name that is not valid is an
    error". The first clause, read alone, says adding an invalid role
    cannot make a model invalid; the second contradicts it. Say
    "adding or removing a valid role ...". **Minor.**

12. **6.1, `node.label`** — "report the warning `node.duplicate-label`
    for each node after the first (in order of node ID, Section 12.4)
    that repeats a label". Can be parsed as "each node after the first
    node that repeats a label". Suggest "for every node that has the
    same label as a node with a smaller ID". **Minor.**

13. **7.6, `link.delay`** — "whether the causal effect takes
    significant time compared with the other links in the model".
    Relative to other links, or (as SD teaching usually puts it)
    relative to the time horizon of the problem? If every link is slow,
    reading A says no link is delayed. **Minor.** The `magnitude`
    values `"short"`, `"medium"`, `"long"` have no stated reference
    either. **Minor.**

14. **7.7, `link.annotations`** — "`confidence`: how confident the
    authors are that the link exists at all". "The authors" of the
    model (`metadata.authors`) or of the link (`provenance.addedBy`)?
    In GMB these differ. **Minor.**

15. **7.7, `link.annotations`** — "`strength`: the magnitude of the
    effect only". Compared with what: other links into the same target,
    or all links in the model? **Minor.**

16. **7.9, `element.provenance`** — "`status` | `"draft"`,
    `"reviewed"` or `"disputed"`". No definitions. Is a link
    "disputed" over its existence, its sign, or either? **Minor.**

17. **7.1, `link.endpoints`** — "A link is a direct causal influence".
    "Direct" relative to the variables in this model (the usual
    meaning), or in the real system? Worth saying the former, since
    inserting a variable later makes a "direct" link indirect.
    **Minor.**

18. **1.3 (informative)** — "its named loops are real elementary
    cycles". In a section about what validation says nothing about in
    the real world, "real" invites the wrong reading. Use "are
    elementary cycles of the model's links". **Minor.**

---

## Top three changes I would ask for

1. **Make polarity a property of each link's pathway, not of the node
   pair (7.3, `link.polarity-meaning`). Blocker.** State that a link's
   polarity is the effect transmitted through that link's mechanism,
   other links held fixed; that parallel links of opposite sign are
   not a contradiction; and that the net effect is not defined by the
   spec. While there, relax the "and a decrease ..." conjunction so
   asymmetric links take the sign of their response. This is the one
   definition everything else (loop polarity, 7.5 rule 4, Appendix A)
   rests on.

2. **Untangle `ambiguity` (7.4, 7.5). Important.** Let a moderating
   variable be recorded on a link with a definite sign; restrict
   `interaction` to sign changes caused by another variable; define
   `regime-dependent` as non-monotonic in the link's own variables;
   and say, at least informatively, how a sign disputed between
   stakeholders is recorded (`"unknown"` + `provenance.status:
   "disputed"`).

3. **Fix the Appendix A example. Important.** It is the one example a
   practitioner reads, and it teaches two things I would correct in a
   student's diagram:
   - `l2` births → population carries `"delay": true` with
     `"timeScale": "about 20 years"`. Births add to population
     immediately; the twenty-year lag is between being born and having
     children, which belongs on a different link (or in a
     "reproductive-age population" stock). As drawn it is wrong.
   - `l5` is a parallel population → births link marked `"ambiguous"`
     / `regime-dependent` with the note "crowding at high density".
     Crowding is a separate mechanism with a definite sign, which
     a practitioner would draw as population → crowding → births (−),
     forming a second balancing loop. The example models the habit 7.5
     rule 4 warns against, and under the current 7.3 wording `l1` and
     `l5` contradict each other.
   Suggest replacing `l5` with an explicit crowding variable and a
   named balancing loop, and either removing the delay from `l2` or
   moving it to a link where it is true.

Honourable mention (important, cheap): add `metadata.language` to
Section 5 before tools exist (Q6), and tighten the `policy` role
definition (Q3.1).
