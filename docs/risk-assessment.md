# Risk assessment of the design

Assessment date: 2026-12-19, after decisions D1–D17 in
[design-decisions.md](design-decisions.md). It covers three questions:
risks in the short term, risks if the whole systems science community
adopts the standard, and ways of thinking about CLDs the design misses.

Items are sorted by how much they matter, not by category. Mitigations
that are cheap now and expensive later are proposed as P4–P10 in
design-decisions.md. All were decided on 2026-12-19: P4, P6 and P8 as D18
(extensions), D19 (polarity) and D20 (node roles); P5 (revised), P7,
P9 and P10 as D22, D23, D24 and D25. P2 (views) became D21.

**Status update, 2026-12-19, after D47.** The v0.1 draft now exists:
the prose spec, the JSON Schema, the Python reference validator, a
second implementation in Java and a conformance suite of 151 cases.
Each item below ends with a *Status:* line saying whether it was
resolved, by which decision, or what is still open. The original text
of each item is kept, so the reasoning stays readable.

## 1. Short-term risks

1. **We've designed the validation in detail, but the schema itself
   doesn't exist yet.** There are no node or link fields, no ID rules,
   and no spelling for the polarity values. The decisions and the
   error-code registry may harden before we learn what the schema
   really needs, and early test cases will need rework as the schema
   changes.
   *Mitigation:* mark the suite and error codes as unstable until v0.1.
   *Status:* resolved. The schema, the spec's member tables, the
   validator and the suite were written together (D27–D47), and the
   suite and codes are still marked unstable. Since D48, codes and
   clause names freeze at 1.0, not at 0.1, so a release without
   outside review no longer makes bad names permanent; review is
   still needed before 1.0 (see [reviewer-guide.md](reviewer-guide.md)).

