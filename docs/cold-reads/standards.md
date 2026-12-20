# Standards-editor review of CLDIF 0.1 (draft of 2026-12-19)

> **An AI stand-in, not a human review.** Written on 2026-12-19 by a
> Claude model asked to read the draft in this role, with read-only
> access to a snapshot taken before the fixes recorded in
> [cold-read-review.md](../cold-read-review.md). Kept as written,
> except that scratch paths were removed; some claims in it are wrong,
> and the triage says which.

Scope: reviewer-guide.md (path "If you work on data formats or
standards"); spec Sections 2, 3, 9, 10, 11, 12, 13 read closely;
Sections 1, 4-8, 14 read fully but less critically; Appendices A-C not
reviewed; error-codes.json and conformance/README.md consulted; a few
case directory names and one case.json inspected. Severity: **blocker**
(must change before release), **important**, **minor**. Quotes are
verbatim, line breaks normalised.

## Answers to questions 7-11

### 7. Names (`validation.errors`, `validation.warnings`)

Mostly clear and consistent (`X.duplicate-Y`, `X.Y-without-Z`,
`X.not-closed`). Several names should change now, because 12.8 says
"Once released, a code is never renamed or reused":

- **Same condition, two vocabularies (important).** 12.5 uses
  `model.dangling-reference` ("A link's source or target is not a
  node"), `loop.unknown-link` and `link.depends-on-unknown-node`. 12.7
  reserves `view.unknown-reference` and `analysis.unknown-reference`.
  Pick one word. `unknown-` is already in four codes, so
  `model.dangling-reference` is the odd one out.
- **`model.` means a stage, not a subject (important).** `model.*`
  codes sit beside `node.*`, `link.*`, `loop.*` and `extension.*`, all
  model-stage, while `include.*` is both a subject and a stage, and
  `json.`/`version.`/`schema.` are neither. A reader cannot predict a
  prefix. Either prefix by subject only (`id.duplicate`,
  `link.dangling-endpoint`) or document the rule.
- **`link.ambiguity-without-ambiguous` (minor, ugly).** It reads as a
  tautology. `link.ambiguity-on-definite-polarity` or
  `link.ambiguity-not-ambiguous` says what is wrong.
- **`json.not-i-json` (minor).** Double negative, and the meaning
  merges two faults ("an unpaired surrogate or a number outside the
  double range"). Two codes (`json.unpaired-surrogate`,
  `json.number-out-of-range`) would let a case state which fault it
  tests. Merging is cheap now and impossible later.
- **`include.document-member-in-fragment` (important).** The text uses
  three names for one idea: "Root only" (3.4), "Document-level
  members" (9.7), and "document-member" in the code, while the clause
  is `include.root-members`. Choose one.
- **`include.not-found` is also the code for a path that differs only
  in case (9.3 item 4) and for directories (case
  `include-directory`).** Acceptable, but say so in 12.5.
- **`schema.invalid` is a catch-all (important).** 12.5: "including
  invalid IDs, unknown members, invalid values and invalid paths".
  Repeated role, a bad date, a bad ID, an unknown member and a missing
  `polarity` all share one code, while the equally small
  `node.invalid-role` has its own. The split is arbitrary
  (`schema-repeated-role` is `schema.invalid`, a misspelled role is
  `node.invalid-role`), and because 12.3 lets schema pointers differ,
  `schema.invalid` cases can only be checked by code and file. See
  Naming below.

Clause names are covered under Naming.

### 8. Includes (`include.merge`, `include.root-members`)

"Nothing overrides anything" is a defensible, simple rule: it makes
union order-independent and flattening well defined. But the
combination of three restrictions is probably too strict for real use:

- **Shared libraries outside the root directory are impossible
  (important).** 9.3 item 3: a path leaves the root directory if "a
  `..` segment would go above the root directory". The root directory is
  the directory of the root file, so a sibling `../shared/units.cldif.json`
  in a monorepo cannot be included, and the user must copy it. A
  stated reason (no reads outside the tree) is a security goal for a
  validator; consider a configurable allowed-root, or say that the
  restriction is a validator-side sandbox and not a property of the
  document.
- **Fragments carry no metadata (important, 9.7).** "MUST NOT appear in
  a fragment": `metadata` (title, authors, `license`), `uri`,
  file-level `extensions`. A shared fragment cannot state its own
  license or authors, although 5 has `license`. Mixed-licence
  composition is the normal case for shared libraries. At least allow a
  `metadata` subset, or an `extensions` object, in fragments.
- **No way to refine an imported element** (add a tag, an
  extension, a delay flag) without editing the imported file;
  `model.duplicate-id` is final. This is a known limitation (Section
  14); say so in 9.5 as intended.
- **No error for "defined but never used" or "included but
  contributes nothing"**: fine, noted only for completeness.

### 9. Extensions (`extension.namespaces`)

- **Grammar is too narrow at the label level (minor, but irreversible
  in one direction).** `^[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*)+$` rejects
  every reverse-domain name with a digit-leading label (`com.3m`,
  `io.1password`) and permits `a-.b-`. Loosening later is compatible,
  tightening is not, so the risk is low, but anyone with such a domain
  is told to invent another namespace.
- **Nothing ties a namespace to an owner**, so `org.example.risk` can
  be claimed by anyone. Acceptable for 0.1 but should be stated as a
  non-goal.
- **Reserved-prefix text is redundant.** 10.2: "The namespace `cldif`
  and every namespace starting `cldif.` are reserved". `cldif` alone
  cannot match the grammar (one segment), so only the prefix rule is
  needed.
- **"permitted" is undefined.** 10.2 and 12.5: "A key that is not a
  valid or permitted namespace". Permitted = not reserved, presumably.
  Say that or delete the word.
- **Extension roles (6.3) and extension namespaces (10.2) use two
  grammars** (namespace plus `:` plus name, versus a bare namespace),
  and an extension role does not have to match any `extensions` key.
  State explicitly that they are unrelated.
- **Missing core places that will push data into labels.** I can see
  that `links` have no `description`/`label`/`note` field except the
  free-text `mechanism`, that `loops` have no `tags` although views
  select by `tags` (Section 14 lists `tags` as a selector, and only
  nodes and links can carry them), and that fragments cannot carry any
  description (above). I did not assess CLD domain needs.

### 10. Identity and hashing (`hash`)

SHA-256 over RFC 8785 of the flattened model is a sound, implementable
definition of "the same byte-level content, independent of file
splitting". It is not a definition of "the same model":

- **The hash includes `metadata`, `uri`, provenance and every
  extension** (11.1 keeps them), so changing `metadata.modified` or a
  `provenance.addedBy` changes the "identity".
- **Set-like arrays are order-sensitive.** `roles`, `tags`, `sameAs`,
  `authors` and `dependsOn` are all "unique" arrays with no stated
  order meaning; JCS "keeps the order of array items". Two documents
  that differ only in the order of `roles` hash differently.
- **`"polarity": "unknown"` on a loop and no `polarity` mean the same**
  (8.5 table: `"unknown"`, or no `polarity` | anything | no check) but
  are not collapsed by 11.1, which omits only `"delay": false` and
  empties.
- **Rotation of a loop's `links`** gives a different hash but the same
  cycle by 8.4, though 8.1 deliberately preserves order, so this one is
  defensible.
- **Two things share the `sha256:` format with different inputs.** The
  include pin (9.4 item 3) hashes the *file's* canonical form, the
  identity (11.2) hashes the *flattened model*. For a standalone
  fragment with `"delay": false` these differ. Section 9.2 says "The
  `hash` format is the same as for model identity", which invites the
  assumption that the values are the same.

Recommendation: either define a normalising step (sort set-like arrays,
drop `unknown` loop polarity) or stop saying that "documents which mean
the same thing" hash the same (see finding A1), and call the value a
content hash. Name the design explicitly in 11.2.

### 11. Clarity

Yes: see "Ambiguities and contradictions". The worst are A1-A6.

## Ambiguities and contradictions

**A1. Hash claim is false as written (blocker). Section 11.1, clause
`flatten`.** "The omission rule means that documents which mean the
same thing, such as a link with `"delay": false` and one with no
`delay` member, flatten and hash the same." Counter-examples: reordered
`roles`/`tags`, loop `polarity: "unknown"` versus absent (8.5). Either
extend the rule or reword it as "documents that differ only in the
listed ways".

**A2. `include.version-mismatch` is unreachable in 0.1 and untested
(blocker). Sections 3.3 and 9.6, clauses `file.version`,
`include.versions`.** 3.3: the validator "MUST report
`version.unsupported`, with the pointer `/cldif`, and MUST NOT check
that file further". 9.6: "A file that does not agree with the root is
reported as `include.version-mismatch`". A 0.1 validator reading a
0.1 root and a fragment with any other version produces
`version.unsupported`, so 9.6 can fire only for a validator that
supports several versions, which does not exist. The conformance README
admits "every v0.1 error code has at least one invalid case, except
`include.version-mismatch`". A released, frozen code that no
implementation can emit and no case can test is a defect. Define which
code wins when both apply, and either give the code a test (a
two-version fixture, or a validator option) or move it to 12.7.

**A3. Normative requirements that no conforming validator may
detect (important). Sections 3.8, 4.2, 5, 7.9, clauses
`file.string-patterns`, `id.model-uri`, `metadata`.** 3.8: "A value that
matches but breaks those rules, such as the date `2026-02-30`, is still
not conforming, but a validator is not required to detect it in this
version." 4.2: "MUST be an absolute URI with no fragment, matching
the `absolute-URI` production of RFC 3986". No error code exists for
the stricter check (12.3 requires "an error code from Section 12.5 or
12.6"), so a validator cannot even report it except as `schema.invalid`.
So "not conforming" and "valid" (12.2: valid iff no errors) are
simultaneously true of `2026-02-30`. Either specify the stricter check
with a code, or say these values are valid and the pattern is the whole
rule, and soften 4.2 and 5 ("RFC 3339 `full-date`").

**A4. Authority order of the normative artifacts is circular
(important). Sections 2.1 and 13.4, clauses `file.*`, `conformance.suite`.**
2.1.3: "until it is, the conformance suite settles what implementations
must do". 2.1.4: "the prose takes precedence ... the conformance
suite settles what implementations must do until it is fixed". 13.4:
"Where this text is unclear, the suite settles what implementations
must do". So prose beats schema, but the suite beats both when either
is "unclear", and nothing says what happens when the suite flatly
contradicts clear prose. The suite is also written by the same
author as the prose (reviewer guide: "written with the same AI model").
State a single order (prose > suite > schema, with a defect process)
and say that a suite/prose conflict is a suite bug.

**A5. Findings inside one loop: skipped or not? (important). Section
8, clauses `loop.links`, `loop.closed`, `loop.elementary`.** "The
checks in Sections 8.1 to 8.3 are applied in that order, and each
assumes the previous ones passed." That does not say a later check is
suppressed. For a loop with an unknown link, what does a validator that
reports every error do for 8.2? For a non-closed loop with a repeated
source, is `loop.not-elementary` reported ("Given that the loop is
closed...")? Also unclear: one `loop.unknown-link` per bad item or one
per loop (the text says "with a pointer to the array item", so
presumably per item). Two careful implementers differ. Say "a loop that
fails a check is not subjected to later checks and receives no
polarity check" and that 8.1 reports every bad item.

**A6. Fragment with another version: two rules apply (important).
Sections 3.3, 9.6, 12.1.** See A2; also 3.3 says a validator "does not
check that file further", but 12.1 says each fragment "is parsed and
checked against the schema before its own includes are followed", and
9.4 item 3 pins are checked "only when the included file passed the
`parse` and `schema` stages". For a fragment whose version is
unsupported, the spec does not say whether its includes are followed,
and whether the stage is "passed". The case `include-pin-on-unsupported-version`
exists, so the behaviour is decided in the suite, not the text (see A4).

**A7. Nondeterminism written into the normative text (important).**
- 3.1 item 5: "A file that is too deep and also breaks another rule of
  this section may be reported with either code." and the reporting
  rule "A validator MAY stop at the first error, or MAY report every
  error it finds; both are conforming." Together with 9.4 item 2
  ("which others it reports is not specified") the report for one input
  is allowed to differ. That is a deliberate trade-off, but the title
  of 12.4 is "Deterministic reports" and the section only defines ID
  order. Rename 12.4 or give it content; and state in 12.1 that
  validity (not the error set) is the interoperable result.
- 12.4 says "order of ID" matters "where this specification says a
  finding is reported on one of several elements (Sections 6.1 and
  8.4)", but 9.4 (cycle location) and 9.5 (`model.duplicate-id`
  location) have their own orderings that 12.4 does not mention, and
  9.5's "located at the definition that comes later in this order" is
  ambiguous for three definitions (second only, or second and third).

**A8. Symbolic-link rule cannot be tested or implemented uniformly
(important). Section 9.3 item 3, clause `include.paths`.** "reaching
the file on disk would pass through a symbolic link (or a similar
redirection) to a location outside the root directory. A validator MUST
NOT follow such a link". "Similar redirection" is undefined (Windows
junctions, mount points, hard links, bind mounts). A data-only suite
cannot ship symlinks portably (git on Windows), the rule has no
meaning for an archive or in-memory validator, and the case list has
`include-outside-root*` but no symlink case. Move the symlink rule to
an implementation note or make the text conditional ("where the file
system has links").

**A9. Normative text in "Notes" and informative text with
requirements (minor/important). Sections 11.2, 11.3, 3.1.** 11.2 item 4
("The hash is computed over the exact UTF-8 bytes RFC 8785 produces,
with no byte-order mark and no trailing newline") sits under "Notes on
how this applies to CLDIF" and is a requirement without a keyword;
2.2 says only keyworded text is normative. `file.naming` and
`storage-form` have SHOULDs that no finding can report ("Files kept in
version control SHOULD use the storage form") and 3.1 item 4: "Integers
in extension data SHOULD lie between −(2⁵³ − 1) and 2⁵³ − 1" has no
warning code. 12.8-style "lint" has no registry. Either add lint
warning codes or mark these as recommendations in informative text.

**A10. Lowercase modal verbs carry requirements (important). Many
places.** 2.2 defines keywords only in capitals, but some obligations
use lowercase: 3.1 item 2 ("No JSON object in a file may contain the
same key twice"), 6.3 ("Roles may cause warnings"; is
`node.exogenous-has-inputs` mandatory? 12.6 lists it, 6.1 and 8.4 use
MUST for their warnings, 6.3 and 7.5 do not), 12.3 ("a pointer SHOULD be
given but may differ between validators"), 3.1 item 5. Inconsistent:
`node.duplicate-label` and `loop.duplicate-cycle` are MUST; the other
three warnings are not stated as MUST anywhere (7.5: "causes the
warning"; 8.5 table: "warning"). 13.2 item 1 covers "the codes of
Sections 12.5 and 12.6", which implies all, but say it once.

**A11. Reference to an ID of the wrong kind (minor). Sections 4.1,
7.1, 7.5, 8.1.** Nodes, links and loops share one ID space. 12.5 says
`model.dangling-reference` is for a source or target that "is not a
node", which settles it for links, but 7.5 rule 3 ("name a node in the
resolved model") and 8.1 ("the ID of a link") do not say a node ID in
`loops[*].links` is `loop.unknown-link` (the 12.5 text, "a link that
does not exist", is ambiguous on this). Add one sentence.

**A12. "Unchanged" extensions (minor/important). Section 10.3 item 2,
clause `extension.rules`.** "MUST preserve extensions they do not
understand, unchanged, on read and on write". Round-tripping re-serialises
numbers (`1.50`, `1E3`, integers above 2⁵³, `1e-400` which 3.1 turns into
zero) and may reorder keys. Define "unchanged" as equal JSON values
under I-JSON number semantics.

**A13. Terms used before or without definition (minor).**
- "collection" (4.1: "in exactly one collection of exactly one
  file"; defined only implicitly as `nodes`, `links`, `loops`).
- "definite sign", "definite derived polarity" (7.5, 12.5), meaning
  `+` or `-`.
- "permitted" namespace (10.2, above).
- "supported" version (3.3, `version.unsupported`): exact string?
  range? After 1.0, 9.6 allows different minors in one model, but a
  validator that "supports" 1.0 and reads a 1.1 file is not told what to
  do, and 3.5 makes the core closed.
- "stage" used in 6.3, 9.4, 13.1 before 12.1 defines it (only a
  forward reference problem).
- 2.3: "Error: a finding that makes a model invalid" is circular with
  12.2 ("valid if and only if validation reports no errors").

**A14. Garbled sentence (minor). Section 12.1.** "The one such checks
in the schema stage are made before the schema is chosen". Presumably
"The only such checks".

**A15. Fragment conformance depends on role (minor). Sections 3.4,
13.1.** 13.1: "A conforming file passes the `parse` and `schema`
stages", but root-only members in a fragment are a stage-`include`
error, and the schema must accept them (9.1: "Every file uses the same
JSON Schema"). So a fragment with `uri` is a "conforming file". Reword.

**A16. Tools versus validators for "MUST NOT fetch" (minor). 4.3
versus 7.8.** `sameAs`: "Validators MUST NOT fetch these URIs";
evidence `ref`: "Validators and tools MUST NOT fetch evidence
references". Make them consistent. Both are unobservable in a data-only
suite.

**A17. Untestable normative statements (minor).** 7.3 ("all else
equal, an increase in X causes Y to be higher...") is the semantic core
and cannot be checked by any case. That is fine, but 6.3's "A valid role
MUST NOT change the polarity of any link" and 7.6's "significant time
compared with the other links" are requirements on meaning, not on
documents or validators. Mark them as definitions, not requirements.

**A18. Flattening and conformance (important). Section 13.2 item 4
vs 13.4.** 13.2: a conforming validator "produces the flattened model
of Section 11.1 for a valid model", but 13.4 says of the identity that
"a validator that computes it can check it against the case", and the
README says an implementation that does not compute identities "is
unaffected". So flattening is a MUST in 13.2 and optional in practice;
the spec does not define a validator's output interface at all (the
result protocol lives only in the conformance README). Either require
the result protocol in the spec or make flatten/hash a separate
conformance class.

**A19. `file.encoding` bundles five independent requirements
(minor).** One clause name covers encoding, duplicate keys, I-JSON,
integer range and depth. Cases cite clauses, not sections (2.5); one
frozen name for five rules makes coverage claims coarse.

## Naming

**Codes (see Q7 for the main list).**

1. N1 (important). `schema.invalid` as a single catch-all. If it must
   stay, define sub-reasons in the message only and document that
   cases compare file only (12.3 already allows pointers to differ).
   Alternatively, add a small set of codes now (`schema.unknown-member`,
   `schema.invalid-id`, `schema.invalid-value`, `schema.missing-member`),
   which cannot be added later without reclassifying existing cases.
2. N2 (important). `model.dangling-reference` versus
   `*.unknown-*` and reserved `view.unknown-reference`.
3. N3 (important). Prefix semantics (stage versus subject), including
   `model.duplicate-id` (subject: the ID space) versus
   `node.duplicate-label`.
4. N4 (minor). `link.ambiguity-without-ambiguous`; `json.not-i-json`.
5. N5 (minor). Warning `link.opposing-mechanisms` has the same text as
   the `reason` value `opposing-mechanisms`, so the code reads as a
   fact rather than a lint; `link.opposing-mechanisms-unsplit` or
   `link.consider-splitting` is clearer.
6. N6 (minor). 12.7 reserves `view.partial-loop`, which is unclear;
   reserving codes before their semantics exist freezes a name for
   an undefined rule. Reserve only the namespace prefixes.
7. N7 (minor). Errors and warnings share one namespace with nothing in
   the code to mark severity (`loop.polarity-mismatch` is an error,
   `loop.polarity-unverifiable` a warning). Fine, but never let the
   same code change severity: state this in 12.8.

**Clause names.**

1. N8 (important). Inconsistent grammar: bare nouns (`node`, `link`,
   `loop`, `metadata`, `flatten`, `hash`, `storage-form`) beside
   dotted ones; plural versus singular (`loop.duplicates`,
   `include.paths`, `link.endpoints` versus `link.delay`,
   `node.label`); adjective (`loop.closed`) versus noun
   (`loop.links`). `loop` is both a clause and the prefix of five
   others; a clause is therefore a prefix of another clause, which makes
   "never reuse" harder to police.
2. N9 (important). The `element.provenance` prefix `element` is the
   only one that does not name a spec section group; `node`/`link`
   would be the guessable choice, or move to `provenance`.
3. N10 (minor). `validation.order` (12.4, "Deterministic reports")
   suggests report order, but the clause only defines ID ordering;
   `include.model` is a definition of "model", not a rule; the
   `loop.duplicates` clause carries the code `loop.duplicate-cycle`.
4. N11 (minor). 2.5 says "Clause names are a separate list from error
   codes, even where they look alike (`loop.closed` is the rule;
   `loop.not-closed` is the error for breaking it)". The near-collision
   is a trap (also `loop.elementary` versus `loop.not-elementary`; but
   `loop.duplicates` versus `loop.duplicate-cycle` breaks the pattern).
   Prefix clause names with a letter or use a different separator (for
   example `clause:loop/closed`) if the aim is to avoid confusion; at
   minimum make the clause/code pair derivable.
5. N12 (important). Granularity: `file.encoding` (A19), `validation.errors`
   (a table that grows each release yet is "never reused for a different
   rule"). Decide now how a clause may be split; as written a split
   renames.

## Top three changes I would ask for

1. **Fix the identity and hash claims (A1, Q10).** Either canonicalise
   set-like arrays and the `unknown` loop polarity before hashing, or
   rewrite 11.1/11.2 to say precisely what hashes equal, and rename
   the value "content hash". Separate the include-pin hash from model
   identity in 9.2 so the shared `sha256:` format does not suggest
   equal inputs.
2. **Reconcile the version and the "detect or not" rules with the
   error registry (A2, A3, A6, A18).** `include.version-mismatch` must
   either be reachable and tested or be moved to the reserved list;
   decide which code wins with `version.unsupported`; state that
   `2026-02-30` is valid (or add a code); make flattening/hashing a
   tested conformance class with a defined output format.
3. **Rename the unstable-by-nature names now (Q7, N1-N3, N8-N12).**
   Unify `dangling`/`unknown`, document or change the prefix meaning,
   resolve the "document member"/"root member" triplicate, shrink
   `schema.invalid` or define its scope, and set one grammar for
   clause names and their granularity. After this, tidy the
   authority order of prose, schema, suite and Lean (A4) and the loop
   multi-fault rule (A5) in the same pass.
