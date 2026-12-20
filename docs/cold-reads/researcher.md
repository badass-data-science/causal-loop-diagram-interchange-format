# Review of CLDIF 0.1 from a CLD research point of view

> **An AI stand-in, not a human review.** Written on 2026-12-19 by a
> Claude model asked to read the draft in this role, with read-only
> access to a snapshot taken before the fixes recorded in
> [cold-read-review.md](../cold-read-review.md). Kept as written,
> except that scratch paths were removed; some claims in it are wrong,
> and the triage says which.

Reviewer role: researcher in system dynamics and systems thinking.
Read closely: reviewer guide, spec Sections 1, 6, 7, 8, 10, 14 and
Appendix A; the rest skimmed. I did not read the design-decisions log in
depth, so where I say "the spec does not say", I mean the spec text
(searched for "absent", "no link", "transient", "asymmetric": no hits
that address these points). Statements about the literature are from
memory and are marked "(memory, unchecked)".

Severity scale: blocker (change before release), important, minor.

## Answers to questions 1-6

### 1. Polarity (`link.polarity-meaning`, 7.3)

Overall: the counterfactual definition is the right choice and matches
the convention that careful teachers use ("rise above the number that
would have occurred without the increase", quoted in 7.3). It is much
better than a "moves in the same direction" definition, which fails for
links into stocks. For links into stocks the text is correct and matches
practice: "an increase in an inflow raises a stock above the path it
would otherwise have followed, even while the stock is falling."
Practitioners label inflow-to-stock "+" and outflow-to-stock "-", and
this definition agrees. The definition is not yet precise enough to be
called well founded, for these reasons.

1. **Direct or total effect? (important, close to blocker).** 7.1 says a
   link is "a direct causal influence of its `source` node on its
   `target` node". 7.3 defines polarity by what happens to Y "all else
   equal". The text never says what is held equal. Two readings exist.
   (a) Controlled direct effect: hold every other variable, including
   mediators and the loop's feedback, fixed. (b) Total response of Y to
   an intervention on X, with everything else free to respond. In a
   feedback model these give different answers, and (b) is not even
   well defined without saying whether the incoming arrows of X are cut
   (an intervention) or left in place (an observation). A researcher
   from causal inference would ask for exactly this: is the link sign the
   sign of the effect of do(X) on Y, with other parents of Y fixed?
   Suggest saying so.

2. **Parallel links contradict the definition, and Appendix A shows it
   (important).** 7.2 allows parallel links "to record different
   mechanisms; each is a separate link with its own ID and its own
   polarity". Appendix A has `l1` (population to births, `"+"`) and `l5`
   (same pair, `"ambiguous"`, reason `regime-dependent`, note "crowding
   at high density"). Read as a total effect (7.3), `l1` says "an
   increase in X causes Y to be higher" and `l5` says "no single sign
   applies": both cannot hold for the same X and Y. They only make
   sense if each link states the sign of a *partial* effect through one
   mechanism, which 7.3 never says. The only sentence that hints at
   this is 7.5 rule 4 ("replace it with parallel links, one per
   mechanism, each with a definite sign"). The definition needs a
   clause: "when several links join the same pair, each states the
   effect through its own mechanism". The Appendix A example also muddles
   mechanism and regime: crowding is a regime effect on the same
   birth mechanism, so `l5` is not a separate mechanism from `l1`.

3. **Time horizon and transients (important).** "Causes Y to be higher
   than it would otherwise have been" does not say when. The most common
   real case in the CLD literature is the sign reversal over time:
   a fix that makes things better in the short run and worse in the
   long run, or the reverse ("worse before better"). With `delay: true`
   a link can have a short-run sign opposite to its long-run sign. The
   spec has no way to say which horizon the sign is about, and none of
   the three ambiguity reasons covers it (see question 2).

4. **Asymmetric links (minor to important).** The definition is a
   conjunction: increase in X raises Y *and* decrease in X lowers Y. A
   link where an increase raises Y but a decrease leaves Y unchanged
   (ratchets, thresholds, hysteresis, one-sided effects) is neither `"+"`
   nor `"-"` by 7.3. Is it `"ambiguous"` ("no single sign applies")?
   `regime-dependent`? The text does not say. Practitioners meet such
   links often.

5. **Size of the change (minor).** "An increase" has no size, duration or
   form (pulse, step). For links into stocks a pulse and a step give the
   same sign; for nonlinear links they may not. The sentence should say
   "a small, sustained increase" or similar, or say that nonmonotonic
   cases are `regime-dependent`.

6. **Sterman citation (informative, minor).** 7.3 says its definition "is
   written for CLDIF; it is not a quotation" and cites Sterman (2001,
   pp. 18-19). I did not check the reprint. I recall that the problems
   with accumulations in CLD labelling were raised earlier by Richardson
   (memory, unchecked); worth a look if the project wants a second
   source.

### 2. Ambiguous links (`link.ambiguity`, 7.5)

Are they the right three? Not quite; two are good, one is a near
duplicate, and one common reason is missing.

- `regime-dependent` and `interaction` overlap (important). 7.5 says
  "the sign depends on the operating point" and "the effect depends on
  the level of another variable". An operating point is a set of levels
  of variables. A modeller choosing between them has no rule. One
  reading: `interaction` is `regime-dependent` where the regime variable
  is named. If so, the second is a refinement of the first, and
  `dependsOn` could simply be allowed on both.
- `opposing-mechanisms` is a modelling smell, not a kind of sign. The
  spec itself treats it that way (rule 4 warns and recommends splitting).
  It is also the only reason that triggers a warning, so the format
  nudges users away from one reason and not the others. That is a
  defensible choice but should be argued: why is hiding two mechanisms in
  one link worse than hiding a regime? I would use `opposing-mechanisms`
  in early elicitation, when stakeholders say "it helps and hurts", and
  the warning is the right nudge there.
- **Missing: time-dependent sign (important).** See 1.3 above. A link
  whose sign changes with the time horizon is neither of the three.
- **Missing or conflated: disputed sign (minor).** When stakeholders
  disagree on the sign, the sign is not unknown and not ambiguous in the
  spec's sense. `provenance.status: "disputed"` (7.9) exists but is not
  tied to polarity, and there is nowhere to store the competing claims
  (variants are deferred, Section 14).
- **Missing: population heterogeneity (minor).** The sign differs across
  groups the node aggregates (a drug helps one subgroup and harms
  another). This could be a fourth reason or covered by
  `opposing-mechanisms`; say which.

I would use `regime-dependent` regularly, `interaction` when I can name
the moderating variable, and `opposing-mechanisms` only as a placeholder.
The `ambiguity` object is optional (7.5: "MAY carry"), so a bare
`"ambiguous"` is allowed; I would prefer a warning for that case.

### 3. Node roles (`node.roles`, 6.3)

`stock`, `exogenous`, `goal`, `policy` are a sensible core. Things I
would raise:

- **`goal` has two readings (important).** The text says "A desired state
  that drives corrective action." Is the `goal` node the variable that
  holds the target value (e.g. "desired inventory") or the controlled
  variable being steered toward it ("inventory")? CLD authors do both.
  Say which.
- **`stock` (minor).** "The variable accumulates. It would become an XMILE
  stock if the CLD were turned into a simulation model." Information
  delays and smoothed perceptions are stocks in an SD model but many CLD
  authors would not mark them. Because the role is descriptive only and
  has no check, nothing breaks; but the two readings (any integrator vs.
  a visible, material accumulation) will produce non-comparable data.
- **Missing: `flow` or `rate` (important for SD users).** The polarity
  definition is explicitly about links into accumulating variables, yet
  the format cannot mark the variable that does the filling. Many CLD
  authors annotate rates; I would use `flow` if it existed. (This is a
  descriptive role so adding it is cheap, and the spec already allows
  extension roles such as `org.example:flow`, but then every tool needs
  to agree on one.)
- **Missing: `latent` or `unmeasured` / `unobservable` (important for
  research use).** Researchers who connect CLDs to data need to mark which
  variables have indicators. Extension roles can carry it; I list it
  because a core role is what makes tools agree.
- **Missing (minor):** `parameter` or `constant`, `delay-variable`,
  `outcome` or `indicator`, `shadow` (a repeated copy of a variable, used
  by drawing tools to avoid crossing arrows; CLDIF handles this by
  one-node-per-variable, which is cleaner).
- **`exogenous` (minor).** The text says "deliberately outside the model's
  boundary: the modelers chose not to model its causes". The node is in
  the model, so "outside the boundary" is loose; in SD practice
  exogenous means "inside the diagram, with no modelled causes". The
  warning `node.exogenous-has-inputs` ("an incoming link contradicts it")
  uses the second meaning. Reword.
- A role I would never use: `policy` and `goal` look the same to me in
  early elicitation; I would use `policy` often, `goal` only when
  teaching balancing loops.

### 4. Named loops as lists of link IDs (`loop.links`, 8.1)

Not acceptable as the only mechanism, in my view (important).

- Inserting an intermediate variable on a link (splitting X to Y into
  X to M to Y) is probably the single most common edit in CLD
  development: models are refined by adding mediators, and the
  guide itself says the loop "breaks until the loop is edited". Under 8.2
  that is `loop.not-closed`, an *error*, so the whole model becomes
  invalid after a routine refinement. A researcher's loop labels (R1, B2)
  are the most stable part of a CLD, since papers and participants refer
  to them. Binding them to link IDs makes them the most fragile part.
- "Tools can repair loops" is not in the normative text. 13.3 lists
  tool obligations (preserve extensions, write the four spellings) and
  says nothing of loops. If the design stays, add a tool-level
  requirement: a tool that splits a link MUST rewrite every named loop
  that uses it (and rename the link in the loop to the two new links,
  in order), or MUST not offer the operation.
- Alternative designs that research tools would find easier: (a) a loop
  is an ordered list of *node* IDs plus, only when parallel links make it
  ambiguous, a link choice; (b) keep links, but make `loop.not-closed`
  after an edit recoverable by a status such as `stale`, or downgrade it
  to a warning.
- The stated reason (loops identified by links, not nodes, because of
  parallel links; 8.3 last paragraph) is sound. It is a reason to
  support link IDs, not to require them.
- Related (minor): 8.1 says "tools MUST NOT reorder it" (the list).
  8.4 and 8.5 treat rotations as the same loop. Does rotating the start
  count as reordering? (See Unclear text.)

### 5. Loop polarity (`loop.polarity`, 8.5)

The line between error (definite contradiction) and warning
(unverifiable) is the right line in principle, and the sign rule (even
number of `"-"` links gives reinforcing) is correct. Concerns:

- **What does an asserted polarity mean when a link is ambiguous?
  (important).** 8.5 gives a warning for asserted `"reinforcing"` or
  `"balancing"` over a derived `"ambiguous"` loop. Two readings: "the loop
  is reinforcing in the regime I am describing" or "the loop is always
  reinforcing". Under the second the model contradicts itself; under the
  first it does not. The warning treats it as the first. Say so, because
  a `regime-dependent` link on a loop is the common case: authors
  assert the dominant regime's sign.
- **Asserted `"unknown"` is never checked, while asserted `"ambiguous"` is
  (minor).** The table says `"unknown"`, or no `polarity`, gets "no
  check". An author who writes `"unknown"` for a loop whose links are all
  definite gets no warning, while one who writes `"ambiguous"` gets an
  error. The asymmetry is defensible (unknown is a claim of ignorance) but
  is not explained.
- **Stored but derivable.** The asserted polarity duplicates something
  the validator computes. For teaching, a mismatch error is valuable:
  mislabelled R/B is the commonest student error, so I support it. For
  research interchange, I would expect importers (Vensim, Stella
  exports) to have a loop polarity that was typed by hand, so the
  error will fire often. Fine, but state in 13.3 that tools importing a
  loop label SHOULD compute rather than copy the polarity.
- Making a model *invalid* because a label contradicts the links is
  harsh for working drafts (blocker for nobody, but the "invalid" word
  will scare users). A "draft" validation mode that downgrades it may
  help (minor).
- The "unknown beats ambiguous" ordering is argued in one sentence
  ("an unknown link might turn out to be ... ambiguous") and is sound.
- Product-of-signs rule and delays: the rule ignores delays. That is
  standard, and 7.6 says delay is separate, but the long-run/short-run
  point in question 1 applies to loops too (a loop with one
  sign-reversing-over-time link has a loop sign that flips with the
  horizon). Not expressible.

### 6. Scope (Sections 1.2 and 14)

What I record about a CLD today that CLDIF has no home for, even in
extensions:

- **Absent links (important).** The spec says what a link means, and
  nothing about what no link means. A causal-inference reader needs to
  know whether a missing link claims "no direct effect" (closed world,
  as in a DAG) or "not drawn" (open world). The usual CLD practice is
  open world; saying so in 1.3 would help.
- **Variants and disagreement between stakeholders (important).**
  "variants and overrides" are deferred (14), and 9.5 says "Nothing
  overrides anything". Group model building and mental-model research
  compare many individuals' CLDs of the same system; a design that
  forces one global ID space and no overrides makes each participant's
  model a separate unrelated model. The deferral is acceptable for 0.1
  only if the guide says so explicitly to those researchers.
- **Boundary and purpose statements.** The problem statement, time
  horizon and boundary adequacy are what SD method calls for; `metadata`
  has `description` only. Extensions can hold them, so minor.
- **Reference modes** are explicitly excluded (1.2, "time-series data,
  including the data behind reference modes"). Understandable, but even
  a *qualitative* reference mode ("S-shaped growth") is a one-word
  annotation that SD authors attach to a model. Minor.
- **Information links vs. material flows.** Some authors distinguish the
  two kinds of link. No link-kind field; extension only. Minor.
- **Levels of abstraction** are deferred (14); tags (6.4) can cluster,
  but "Tags have no meaning in the model". Large published CLDs have
  dozens of variables; a hierarchy from the start would help, but tags
  plus v0.2 views is an acceptable path. Minor.
- **Multilingual labels** deferred. Matters for multi-country
  participatory studies. Minor.
- **Link-level uncertainty has two meanings in one field.** `confidence`
  (7.7) is "how confident the authors are that the link exists at all".
  There is no confidence in the *sign*, which is what the research
  literature on uncertain polarity cares about. Important.
- **Interaction effects are listed as deferred in 14, but 7.5 defines
  an `interaction` ambiguity reason (important inconsistency).** Quote
  14: "Known limitations deferred beyond these releases include ...
  interaction effects"; quote 7.5: `interaction`: "the effect depends on
  the level of another variable, named in `dependsOn`". Either 14 means
  "quantified interaction" or it is stale.

Is anything deferred that I would need from the start? Variants (for
comparative or participatory work) and a link-kind or sign-confidence
field. Everything else I can live with.

## Neighbouring traditions

What would let researchers from adjacent fields use the format, and what
would stop them.

**Qualitative loop analysis (Levins, Puccia; memory, unchecked).** The
core object is a signed digraph with signed self-effects; CLDIF can hold
it: self-loops are allowed (7.2, 8.2), and a signed link with
`"ambiguous"` plays the role of a "?" entry. Obstacles:
(1) in that tradition the sign of an edge is the effect on a *rate of
change* (per-capita growth); in CLDIF a link into an accumulating
variable is defined on the *level* (7.3). The two agree for ordinary
flow-to-stock links but disagree for direct stock-to-stock edges and for
a stock's self-effect, and the spec gives no guidance on whether a
`"-"` self-loop on a stock means density dependence or something else.
Importers would need a documented mapping. (2) Press-perturbation
predictions need the disjoint loop structure, not the named loops; that
is derived, so fine, but the guarantee that nonzero (absent) edges mean
absence is not stated (see question 6). (3) Qualitative-probabilistic and
qualitative-simulation traditions (Wellman's influences and synergies,
Kuipers' monotone constraints; memory, unchecked) have an interaction
sign ("synergy") that `interaction` + `dependsOn` can name but not sign.

**Fuzzy cognitive maps.** Out of scope by design (1.2: "fuzzy cognitive
map semantics (numeric weights, activation dynamics)"). Obstacles:
(1) 10.3 rule 1 forbids extensions from carrying "connectivity,
polarity or delay". An FCM weight is signed, so a weight in
`extensions` repeats the polarity. Nothing says the extension sign must
agree with the core `polarity`, or that tools must not trust it, and no
validator can check an extension. Result: two signs per link, silently
divergent. Add a sentence: extension weights SHOULD be magnitudes, or
MUST agree with the core sign. (2) FCMs normally have one edge per pair;
CLDIF allows parallel links, so a CLDIF-to-FCM conversion is lossy
unless parallel links are summed. (3) The ordinal `strength` (three
levels) cannot hold linguistic scales of more terms. (4) Aggregating
many experts' maps (a standard FCM technique) needs variants or
overrides, deferred. (5) `cldif.fcm` is reserved but "nothing is
promised there" (10.2); fine for 0.1, but the FCM community would want a
signal of intent.

**Causal inference (DAGs and structural causal models).** CLDIF
describes cyclic causal graphs, which that tradition handles only by
time-unrolling or equilibrium models, so the pairing is not natural, but
a CLD is often a first sketch for a causal model. Obstacles: (1) the
direct-versus-total, intervention-versus-observation gap in 7.3 (above);
(2) no statement about the meaning of an absent link; (3) no latent or
unmeasured marker, and no way to say that two variables share an
unmodelled common cause; (4) `evidence.type` (7.8) is `citation`,
`data`, `expert`, `interview`, `other`: no distinction between
experimental, observational and correlational evidence, which is what
would separate a claimed cause from an association; (5) `delay` is
a boolean and `magnitude` is `short`/`medium`/`long` with relative
meaning, so lags cannot be handed to a time-series model without
extension data.

**System dynamics (XMILE, simulation).** Out of scope (D6), reasonably.
The `stock` role is descriptive only, so a CLDIF-to-XMILE converter
cannot know which links are flow links. A `flow` role (question 3)
would help.

**What would stop adoption most:** the unspecified meaning of "all else
equal" and of absent links (cannot be defended in a methods section),
fragility of loops under refinement, and no home for competing models of
the same system.

## Unclear text

Each item: section, clause, quote, the two readings, severity.

1. 7.3, `link.polarity-meaning`: "if, all else equal, an increase in X
   causes Y to be higher than it would otherwise have been". (a) Other
   variables, including mediators and feedback, held fixed; (b) total
   response with everything free. Also "when" is missing. **important**
2. 7.1 with 7.3, `link.endpoints`: "A link is a direct causal influence
   of its `source` node on its `target` node." Direct relative to the
   model's nodes (no modelled mediator), or direct in the world? Affects
   whether adding a mediator should delete or re-sign the old link.
   **important**
3. 7.2 with 7.3, `link.self-and-parallel`: "each is a separate link with
   its own ID and its own polarity". Is each polarity the effect through
   that mechanism (partial) or the effect of X on Y (total)? Appendix A
   (`l1` `"+"`, `l5` `"ambiguous"`, same pair) only makes sense under
   the first. **important**
4. 7.3: "and a decrease in X causes Y to be lower". Conjunction with the
   increase clause; one-sided links match neither definition and 7.4
   does not say which value they take. **important**
5. 7.4, `link.polarity-values`: `"ambiguous"` is "no single sign
   applies to the link" and `"unknown"` is "the polarity has not yet
   been determined". A link whose sign is known to be undeterminable, or
   one that is asymmetric, or time-dependent, fits "no single sign" and
   also "not yet determined". **minor**
6. 7.5, `link.ambiguity`: `regime-dependent`: "the sign depends on the
   operating point"; `interaction`: "the effect depends on the level of
   another variable". The second is a case of the first. **important**
7. 7.5 rule 4: "Such a link usually has not yet been broken apart: it is
   RECOMMENDED to replace it with parallel links". "Usually" asserts an
   empirical claim in normative text; and if the mechanisms are not
   separately known, the recommended replacement (each with a definite
   sign) is impossible. **minor**
8. 7.5 `dependsOn`: "array of unique node IDs". May it contain the
   link's own source or target? Not forbidden; is an interaction with
   the source itself meaningful (it is a nonlinearity)? **minor**
9. 7.6, `link.delay`: "whether the causal effect takes significant time
   compared with the other links in the model". Relative to the other
   links, so the same link's `delay` flips when unrelated links are
   added; also "significant" is undefined. `magnitude` (`short`,
   `medium`, `long`) has no stated reference at all. **important**
10. 7.7, `link.annotations`: "`confidence`: how confident the authors
    are that the link exists at all." Existence or sign? And "`strength`:
    the magnitude of the effect only": per unit change in X, relative to
    other links into Y, or relative to the range of Y? **important**
11. 6.3, `node.roles`, `goal`: "A desired state that drives corrective
    action." The target value, or the variable steered toward it?
    **important**
12. 6.3, `exogenous`: "deliberately outside the model's boundary: the
    modelers chose not to model its causes". Outside the boundary (so why
    is it a node?) or inside with no modelled causes? **minor**
13. 6.3, `stock`: "The variable accumulates." Any integrator
    (including information delays) or only visible accumulations?
    **minor**
14. 8.1, `loop.links`: "The order in which the links are written is kept
    as written ... tools MUST NOT reorder it." Does choosing a different
    start (a rotation, which 8.4 treats as the same loop) count as
    reordering? **minor**
15. 8.5, `loop.polarity`: the table's "`reinforcing` or `balancing` |
    unknown or ambiguous | warning". Does an asserted polarity mean "in
    the regime described" or "always"? Under "always" this is a
    contradiction, not an unverifiable claim. **important**
16. 8.5: "`unknown`, or no `polarity` | anything | no check" versus the
    closing sentence "asserting `"ambiguous"` for a loop whose links all
    have definite signs is a contradiction inside the model". By the same
    reasoning, asserting `"unknown"` for a fully determined loop is a
    stale statement; unexplained why it is exempt. **minor**
17. 1.3: "its named loops are real elementary cycles". "Real" could mean
    "exist in the link graph" or "exist in the system". Since the next
    paragraph disclaims real-world truth, say "actual cycles of the
    link graph". **minor**
18. 14 vs 7.5: "interaction effects" listed as deferred while `interaction`
    is defined. **important**
19. 4.3, `id.same-as`: "name the same variable elsewhere". By what
    identity criterion, when the other model's variable may be defined
    with the opposite direction ("quality" vs "defects")? The spec says
    it gives `sameAs` "no further meaning", so polarity transfer is
    undefined; an importer cannot tell whether two sameAs variables may
    be merged. **minor**
20. 1.2: "the `stock` role (Section 6.3) is a descriptive marker only" and
    7.3 "links into accumulating variables ... Polarity therefore never
    depends on node roles". How does a reader tell which variables are
    accumulating, if the role is optional and unchecked? The definition
    applies to "every link", so reading is fine, but the sentence's
    reference to accumulating variables is to a notion the format cannot
    express reliably. **minor**
21. 6.3, `node.roles`: "Roles ... A valid role MUST NOT change the
    polarity of any link". A MUST NOT whose subject is a data value, not
    a tool: what does a tool do to violate it? Probably means tools
    MUST NOT infer polarity from roles. **minor**

## Top three changes I would ask for

1. **Make the polarity definition precise (blocker for a research
   audience).** In 7.3: say whether the sign is the effect of an
   intervention on X, holding fixed every other variable (a controlled
   direct effect) or the total effect; state the horizon (short-run or
   long-run, or "the sign at the model's time scale"); say that when
   parallel links join one pair, each states the partial effect through
   its own mechanism; say what a one-sided link is. Then fix Appendix A
   so that `l1` and `l5` are different mechanisms, or make `l5` the only
   birth link.
2. **Make named loops survive refinement (important).** Either define
   loops over nodes (with links only for disambiguation), or add a
   normative duty on tools that split, merge or re-route a link to
   rewrite all named loops, and downgrade a stale loop from invalid to a
   flagged state. Also state in 8.5 whether an asserted polarity is for
   the current regime.
3. **Close the gaps in ambiguity and scope text (important).** Add a
   time-dependent reason (or say how to record transient reversal),
   merge or separate `regime-dependent` and `interaction`, resolve the
   14-versus-7.5 contradiction on interaction effects, state that an
   absent link means "not recorded" (or the opposite), forbid or
   reconcile a signed FCM weight in extensions with the core polarity,
   and say in the guide that competing models and stakeholder variants
   are not supported until a later version.
