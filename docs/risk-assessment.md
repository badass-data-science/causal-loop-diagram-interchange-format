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

## 1. Short-term risks

1. **We've designed the validation in detail, but the schema itself
   doesn't exist yet.** There are no node or link fields, no ID rules,
   and no spelling for the polarity values. The decisions and the
   error-code registry may harden before we learn what the schema
   really needs, and early test cases will need rework as the schema
   changes.
   *Mitigation:* mark the suite and error codes as unstable until v0.1.

2. **Named loops written as link IDs (D10) are fragile under the most
   common CLD edit.** Inserting an intermediate variable on a link
   (A → B becomes A → X → B) is how CLDs get refined, and it breaks
   every named loop through that link. The validator then rejects the
   model until someone fixes each loop by hand.
   *Mitigation:* editing tools that update loops automatically ("insert
   node on link"), and validator messages that suggest the fix.

3. **Authoring the JSON by hand is hard.** Opaque IDs, collections keyed
   by ID (D3) and loops as link IDs are good for machines and painful to
   type. Without the `.cld` DSL compiling to the JSON, or an editor,
   people inside the organization won't adopt it.

4. **Two canonical forms are needed; the design only implies one.** A
   model's hash needs a compact canonical form such as RFC 8785 JSON
   canonicalization, which puts everything on one line. A clean git diff
   needs a pretty-printed form with sorted keys and one element per
   line. Not separating them undermines the version-control goal.
   *Proposed:* P9.

5. **The no-override include rule (D13) blocks variants.** Teams
   routinely want "the base model plus scenario A" or "plus stakeholder
   B's links". D13 makes that impossible without copying files. The
   right default for v1, but variants need an answer soon.

6. **A flat ID space (D13 item 4) won't last long across teams.** Prefix
   conventions work until two teams pick the same prefix, or someone
   renames one. Module namespaces may be needed sooner than "a later
   version".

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

2. **No extension mechanism. The most serious structural gap.** Every
   community will want fields we haven't thought of. Without a
   sanctioned place for them (XMILE has vendor namespaces), people will
   stuff data into labels or fork the format. Cheap to add now, very
   hard after adoption.
   *Proposed:* P4.

3. **Identity across models is unaddressed.** A flat ID space per model
   works for one organization. With community adoption, people will
   want to say "this variable is the same one as in that published
   model": to compare stakeholder CLDs in group model building, to
   synthesize CLDs across studies, and to build shared libraries. That
   needs globally unique identifiers and a way to align variables across
   models.
   *Proposed:* P5 (keep the path open by allowing URIs as IDs).

4. **Governance, and Lean as the normative spec.** If the Lean
   definitions become normative, very few practitioners will be able to
   read the authoritative definition, and control concentrates in a
   small group.
   *Mitigation:* keep the prose spec normative and treat Lean as a
   verified formalization of it, with the conformance suite settling
   disagreements. (Decided as D27 on 2026-12-19.) Mass adoption also
   needs a governance body,
   versioning rules and a deprecation policy, none of which exist yet.

5. **Lock-in to one way of thinking.** Once tools converge on the
   standard, whatever it can't express becomes hard even to think
   about. Section 3 lists what that currently includes.

6. **Privacy.** Provenance fields (who added a link, and when) contain
   personal data. CLDs of organizations often describe sensitive
   dynamics, such as blame, power or failure loops. Publishing models
   widely raises data-protection questions.
   *Mitigation:* make it easy to strip provenance before sharing.

7. **Smaller items**
   - **Labels are single strings.** Multilingual participatory work
     needs labels in several languages.
   - **Converters will define behavior in practice.** Whatever they lose
     or keep on import is what people will experience as the standard.
   - **"Show all loops" will be expected.** Users will expect tools to
     list every loop, which can grow exponentially, so the spec should
     give guidance on enumeration limits.

## 3. Ways of thinking about CLDs the design misses

### Should be addressed in v1

- **What polarity means hasn't been defined.** Polarity is model data
  (D1), but nothing says what `+` means. The standard SD literature has
  two definitions: the "all else equal, B moves in the same direction as
  A" rule, and a separate one for links into stocks ("A adds to B").
  Richardson's critiques exist because these differ. Without a
  definition, two organizations can encode the same belief differently.
  *Proposed:* P6.
- **"Ambiguous" lumps different situations together:** the sign changes
  with the operating point; several mechanisms push in opposite
  directions; or the effect depends on another variable (an
  interaction). These mean different things to a modeler. Interaction
  effects ("A affects C only when B is high") can't be represented with
  pairwise links at all.
  *Proposed:* part of P6 (an optional reason for ambiguity).
- **Links carry more than polarity.** Practitioners also record
  confidence that the link exists at all, evidence (SD-JSON's
  `reasoning`), strength (LOOPY, Kumu), and delay *length*, not just
  whether there is one. Delay as a yes/no value is thin for a standard
  that treats delay as part of the model.
  *Proposed:* P7.
- **Nodes have roles.** Practitioners mark stocks inside CLDs,
  exogenous or boundary variables, policy levers and goals. Archetypes
  depend on roles ("goal" in Drifting Goals, "symptomatic fix" in
  Shifting the Burden). CaLMo and our earlier analysis both found that
  structure alone can only nominate archetype candidates; optional
  roles are what would let tools confirm them.
  *Proposed:* P8.

### Needs at least a place to go

- **The analysis layer was dropped.** The first discussion
  ([cld-schema-and-lean.md](cld-schema-and-lean.md)) proposed a separate
  layer for claims about the model: loop names, archetype labels and
  similar. The decisions then put named loops into the model (D5), and
  nothing now says where archetype labels or other interpretations go.
  *Proposed:* P10.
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
  (Levins) uses signed graphs where self-loops are central.
  Causal-inference researchers work on cyclic causal models. Optional
  link weights (P7) and the self-loop support already decided (D8) would
  open the format to these communities at little cost; ignoring them
  makes it an SD-only format.

## Deferred, to be named as known limitations in the paper

- Variants and overrides (short-term risk 5).
- Module namespaces (short-term risk 6).
- Aligning variables across models (community risk 3, beyond P5).
- Governance, versioning and deprecation policy (community risk 4).
- Reference modes, dynamic hypotheses and presentation order.
- Competing hypotheses and stakeholder perspectives.
- Levels of abstraction and links to XMILE models.
- Interaction effects between links.

## To verify before citing

- [ ] The two definitions of link polarity in the SD literature, and
      Richardson's critique: exact sources (likely Richardson's papers
      in *System Dynamics Review* and Sterman's *Business Dynamics*).
- [ ] Levins' loop analysis and the fuzzy cognitive map literature:
      sources for the claims about signed graphs and self-loops.
- [x] RFC 8785 (JSON Canonicalization Scheme) details. Checked
      2026-12-19 against <https://www.rfc-editor.org/rfc/rfc8785>; see
      D34.
- [x] The counterfactual polarity definition adopted in D19 ("higher
      than it would otherwise have been"). Confirmed 2026-12-19 in
      Sterman (2001), System dynamics modeling: tools for learning in
      a complex world, *California Management Review* 43(4), 8–25,
      pp. 18–19; reprint at
      <https://faculty.sites.iastate.edu/tesfatsi/archive/tesfatsi/SystemDynamics.JohnSterman2001.pdf>.
- [ ] Sterman, *Business Dynamics* (2000), Chapter 5, Table 5-1: check
      the definitions of link polarity against the book before citing
      it (secondary sources only so far).