2. **Named loops written as link IDs (D10) are fragile under the most
   common CLD edit.** Inserting an intermediate variable on a link
   (A → B becomes A → X → B) is how CLDs get refined, and it breaks
   every named loop through that link. The validator then rejects the
   model until someone fixes each loop by hand.
   *Mitigation:* editing tools that update loops automatically ("insert
   node on link"), and validator messages that suggest the fix.
   *Status:* open. The design is unchanged (D10, D16), and the
   reference validator's messages report the break
   (`loop.unknown-link`, `loop.not-closed`) but do not yet suggest a
   fix. Editing tools come after v0.1.

3. **Authoring the JSON by hand is hard.** Opaque IDs, collections keyed
   by ID (D3) and loops as link IDs are good for machines and painful to
   type. Without the `.cld` DSL compiling to the JSON, or an editor,
   people inside the organization won't adopt it.
   *Status:* open, and the largest adoption risk after v0.1.
   Converters and authoring tools were deliberately left until after
   the first draft (D12).

4. **Two canonical forms are needed; the design only implies one.** A
   model's hash needs a compact canonical form such as RFC 8785 JSON
   canonicalization, which puts everything on one line. A clean git diff
   needs a pretty-printed form with sorted keys and one element per
   line. Not separating them undermines the version-control goal.
   *Proposed:* P9.
   *Status:* resolved by D24 and D34: a hash form (RFC 8785, spec
   11.2) and a storage form (spec 11.3), with `cldif hash` and
   `cldif fmt`. Both validators compute the same hash for every valid
   conformance case (D47).

5. **The no-override include rule (D13) blocks variants.** Teams
   routinely want "the base model plus scenario A" or "plus stakeholder
   B's links". D13 makes that impossible without copying files. The
   right default for v1, but variants need an answer soon.
   *Status:* deferred, and named as a known limitation in spec 14.

6. **A flat ID space (D13 item 4) won't last long across teams.** Prefix
   conventions work until two teams pick the same prefix, or someone
   renames one. Module namespaces may be needed sooner than "a later
   version".
   *Status:* partly addressed. D22 gives each model an optional URI
   and elements an optional `sameAs`, so models can refer to each
   other. Module namespaces are deferred (spec 14).

7. **Risks for the paper**
   - **Unconfirmed claims about prior art.** The comparison in
     [prior-art-review.md](prior-art-review.md) depends on items still
     marked [U] or [D]. If Stella turns out to store polarity as model
     data, part of the "polarity is a drawing attribute" claim weakens
     for that tool.
   - **Overlap with CaLMo.** Its motivation is close to ours, so the
     novelty claim needs careful positioning against it.
   - **One implementation becomes the spec.** Until a second
     implementation exists, the Python validator's quirks effectively
     define the standard.

   *Status:* the third risk is much reduced. A second implementation
   in Java was written from the prose (`implementations/`). It passes
   all 153 cases, and differential fuzzing found no disagreement on
   18,000 random models before D44–D47, 23,000 after them and 21,000
   after D49–D55. It also supports the 0.2 working draft, views
   included, and passes all 198 cases of the suite. Writing it raised
   the questions settled as D44–D47. Both implementations were
   written by the same AI model, though, so they may share blind
   spots; an implementation by other people is still needed. The
   first two risks are open: the prior-art review still has items
   marked [U], and the positioning against CaLMo is not yet written.

## 2. Risks if the whole community adopts it

1. **False rigor.** "Passes the validator" will be read as "the model is
   right". Validation only shows internal consistency; it says nothing
   about whether a link exists or what its sign is in the real world.
   The risk is worst with AI-generated CLDs: sd-ai's own evaluation
   (Schoenberg et al., arXiv:2503.15580) found models mislabeling
   polarity. At scale, the format could turn out large numbers of
   well-formed but causally wrong models that look authoritative.
   *Mitigation:* the spec, and every tool's output, says plainly what
   validation does not mean.
   *Status:* addressed as far as a format can. Spec 1.3 says what
   validation does not show, spec 13.3 asks tools to say so, and
   `cldif validate` prints that note. The risk itself remains.

2. **No extension mechanism. The most serious structural gap.** Every
   community will want fields we haven't thought of. Without a
   sanctioned place for them (XMILE has vendor namespaces), people will
   stuff data into labels or fork the format. Cheap to add now, very
   hard after adoption.
   *Proposed:* P4.
   *Status:* resolved by D18 (spec 10): one namespaced `extensions`
   object on the document and on each element, a closed core, and
   tools that must preserve unknown extensions.

3. **Identity across models is unaddressed.** A flat ID space per model
   works for one organization. With community adoption, people will
   want to say "this variable is the same one as in that published
   model": to compare stakeholder CLDs in group model building, to
   synthesize CLDs across studies, and to build shared libraries. That
   needs globally unique identifiers and a way to align variables across
   models.
   *Proposed:* P5 (keep the path open by allowing URIs as IDs).
   *Status:* the path is open: D22 gives a model URI and `sameAs` links
   from elements to other models' elements. Aligning variables across
   models is deferred.

4. **Governance, and Lean as the normative spec.** If the Lean
   definitions become normative, very few practitioners will be able to
   read the authoritative definition, and control concentrates in a
   small group.
   *Mitigation:* keep the prose spec normative and treat Lean as a
   verified formalization of it, with the conformance suite settling
   disagreements. (Decided as D27 on 2026-12-19.) Mass adoption also
   needs a governance body,
   versioning rules and a deprecation policy, none of which exist yet.
   *Status:* the Lean question is settled (D27). Versioning rules
   exist for the format (D29.6, spec 3.3 and 9.6) and for codes (spec
   12.8). A governance body and a deprecation policy do not; see
   [publication-venues.md](publication-venues.md).

5. **Lock-in to one way of thinking.** Once tools converge on the
   standard, whatever it can't express becomes hard even to think
   about. Section 3 lists what that currently includes.

6. **Privacy.** Provenance fields (who added a link, and when) contain
   personal data. CLDs of organizations often describe sensitive
   dynamics, such as blame, power or failure loops. Publishing models
   widely raises data-protection questions.
   *Mitigation:* make it easy to strip provenance before sharing.
   *Status:* addressed for the core. Spec 7.9 allows roles or
   pseudonyms in `addedBy`, records dates without times (D32.10), and
   says tools that publish models SHOULD offer to remove provenance.
   `cldif strip-provenance` does that for a whole model (D23): it
   removes every `provenance` member, updates the include hash pins
   that the change would break, and can write a stripped copy
   (`--out`) or only report (`--check`). Personal data elsewhere, such
   as in `metadata.authors`, `evidence` notes or extension data, is
   left to the person sharing the model.

7. **Smaller items**
   - **Labels are single strings.** Multilingual participatory work
     needs labels in several languages.
   - **Converters will define behavior in practice.** Whatever they lose
     or keep on import is what people will experience as the standard.
   - **"Show all loops" will be expected.** Users will expect tools to
     list every loop, which can grow exponentially, so the spec should
     give guidance on enumeration limits.

   *Status:* all three are open. Multilingual labels are named as a
   known limitation in spec 14; since D53, `metadata.language` at
   least says which language the labels are in. The spec gives no guidance on loop
   enumeration yet; it stores only named loops (D5).

## 3. Ways of thinking about CLDs the design misses

### Should be addressed in v1

- **What polarity means hasn't been defined.** Polarity is model data
  (D1), but nothing says what `+` means. The standard SD literature has
  two definitions: the "all else equal, B moves in the same direction as
  A" rule, and a separate one for links into stocks ("A adds to B").
  Richardson's critiques exist because these differ. Without a
  definition, two organizations can encode the same belief differently.
  *Proposed:* P6.
  *Status:* resolved by D19 (spec 7.3): one counterfactual definition,
  confirmed in Sterman (2001). The sources for the two definitions and
  the critique are now recorded under "To verify before citing".
- **"Ambiguous" lumps different situations together:** the sign changes
  with the operating point; several mechanisms push in opposite
  directions; or the effect depends on another variable (an
  interaction). These mean different things to a modeler. Interaction
  effects ("A affects C only when B is high") can't be represented with
  pairwise links at all.
  *Proposed:* part of P6 (an optional reason for ambiguity).
  *Status:* resolved by D19 (spec 7.5): `ambiguity.reason` is
  `regime-dependent`, `opposing-mechanisms` or `interaction`, and an
  interaction may name the nodes it depends on (`dependsOn`). Since
  D50, `interaction` means that the sign depends on another variable,
  and any link may name the variables that change its size in
  `moderatedBy`, keeping its sign. Real interaction effects between
  links are still deferred.
- **Links carry more than polarity.** Practitioners also record
  confidence that the link exists at all, evidence (SD-JSON's
  `reasoning`), strength (LOOPY, Kumu), and delay *length*, not just
  whether there is one. Delay as a yes/no value is thin for a standard
  that treats delay as part of the model.
  *Proposed:* P7.
  *Status:* resolved by D23 (spec 7.6–7.9): `delayDetail`,
  `mechanism`, `confidence`, `strength`, `evidence` and `provenance`.
- **Nodes have roles.** Practitioners mark stocks inside CLDs,
  exogenous or boundary variables, policy levers and goals. Archetypes
  depend on roles ("goal" in Drifting Goals, "symptomatic fix" in
  Shifting the Burden). CaLMo and our earlier analysis both found that
  structure alone can only nominate archetype candidates; optional
  roles are what would let tools confirm them.
  *Proposed:* P8.
  *Status:* resolved by D20, D33 and D37 (spec 6.3): `stock`,
  `exogenous`, `goal` and `policy`, plus namespaced extension roles.

### Needs at least a place to go

- **The analysis layer was dropped.** The first discussion
  ([cld-schema-and-lean.md](cld-schema-and-lean.md)) proposed a separate
  layer for claims about the model: loop names, archetype labels and
  similar. The decisions then put named loops into the model (D5), and
  nothing now says where archetype labels or other interpretations go.
  *Proposed:* P10.
  *Status:* resolved by D25: analysis documents, planned for v0.3
  (D26).
- **CLDs explain behavior over time.** In SD practice a CLD goes with a
  reference mode (the behavior-over-time graph) and a dynamic
  hypothesis. The design has nowhere to attach them. CLDs are also often
  presented loop by loop as a story; views select subsets (D4), but not
  an order in which to reveal them.
- **Models are often contested, not single truths.** Group model
  building produces competing CLDs from different stakeholders, with
  disagreement about specific links. The design treats a model as one
  agreed structure. Per-link attribution (P7) and variants (short-term
  risk 5) partly cover this; representing alternative hypotheses
  properly is a bigger question.
- **Levels of abstraction.** A node that stands for a whole sub-CLD you
  can zoom into is different from splitting files. Includes organize
  *storage*, not *meaning*. Li et al.'s mappings between granularities
  (arXiv:2509.18475) are the formal version of this.
- **Links to stock-and-flow models.** D6 leaves stock-and-flow models to
  XMILE, but there's no way to say "this CLD variable corresponds to
  that XMILE stock". That breaks the path from a CLD to the simulation
  model built from it.
- **Neighboring communities use the same structure.** Fuzzy cognitive
  maps are signed, weighted directed graphs. Ecology's loop analysis
  (Levins) uses signed graphs where self-loops are central (only
  partly verified; see "To verify before citing").
  Causal-inference researchers work on cyclic causal models. Optional
  link weights (P7) and the self-loop support already decided (D8) would
  open the format to these communities at little cost; ignoring them
  makes it an SD-only format.
  *Status:* the cheap part is done: self-loops are allowed (D8), and
  `cldif.fcm` is reserved for fuzzy cognitive map weights (D23). The
  sources for these claims are recorded under "To verify before
  citing". The other items in this section are deferred.

## Deferred, to be named as known limitations in the paper

- Variants and overrides (short-term risk 5).
- Module namespaces (short-term risk 6).
- Aligning variables across models (community risk 3, beyond P5).
- Governance, versioning and deprecation policy (community risk 4).
- Reference modes, dynamic hypotheses and presentation order.
- Competing hypotheses and stakeholder perspectives.
- Levels of abstraction and links to XMILE models.
- Interaction effects between links.
- Labels that are only whitespace, and duplicate-label warnings that
  ignore case and spacing (practitioner cold read; deferred past 0.1
  on 2026-12-21, since a later 0.x release can add them as warnings).
- From the cold-read inventory of 2026-12-21 (details in
  [cold-read-review.md](cold-read-review.md)): includes from outside
  the root directory, metadata in fragments, namespace labels starting
  with a digit, link descriptions and loop tags, a warning for a bare
  `"ambiguous"`, sign confidence, kinds of evidence, latent variables,
  boundary and purpose statements, information versus material links,
  and a mapping from Levins' loop analysis.

## To verify before citing

- [x] The two definitions of link polarity in the SD literature, and
      Richardson's critique. Checked 2026-12-19, through two sources
      that quote or summarize Richardson; Richardson's own paper was
      not read:
      - Schaffernicht, M. (2007), Causality and diagrams for system
        dynamics, *Proceedings of the 25th International Conference
        of the System Dynamics Society*, Boston,
        <https://proceedings.systemdynamics.org/2007/proceed/papers/SCHAF239.pdf>.
        It states the "popular" same-direction definition, says it
        "is easily shown to be flawed (Richardson, 1997)" with the
        birth-rate and population example, and gives Richardson's
        alternative: "the independent variable adds to the dependent
        variable" (pp. 16 and 18 of the PDF).
      - Sterman, J. D. (2001), Fine-tuning your causal loop
        diagrams, part I, *The Systems Thinker* 12(5), excerpted from
        *Business Dynamics*,
        <https://thesystemsthinker.com/wp-content/uploads/pdfs/120502pk.pdf>.
        It recommends "+" and "–" over "s" and "o" "because it applies
        equally correctly to ordinary causal links and to the
        flow-to-stock links", citing Richardson (1997).
      - Both give the same citation for the critique: Richardson, G. P.
        (1997), Problems in causal loop diagrams revisited, *System
        Dynamics Review* 13(3), 247–252. Its full text, at
        <https://www.albany.edu/~gpr/CLDs2.pdf>, now requires a
        university login. Cite it as "as summarized by Schaffernicht
        (2007)" until it is read. The earlier paper, Richardson (1986),
        Problems with causal-loop diagrams, *System Dynamics Review*
        2(2), 158–170, DOI 10.1002/sdr.4260020207, was found only as a
        bibliographic record.
- [x] Fuzzy cognitive maps as signed, weighted digraphs with
      self-loops. Checked 2026-12-19 in Osoba, O. and Kosko, B. (2019),
      Beyond DAGs: modeling causal feedback with fuzzy cognitive maps,
      arXiv:1906.11247v2, <https://arxiv.org/pdf/1906.11247v2.pdf>: "FCMs are
      fuzzy signed directed graphs" (abstract), users draw "signed and
      weighted causal edges", the cycles "model causal feedback from
      self-loops to multi-path causality", and "the matrix diagonal
      lists any causal self-excitation" of the concept nodes. Kosko
      co-wrote it; it cites the original, Kosko, B. (1986), Fuzzy
      cognitive maps, *International Journal of Man-Machine Studies*
      24(1), 65–75, DOI 10.1016/S0020-7373(86)80040-2, which was not
      read (paywalled).
- [ ] Levins' loop analysis: signed digraphs, and the claim that
      self-loops are central. Partly checked 2026-12-19:
      - Signed digraphs: confirmed in the documentation of the R
        package LoopAnalyst (Dinno, version 1.2-8, 2026), "A
        Collection of Tools to Conduct Levins' Loop Analysis", whose
        `graph.cm` "Represents a community matrix as a signed
        digraph in the dot language", and whose example community
        matrix holds only signs ("A 4 by 4 (-1, 0, 1) matrix"),
        <https://archive.linux.duke.edu/cran/web/packages/LoopAnalyst/LoopAnalyst.pdf>
        (a CRAN mirror). It gives the
        sources: Levins, R. (1974), Discussion paper: the qualitative
        analysis of partially specified systems, *Annals of the New
        York Academy of Sciences* 231, 123–138, DOI
        10.1111/j.1749-6632.1974.tb20562.x; and Puccia, C. J. and
        Levins, R. (1986), *Qualitative Modeling of Complex Systems:
        An Introduction to Loop Analysis and Time Averaging*, Harvard
        University Press. Neither was read.
      - Self-loops: only indirect support. Thorne, M. A. S. et al.
        (2021), Matrix scaling and tipping points, *SIAM Journal on
        Applied Dynamical Systems* 20(2), 1090–1103,
        <https://par.nsf.gov/servlets/purl/10376500>, says of community
        matrices built "following Levins' construction" that "the
        stabilizing role of self-regulation was well understood"; the
        self-regulation terms are the diagonal entries, which a signed
        digraph draws as self-loops. That is about community matrices
        in general, not about loop analysis. Until Levins (1974) or
        Puccia and Levins (1986) is read, say "signed digraphs that
        include self-effects", not that self-loops are "central".
- [x] RFC 8785 (JSON Canonicalization Scheme) details. Checked
      2026-12-19 against <https://www.rfc-editor.org/rfc/rfc8785>; see
      D34.
- [x] The counterfactual polarity definition adopted in D19 ("higher
      than it would otherwise have been"). Confirmed 2026-12-19 in
      Sterman (2001), System dynamics modeling: tools for learning in
      a complex world, *California Management Review* 43(4), 8–25,
      pp. 18–19; reprint at
      <https://faculty.sites.iastate.edu/tesfatsi/archive/tesfatsi/SystemDynamics.JohnSterman2001.pdf>.
- [x] Sterman, *Business Dynamics* (2000), Chapter 5, Table 5-1: no
      longer cited. Tried 2026-12-19: no legitimate online copy of the
      table was found, and Sterman (2001), above, is excerpted from
      the book but does not reproduce it. The maintainer chose to drop
      the citation from the spec (2026-12-19) rather than check it
      against the book. Check the book before citing it again.
