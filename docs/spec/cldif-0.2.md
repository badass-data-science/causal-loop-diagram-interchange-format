# CLDIF 0.2: Causal Loop Diagram Interchange Format

**Status:** working draft of version 0.2, not released. The released
version is [0.1](cldif-0.1.md). 0.2 adds view documents (Section 14)
and changes nothing in model documents. 0.x: names may be renamed
before 1.0 (D48); each rename is listed in Section 12.8, and a name is
never reused. Questions raised while drafting, and their answers, are
listed in [Appendix B](#appendix-b-open-questions).

**Version field:** `"cldif": "0.2"` (model files may also say `"0.1"`)

**License:** this specification text is licensed under
[CC BY 4.0](../../LICENSE-docs). The JSON Schema, reference validator
and conformance suite are licensed under [Apache-2.0](../../LICENSE)
(D29.1).

**Basis:** decisions D1–D63 in [design-decisions.md](../design-decisions.md).
[Appendix C](#appendix-c-traceability) maps each section to the
decisions it comes from.

---

## 1. Introduction (informative)

### 1.1 Purpose

CLDIF describes causal loop diagrams (CLDs) as signed directed graphs
in JSON, so they can be versioned, reviewed, computed on and exchanged
between tools. A CLDIF model records variables (nodes), causal links
between them with their polarity and delay, and named feedback loops,
which a validator checks against the links.

### 1.2 Scope of this release

Version 0.2 defines **model documents**, including models split
across several files with includes, and **view documents**, which
select part of a model and say how to draw it (Section 14, D26, D60).
Model documents are unchanged from 0.1. Analysis documents (v0.3) are
outlined in [Section 15](#15-later-releases-informative) but are not
part of this release.

The following are out of scope for CLDIF as a whole, not only for 0.2:

- stock-and-flow structure, equations and simulation, which belong to
  XMILE (D6); the `stock` role (Section 6.3) is a descriptive marker only;
- time-series data, including the data behind reference modes;
- fuzzy cognitive map semantics (numeric weights, activation dynamics);
- aligning variables across models beyond the `uri` and `sameAs` fields
  (Section 4);
- a general-purpose styling language.

### 1.3 What validation means, and what it does not

A model that passes validation is **internally consistent**: its files
are well formed, its references resolve, and its named loops are
elementary cycles of the model's links whose asserted polarity matches the polarity of their
links.

Validation says **nothing** about whether a link exists in the real
system, whether its polarity is correct, or whether the model is a good
explanation of anything. Tools that report validation results are
asked to say so where users will see it (Section 13.3).

## 2. Conventions and normative status

### 2.1 Normative texts

1. The **JSON Schema** for CLDIF 0.2 defines the syntax of a single
   file, model or view. It uses JSON Schema draft 2020-12 (D29.5). Its
   `$id`, and the address it will be published at, is
   `https://w3id.org/cldif/schema/0.2` (D59), from the release of
   0.2; until then it is a draft in the repository. Model files that
   declare `"0.1"` are checked with the 0.1 schema,
   `https://w3id.org/cldif/schema/0.1` (Section 3.3).
2. **This prose specification** defines the meaning of documents, and
   every rule checked outside the JSON Schema: rules that relate
   elements to each other or span files, and the single-object rules
   that D30 keeps out of the schema so that they report their own
   codes.
3. A **Lean formalization** of this specification is planned. It is a
   verified companion to the prose and is not normative. If the Lean
   formalization and this prose disagree, that is a defect to be
   resolved; until it is, the conformance suite settles what
   implementations must do, and the fix may change the prose, the Lean,
   or both. Ambiguities the formalization exposes are fixed in this
   text (D27).
4. If this prose and the JSON Schema disagree (for example, if the
   schema accepts a value the prose forbids), the prose takes
   precedence. The disagreement is a defect in the schema, and the
   conformance suite settles what implementations must do until it is
   fixed (D32.1).
5. The order of authority is therefore: this prose; then, where the
   prose is unclear, the conformance suite, until the prose is fixed;
   then the JSON Schema. A conformance case that contradicts clear
   prose is a defect in the suite, not a rule (D58).

### 2.2 Requirement keywords

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD,
SHOULD NOT, RECOMMENDED, NOT RECOMMENDED, MAY and OPTIONAL are to be
interpreted as described in BCP 14 (RFC 2119, RFC 8174) when, and only
when, they appear in all capitals.

Sections and paragraphs marked *(informative)* contain no
requirements. Examples are informative.

### 2.3 Terms

- **File:** one JSON document read as CLDIF, whether or not it is
  valid.
- **Root file:** the file a validator is run on: a model's root file,
  or a view file (Section 14).
- **Model file:** a file without a `kind` member. **View file:** a
  file with `"kind": "view"` (Section 14.1).
- **Fragment:** any file reached from the root by includes.
- **Resolved model:** the root file together with every file it
  includes, transitively, merged as in Section 9.
- **Flattened model:** the resolved model written as a single file
  (Section 11.1).
- **Element:** a node, link or named loop.
- **Collection:** one of the members `nodes`, `links` and `loops`,
  which hold the elements of a file.
- **Definite sign:** a link polarity of `"+"` or `"-"`. A definite
  loop polarity is reinforcing or balancing.
- **Stage:** one of the four steps of validation, `parse`, `schema`,
  `include` and `model` (Section 12.1).
- **Finding:** an error or a warning reported by a validator.
- **Error:** a finding that makes a model invalid (Section 12.2).
- **Warning:** a finding that is reported but never affects validity.
- **Validator:** software that checks files and models against this
  specification and reports errors and warnings.
- **Tool:** any software that reads or writes CLDIF documents.
- **Selection, ghost node, drawn link:** see Sections 14.4 and 14.5.

### 2.4 Notation

JSON is as defined in RFC 8259. JSON Pointers are as defined in
RFC 6901. "Code point" means a Unicode scalar value. String comparisons
in this specification are exact comparisons of code point sequences,
with no normalization or case folding, unless stated otherwise.

**Patterns.** Every regular expression in this specification and in
the CLDIF JSON Schema is an ECMA-262 regular expression, as JSON Schema
2020-12 specifies, and a value conforms only if the pattern matches the
**whole** value: `$` matches only at the very end (D39). Implementations
whose regular-expression engine differs MUST give the same results. In
particular, Python's `$` also matches just before a final newline, so
`"abc\n"` would wrongly pass `^[a-z]+$` under `re.search`; a Python
implementation should test with `re.fullmatch` or an equivalent. The
patterns use only explicit character ranges, never `\d`, `\s` or `\w`,
whose meaning differs between engines.

### 2.5 Clause names

Each section from Section 3 on that states requirements carries a
**clause name**, shown under its heading as *Clause:* followed by the
name, such as `loop.closed`. Conformance cases and other documents cite
clauses by these names, not by section numbers, which may change (D35).

A clause name is one or more lowercase ASCII segments separated by dots,
each using letters, digits and `-`. A clause name is never reused for a
different rule; a clause that is removed keeps its name retired. Before
1.0 a release may rename or remove a clause name; from 1.0 on, clause
names are never renamed (D48). Section 12.8 says how renames are
listed. Clause names are a separate list from
error codes, even where they look alike (`loop.closed` is the rule;
`loop.not-closed` is the error for breaking it).

## 3. Files

### 3.1 Encoding and parsing

*Clause:* `file.encoding`

1. A file MUST be UTF-8 encoded, without a byte-order mark, and MUST be
   well-formed JSON. Otherwise a validator MUST report
   `json.parse-error`.
2. A JSON object in a file MUST NOT contain the same key twice. A validator
   MUST detect duplicate keys while parsing, and report
   `json.duplicate-key`, even where the JSON parser it uses would
   otherwise keep one of the values silently (D3, D14).
3. A file MUST be I-JSON (RFC 7493), so that every model can be
   canonicalized and hashed with RFC 8785 (Section 11.2), which requires
   it (D34). In particular:
   - a string MUST NOT contain an unpaired surrogate, written as an escape
     such as `"\ud800"`;
   - every number, rounded to the nearest IEEE 754 double-precision
     value, MUST give a finite value. So `0.1` is allowed (it rounds
     to a nearby double), but `1e400` is an error (it rounds to
     infinity). Numbers too small for a double, such as `1e-400`,
     round to zero and are allowed.

   A file that is well-formed JSON but breaks either rule is reported
   as `json.not-i-json`.
4. Integers in extension data SHOULD lie between −(2⁵³ − 1) and
   2⁵³ − 1. Larger integers are rounded to the nearest double when a
   model is hashed, so two different values can hash the same. Values
   that need more precision SHOULD be written as strings.
5. A file MUST NOT nest arrays and objects more than 64 levels deep,
   counting the file's top-level value as level 1. So `{}` has depth
   1 and `{"a": [{}]}` has depth 3. A validator MUST accept files up
   to that depth, and MUST report a deeper file as `json.too-deep`
   (D45). Depth can be measured on the text, before or while parsing;
   brackets inside strings do not count.
   A file that is too deep and also breaks another rule of this
   section MAY be reported with either code.

*Note (informative):* RFC 8259 lets a parser ignore a byte-order
mark. CLDIF does not, so that every file has one byte form to hash and
compare (item 1).

*Note (informative):* the core needs at most 5 levels (file, `links`,
a link, `ambiguity`, `dependsOn`); the rest of the limit is for
extension data. Without a limit, parsers disagree: some stop at a few
hundred levels and recursive ones run out of stack.

### 3.2 Names and media type

*Clause:* `file.naming`

- Model files SHOULD use the extension `.cldif.json`, and view files
  `.cldif-view.json` (Section 14.1).
- The intended media type is `application/vnd.cldif+json`. It is not
  yet registered (D28).

### 3.3 Version field

*Clause:* `file.version`

Every file, root or fragment, MUST have a top-level `cldif` member
whose value is the specification version as a string of the form
`MAJOR.MINOR`. For this specification it is `"0.2"`. A model file MAY
instead declare `"0.1"`: model documents did not change in 0.2, and a
0.2 validator checks such a file with the 0.1 JSON Schema (D60.12).
A view file MUST declare `"0.2"` (Section 14.1).

A validator chooses the JSON Schema to apply from this field, so that
fields added in later minor versions do not make older documents
invalid (D18.2).

Before choosing a schema, a validator checks that the file is a JSON
object and that its `cldif` member is present and is a string matching
the version pattern of Section 3.8, such as `"0.1"` (D40). If not, it
reports `schema.invalid`, with the pointer `/cldif`, or with the empty
pointer `""` (the whole file) if the file is not an object, and does
not check that file further.

If a file's `cldif` value names a version the validator does not support
(for example `"0.3"` read by a validator that supports only 0.1 and
0.2), the
validator MUST report `version.unsupported`, with the pointer `/cldif`,
and MUST NOT check that file further (D32.2, D41). This check is made
before any schema is applied.

### 3.4 Top-level members

*Clause:* `file.members`

A model file is a JSON object. Its members are (D29.10); the members
of a view file are in Section 14.2:

| Member | Required | Value | Section |
|---|---|---|---|
| `cldif` | yes | version string | 3.3 |
| `uri` | no; root only | absolute URI of the model | 4.2 |
| `metadata` | no; root only | object | 5 |
| `includes` | no | array of include entries | 9 |
| `nodes` | no | object keyed by node ID | 6 |
| `links` | no | object keyed by link ID | 7 |
| `loops` | no | object keyed by loop ID | 8 |
| `extensions` | no; root only | extensions object | 10 |

These root-only members, called **document members**, MUST NOT
appear in a fragment with a non-empty value (Sections 3.9 and 9.7).

A model with no elements is valid. The smallest valid model is
`{"cldif": "0.1"}` (D32.3).

### 3.5 The core is closed

*Clause:* `file.closed-core`

Every object defined by this specification (the file itself, nodes,
links, loops and every nested object) MUST NOT contain members other
than those this specification defines for it. Data that has no core
field goes in an `extensions` object (Section 10). An unknown member is
reported as `schema.invalid` (D18.2).

### 3.6 Numbers

*Clause:* `file.numbers`

No core field of a model file holds a number. A view file has three
kinds: a style's `curvature` (Section 14.8) and a position's `x` and
`y` (Section 14.9), each an integer or a fraction; Section 3.1 makes
every number finite. Elsewhere, numbers appear only inside
`extensions` (D23, D24.2).

### 3.7 Free text

*Clause:* `file.free-text`

Free-text fields (`description`, `mechanism`, `note`, `timeScale` and
similar) have no maximum length (D32.8).

### 3.8 Patterns for URIs, dates and include paths

*Clause:* `file.string-patterns`

In JSON Schema draft 2020-12 the `format` keyword is only an annotation
by default, so validators differ in whether they enforce it. The CLDIF
JSON Schema therefore MUST NOT rely on `format` for any rule. It writes
these rules as patterns (Section 2.4), which every validator enforces
(D38, D39).

**Absolute URI without fragment**, for `uri` (4.2): printable ASCII
only, no `#`.

```
^[A-Za-z][A-Za-z0-9+.-]*:[!-"$-~]*$
```

**Absolute URI**, for `sameAs` (4.3): printable ASCII only.

```
^[A-Za-z][A-Za-z0-9+.-]*:[!-~]*$
```

**Date**, for `created` and `modified` (5) and `addedOn` (7.9):

```
^[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$
```

**Include path**, for the `path` of an include entry (9.2): one or more
non-empty segments separated by single `/` characters, so no leading
or trailing `/` and no `//`; not starting with a URI scheme or drive
letter followed by `:` (such as `https:` or `C:`); and containing no
`\` and no control characters (Unicode category Cc: U+0000–U+001F
and U+007F–U+009F), so the separator is always `/` (D39, D40, D52).

```
^(?![A-Za-z][A-Za-z0-9+.-]*:)[^\u0000-\u001F\u007F-\u009F\\/]+(/[^\u0000-\u001F\u007F-\u009F\\/]+)*$
```

**Include hash**, for the `hash` of an include entry (9.2):

```
^sha256:[0-9a-f]{64}$
```

**Spec version**, for `cldif` (3.3): `MAJOR.MINOR`, each a decimal
number with no leading zeros, so each version has exactly one spelling
and comparing versions as text or as numbers gives the same answer
(D41). Whether a validator supports the version is a separate check
(Section 3.3).

```
^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$
```

The include-path rule also rejects a relative path whose first segment
looks like a scheme, such as `notes:v2.cldif.json`; such file names
cannot be included.

A value that does not match its pattern is reported as
`schema.invalid`.

The URI and date patterns check the shape of a value, not every rule
of RFC 3986 or RFC 3339. In this version the pattern is the whole
rule: a value that matches it, such as the date `2026-02-30`, is valid
and conforming (D58). A later version may add stricter checks, under
codes of their own.

### 3.9 Empty values

*Clause:* `file.empty-values`

An optional core member whose value is an empty array or an empty
object is treated exactly as if it were absent, by validation and by
flattening alike (D40). This applies only when the member takes a
value of that type: `"nodes": []`, `"description": []` and
`"delay": {}` are `schema.invalid`, as any value of the wrong type is. For example, `"dependsOn": []` is allowed
whatever the ambiguity's reason, `"metadata": {}` in a fragment is not
an error, and `"delayDetail": {}` on a link without a delay is not an
error. The JSON Schema MUST accept an empty array or object for every
optional member, even where a non-empty value has required members.

The rule does not apply to required members (a loop's empty `links`
is still `loop.empty`, Section 8.1), to empty strings, or to anything
inside the value under an extension namespace.

## 4. Identity

### 4.1 Local IDs

*Clause:* `id.local`

The keys of `nodes`, `links` and `loops` are **local IDs**. A local ID
(D22.1):

- starts with an ASCII letter (`A`–`Z`, `a`–`z`);
- continues with ASCII letters, digits (`0`–`9`), `.`, `_` or `-`;
- is 1 to 128 characters long;
- is case-sensitive and compared exactly.

That is, it matches `^[A-Za-z][A-Za-z0-9._-]{0,127}$`. Colons are not
allowed. A key that does not match is reported as `schema.invalid`.

Labels (Section 6.1), not IDs, carry human-readable text in any
script.

Nodes, links and loops share **one** ID space: a node, a link and a
loop cannot have the same ID (D32.4). Each local ID MUST be defined
exactly once across the resolved model, in exactly one collection of
exactly one file (Section 9.5). A second definition, in the same
collection of another file or in another collection of any file, is
reported as `model.duplicate-id`. (The same key twice in one
collection of one file is a repeated JSON key, reported earlier as
`json.duplicate-key`.)

### 4.2 Model URI

*Clause:* `id.model-uri`

The root file MAY declare a `uri` naming the model. Its value MUST be an
absolute URI with no fragment, in the shape of the `absolute-URI`
production of RFC 3986 (D32.5); in this version that shape is the
pattern of Section 3.8, which is the whole rule (D58). When
the model declares one, the global identity of an element is the model
URI, then `#`, then the element's local ID (D22.2). A fragment MUST NOT
declare a `uri` (Section 9.7).

### 4.3 `sameAs`

*Clause:* `id.same-as`

A node MAY carry `sameAs`, an array of unique absolute URIs that name
the same variable elsewhere, such as in another model or a knowledge
base (D22.3); the schema checks their shape as in Section 3.8.
Validators MUST NOT fetch these URIs; other tools MAY open one when
their user asks (D58). This specification gives `sameAs`
no further meaning in this version.

### 4.4 ID prefixes (informative)

Because IDs share one space across all files of a model, teams editing
different files are encouraged to prefix their IDs with a short module
name and a dot, such as `market.price` (D13.4). A later version may add
real module namespaces in a way that stays compatible with this
convention.

## 5. Metadata

*Clause:* `metadata`

The root file's `metadata` object describes the model as a whole
(D13.7, D11, D32.6). A fragment MUST NOT have one (Section 9.7). All
members are optional:

| Member | Value |
|---|---|
| `title` | non-empty string |
| `description` | string |
| `version` | string: the model's own version, unrelated to `cldif` |
| `authors` | array of strings: names, roles or pseudonyms |
| `created` | date, as an RFC 3339 `full-date` |
| `modified` | date, as an RFC 3339 `full-date` |
| `license` | string: an SPDX license expression |
| `language` | string: a BCP 47 language tag, such as `en` or `pt-BR` |

Dates are checked as in Section 3.8. Validators are not required to
check that `license` is a valid SPDX expression. Later minor versions
may add members.

`language` names the language of the model's labels and descriptions
(D53). The schema checks only its general shape, with this pattern:
subtags of one to eight ASCII letters or digits separated by `-`, the
first made of letters. Every well-formed BCP 47 tag has this shape.
Validators are not required to check a tag against the language subtag
registry. Tags are compared without regard to case (RFC 5646, section
2.1.1). Labels in several languages are deferred (Section 15).

```
^[A-Za-z]{1,8}(-[A-Za-z0-9]{1,8})*$
```

## 6. Nodes

*Clause:* `node`

`nodes` is an object whose keys are node IDs and whose values are node
objects (D3). A node object has these members:

| Member | Required | Value | Section |
|---|---|---|---|
| `label` | yes | string | 6.1 |
| `description` | no | string | 6.2 |
| `roles` | no | array of role names | 6.3 |
| `tags` | no | array of strings | 6.4 |
| `sameAs` | no | array of absolute URIs | 4.3 |
| `provenance` | no | provenance object | 7.9 |
| `extensions` | no | extensions object | 10 |

### 6.1 Label

*Clause:* `node.label`

Every node MUST have a `label` (D29.7), which MUST be a non-empty
string (D32.8). Labels may contain any Unicode text. Labels are not
identifiers: two nodes MAY have the same label, but a validator MUST
then report the warning `node.duplicate-label` for every node whose
label equals the label of a node with a smaller ID (Section 12.4).
Labels are compared exactly (Section 2.4).

*Note (informative):* polarity (Section 7.3) speaks of an increase in
a variable, so a label works best when it names a quantity that can
go up or down, such as "Trust in the clinic" rather than "Trusting
the clinic". Labels may span several lines.

### 6.2 Description

*Clause:* `node.description`

`description` is free text describing the variable (D23).

### 6.3 Roles

*Clause:* `node.roles`

`roles` is an array of unique strings, each a role name. A node MAY
have several roles (D20). Core roles:

| Role | Meaning |
|---|---|
| `stock` | The variable is an accumulation: it changes only through what flows into and out of it. Whether to mark less visible accumulations, such as perceptions, is the modeler's choice. |
| `exogenous` | The model gives the variable no causes: it is in the diagram, but the modelers chose not to model what drives it. |
| `goal` | The variable that holds a desired state, such as "desired inventory", toward which corrective action steers another variable. Not the steered variable, and not the gap between the two. |
| `policy` | A quantity that a decision-maker sets or can set. It may be endogenous (a decision rule) or exogenous (a lever); a lever set from outside the model also takes `exogenous`. |

Further roles come from extension namespaces and are written as a
namespace (Section 10.2), a colon, and a name, such as
`org.example:symptom` (D20.3). The name follows the grammar of local
IDs (Section 4.1). The namespace MUST NOT be `cldif` or start with
`cldif.`, which are reserved here as for extensions (Section 10.2); this
version defines no such roles (D33). So an extension role matches

```
^[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*)+:[A-Za-z][A-Za-z0-9._-]{0,127}$
```

and does not start with `cldif.`. The namespace of an extension role
need not appear as a key of any `extensions` object; the two are
unrelated.

The JSON Schema accepts any string as a role; the validator checks
role names in the model stage (D30, D37). A value that is neither a
core role nor a permitted extension role, including a misspelled core
role such as `"exogenus"` or a reserved one such as
`"cldif.fcm:weighted"`, is reported as `node.invalid-role`, with a
pointer to the array item (for example `/nodes/price/roles/0`). A
repeated role in one array is a schema failure (`schema.invalid`).

Roles are **descriptive**. Tools MUST NOT infer or change the
polarity of any link from roles (Section 7.3). Adding or removing a
valid role never makes a model valid or invalid (D20.4); only a role
name that is not valid is an error. One role causes a warning, which a
validator MUST report:

- `node.exogenous-has-inputs`: a node with the role `exogenous` is the
  target of at least one link, including a self-loop (D32.7). Declaring
  `exogenous` records a boundary decision; an incoming link contradicts
  it.

Roles that a node plays within a particular archetype (such as
"symptomatic fix") are not node roles; they belong in analysis
documents (D20.5, D25).

*Note (informative):* analysis documents come in a later version
(Section 15). Until then, archetype roles can be written as extension
roles, such as `org.example.archetype:symptomatic-fix`; a later
version will say how to move them into analysis documents (D58).

### 6.4 Tags

*Clause:* `node.tags`

`tags` is an array of unique tags, used by views to select elements
(D21, D23). Each tag follows the grammar of local IDs (Section 4.1).
Tags have no meaning in the model, and tags are not IDs: a tag may
equal an element's ID (D32.8).

## 7. Links

*Clause:* `link`

`links` is an object whose keys are link IDs and whose values are link
objects (D3). A link object has these members:

| Member | Required | Value | Section |
|---|---|---|---|
| `source` | yes | node ID | 7.1 |
| `target` | yes | node ID | 7.1 |
| `polarity` | yes | `"+"`, `"-"`, `"unknown"` or `"ambiguous"` | 7.3–7.4 |
| `ambiguity` | no | ambiguity object | 7.5 |
| `delay` | no | boolean, default `false` | 7.6 |
| `delayDetail` | no | delay detail object | 7.6 |
| `mechanism` | no | string | 7.7 |
| `confidence` | no | `"low"`, `"medium"` or `"high"` | 7.7 |
| `strength` | no | `"weak"`, `"moderate"` or `"strong"` | 7.7 |
| `evidence` | no | array of evidence objects | 7.8 |
| `provenance` | no | provenance object | 7.9 |
| `tags` | no | array of strings | 6.4 |
| `moderatedBy` | no | array of unique node IDs | 7.10 |
| `extensions` | no | extensions object | 10 |

### 7.1 Source and target

*Clause:* `link.endpoints`

A link is a direct causal influence of its `source` node on its
`target` node through one mechanism. "Direct" is relative to the
model's own nodes: inserting a node between them replaces the link
with two. Both MUST be IDs of nodes in the resolved model, which
may be defined in a different file from the link (D13.5). A reference
that does not resolve is reported as `link.unknown-endpoint`, with a
pointer to the `source` or `target` member.

### 7.2 Self-loops and parallel links

*Clause:* `link.self-and-parallel`

A link MAY have the same source and target (a self-loop). Two or more
links MAY join the same source to the same target, for example to
record different mechanisms; each is a separate link with its own ID
and its own polarity (D8). Parallel links of opposite sign do not
contradict each other, since each gives the effect through its own
mechanism (Section 7.3).

### 7.3 Meaning of polarity

*Clause:* `link.polarity-meaning`

Polarity is part of the model, not of any drawing of it. A view may
choose how to show polarity, but never whether a link has it (D1).

A link's polarity is the effect of its source on its target through
the link's own mechanism, with the target's other inputs held fixed,
including any parallel links (D49). "All else equal" below means
exactly this.

A link X → Y is **positive** (`"+"`) if, all else equal, an increase in
X causes Y to be higher than it would otherwise have been, and a
decrease in X causes Y to be lower than it would otherwise have been.

A link X → Y is **negative** (`"-"`) if, all else equal, an increase in
X causes Y to be lower than it would otherwise have been, and a
decrease in X causes Y to be higher than it would otherwise have been.

So:

1. This specification defines no net effect of one node on another.
   Parallel links of opposite sign, such as a price that raises revenue
   per unit and lowers units sold, state two effects, not a
   contradiction.
2. A link whose target responds in one direction only (a ratchet, such
   as prices that follow costs up but not down) takes the sign of the
   response it has. The asymmetry is described in `mechanism`.
3. An effect that reverses over time ("worse before better") is
   recorded as parallel links, each with its own sign and its own
   delay (Section 7.6).
4. A missing link claims nothing. A model states the influences it
   contains; it does not state that no others exist.

This one definition applies to every link, including links into
accumulating variables, and polarity therefore never depends on node
roles (D19). For example (informative), an increase in an inflow
raises a stock above the path it would otherwise have followed, even
while the stock is falling.

*Source (informative):* this definition is written for CLDIF; it is not
a quotation. Its counterfactual reading follows Sterman (2001,
pp. 18–19), who explains a positive link as one where an increase in
the cause makes the effect "rise above the number that would have
occurred without the increase", and a decrease makes it "fall below
what it would have been".

### 7.4 Polarity values

*Clause:* `link.polarity-values`

Every link MUST state its polarity (D29.2). The four values, each with
exactly one spelling in documents (D7, D19), are:

| Value | Meaning |
|---|---|
| `"+"` | positive, as defined in 7.3 |
| `"-"` | negative, as defined in 7.3 (ASCII hyphen-minus, U+002D) |
| `"unknown"` | the polarity has not yet been determined |
| `"ambiguous"` | no single sign applies to the link |

Unknown polarity is a deliberate statement and MUST be written as
`"unknown"`; there is no default. Authoring tools MAY accept other
spellings from users (such as `"−"` or `"?"`) but MUST write these four.

*Note (informative):* a sign that stakeholders dispute, each group sure
of its own, is neither unknown nor ambiguous in the sense above. Until
variants exist (Section 15), it can be recorded as `"unknown"` with
`provenance.status: "disputed"` (Section 7.9), or as parallel links,
one per position, each marked `"disputed"` and tagged with who holds
it (D55). In the second form, tools that derive loops treat both links
as present.

### 7.5 Typed ambiguity

*Clause:* `link.ambiguity`

A link whose polarity is `"ambiguous"` MAY carry an `ambiguity` object
with these members (D19):

| Member | Required | Value |
|---|---|---|
| `reason` | yes | `"regime-dependent"`, `"opposing-mechanisms"` or `"interaction"` |
| `dependsOn` | no; only with `interaction` | array of unique node IDs |
| `note` | no | string |

- `regime-dependent`: the sign depends on the level of the link's own
  source or target, as in an inverted U (D50).
- `opposing-mechanisms`: several mechanisms push the target in
  opposite directions.
- `interaction`: the sign depends on the level of another variable,
  named in `dependsOn` (D50).

An effect whose sign is known but whose size depends on another
variable is not ambiguous: it keeps its sign and names the variable in
`moderatedBy` (Section 7.10).

Rules:

1. A link that has an `ambiguity` object but whose polarity is not
   `"ambiguous"` is reported as `link.ambiguity-without-ambiguous`.
2. `dependsOn` is allowed only when `reason` is `"interaction"`
   (D32.9). Otherwise `link.depends-on-without-interaction` is
   reported, with a pointer to the `dependsOn` member.
3. Every ID in `dependsOn` MUST name a node in the resolved model;
   otherwise `link.depends-on-unknown-node` is reported, with a pointer
   to the offending array item.
4. For a link with reason `opposing-mechanisms`, a validator MUST
   report the warning `link.opposing-mechanisms-unsplit`. Where the
   mechanisms are known, it is RECOMMENDED to replace the link with
   parallel links (Section 7.2), one per mechanism, each with a
   definite sign.

*Note (informative):* an empty `ambiguity` object counts as absent
(Section 3.9), so `"ambiguity": {}` on a link with a definite sign is
not reported. A reason of `interaction` does not require `dependsOn`:
the variable can be unnamed.

### 7.6 Delay

*Clause:* `link.delay`

`delay` states whether the causal effect takes significant time
compared with the time horizon of the problem the model addresses
(D57). It is optional and defaults to `false` (D29.8). Like polarity, delay is part of the model
(D1).

A link MAY carry `delayDetail`, an object with:

| Member | Required | Value |
|---|---|---|
| `magnitude` | yes | `"short"`, `"medium"` or `"long"` |
| `timeScale` | no | free text, such as `"2–5 years"` |

`magnitude` is judged against the same time horizon (D57).

A link that has `delayDetail` but whose `delay` is not `true`
(including when `delay` is absent) is reported as
`link.delay-detail-without-delay` (D23).

### 7.7 Mechanism, confidence and strength

*Clause:* `link.annotations`

- `mechanism`: free text explaining why the source affects the target.
- `confidence`: how confident whoever recorded the link is that it
  exists at all: the person in `provenance.addedBy` if given, otherwise
  the model's authors. It is not confidence in the sign.
- `strength`: the size of the effect compared with the other links in
  the model, not its sign, which is always given by `polarity`.

These fields use ordinal scales, not numbers (D23). They never affect
validity or loop polarity.

### 7.8 Evidence

*Clause:* `link.evidence`

`evidence` is an array of objects with:

| Member | Required | Value |
|---|---|---|
| `type` | yes | `"citation"`, `"data"`, `"expert"`, `"interview"` or `"other"` |
| `ref` | no | string: a citation, identifier or URL |
| `note` | no | string |

Validators MUST NOT fetch evidence references (D23); other tools MAY
open one when their user asks (D58).

### 7.9 Provenance

*Clause:* `element.provenance`

Nodes and links MAY carry `provenance`, an object with:

| Member | Required | Value |
|---|---|---|
| `addedBy` | no | string: a person, role or pseudonym |
| `addedOn` | no | date, as an RFC 3339 `full-date` (`YYYY-MM-DD`) |
| `reviewedBy` | no | string: a person, role or pseudonym |
| `status` | no | `"draft"`, `"reviewed"` or `"disputed"` |

`"draft"` means recorded but not yet checked; `"reviewed"` means
checked by someone, named in `reviewedBy` if given; `"disputed"` means
that some of the people involved reject the element, or, for a link,
its sign (Section 7.4). The description or evidence can say which.

Provenance may contain personal data. `addedBy` MAY be a role or a
pseudonym rather than a name. Tools that publish models SHOULD offer to
remove provenance before sharing (D23).

A date without a time is used deliberately, since it records less
personal data (D32.10). Dates are checked as in Section 3.8.

### 7.10 Moderators

*Clause:* `link.moderated-by`

A link MAY carry `moderatedBy`, an array of unique node IDs naming the
variables whose level changes the size of the link's effect, whatever
its polarity (D50). For example, training raises productivity, more so
for experienced staff: a `"+"` link from training to productivity with
`"moderatedBy": ["experience"]`.

Every ID in `moderatedBy` MUST name a node in the resolved model;
otherwise `link.moderated-by-unknown-node` is reported, with a pointer
to the offending array item. `moderatedBy` never affects polarity,
loop polarity or validity otherwise.

## 8. Named loops

*Clause:* `loop`

Only **named** loops are stored in a model. All other loops are derived
from the links when needed, because the number of loops can grow
exponentially with the size of a model (D5, D9).

`loops` is an object whose keys are loop IDs and whose values are loop
objects with these members:

| Member | Required | Value | Section |
|---|---|---|---|
| `links` | yes | array of link IDs | 8.1 |
| `label` | no | non-empty string, such as `"Growth"` | — |
| `description` | no | string | — |
| `polarity` | no | `"reinforcing"`, `"balancing"`, `"unknown"` or `"ambiguous"` | 8.5 |
| `extensions` | no | extensions object | 10 |

Loop IDs such as `R1` and `B2` are conventional; `label` gives the
loop's name in words (D32.11). Neither affects validation.

The checks in Sections 8.1 to 8.3 are applied in that order. A loop
that fails one of them is not checked further: it gets no later check
of Sections 8.1 to 8.5. Within Section 8.1 item 2, every link ID that
does not name a link is reported, each at its own array item. They run on the resolved model, so a
loop may use links defined in several files (D13.5).

### 8.1 A loop lists links

*Clause:* `loop.links`

`links` lists the loop's links in order (D10). Let the list be
l₁, l₂, …, lₙ.

1. If n = 0, report `loop.empty`.
2. Every lᵢ MUST be the ID of a link in the resolved model; otherwise
   report `loop.unknown-link`, with a pointer to the array item. This
   includes the ID of a node or a loop, since IDs share one space
   (Section 4.1).

The order in which the links are written is kept as written. Where a
loop starts can matter for how it is explained, so tools MUST NOT
reorder it, which includes starting it from another link (D16).

*Note (informative):* inserting a node on a link of a named loop, the
most common edit to a causal loop diagram, breaks the loop until its
list is updated: deleting the old link gives `loop.unknown-link`, and
changing its target gives `loop.not-closed` (Section 8.2). The loop
keeps its ID through the repair, so names such as "R1" survive. Tools
that make such edits update the loop for the user (Section 13.3, D55).

### 8.2 A loop is closed

*Clause:* `loop.closed`

The links MUST join end to end into a closed cycle: for each i from 1
to n − 1, the target of lᵢ is the source of lᵢ₊₁, and the target of lₙ
is the source of l₁. Otherwise report `loop.not-closed`.

A single self-loop link is a closed loop with n = 1.

### 8.3 A loop is elementary

*Clause:* `loop.elementary`

A named loop MUST be an elementary cycle: it visits no node twice,
except that it ends where it starts (D16). Given that the loop is
closed, this holds exactly when the sources of l₁, …, lₙ are pairwise
distinct. Otherwise report `loop.not-elementary`. It follows that no
link appears twice in an elementary loop.

Two loops through the same nodes over different parallel links are
different loops, because a loop is identified by its links, not its
nodes.

*Note (informative):* some archetypes, such as Escalation, are
explained by a "figure-eight" dynamic: a closed path that passes
through a shared variable twice, once around each of two loops.
Naming that path as one loop gives `loop.not-elementary`, because it
is a closed walk, not a cycle. Name the elementary loops instead, and
describe the combined dynamic in their `description` or in
`metadata.description`. Its polarity follows from theirs: it is
reinforcing when the two loops have the same polarity, and balancing
when they differ, so Escalation's two balancing loops make a
reinforcing whole. Composite structures such as this are left to
analysis documents (Section 15, D25).

### 8.4 Duplicate named cycles

*Clause:* `loop.duplicates`

Among named loops that passed Sections 8.1–8.3, two describe the
same cycle when they list the same set of links. For elementary loops
this is the same as one list being a rotation of the other. A
validator MUST report the warning `loop.duplicate-cycle` for each loop
after the first (in order of loop ID, Section 12.4) that describes the
same cycle as an earlier one, so each loop is warned about at most
once (D36). It is not an error (D16).

### 8.5 Loop polarity

*Clause:* `loop.polarity`

The **derived polarity** of a named loop that passed Sections 8.1–8.3
is computed from the polarity of its links, in this order (D17):

1. if any of its links is `"unknown"`, the loop is **unknown**;
2. otherwise, if any of its links is `"ambiguous"`, the loop is
   **ambiguous**;
3. otherwise, every link is `"+"` or `"-"`, and the loop is
   **reinforcing** if the number of `"-"` links is even (the product of
   the signs is positive) and **balancing** if it is odd.

Unknown takes precedence over ambiguous because an unknown link might
turn out to be positive, negative or ambiguous.

The derived polarity does not depend on which link the list starts
from.

A named loop MAY **assert** a polarity in its `polarity` member. A
validator MUST compare it with the derived polarity and report the
result in this table:

| Asserted | Derived | Result |
|---|---|---|
| `"reinforcing"` | balancing | error `loop.polarity-mismatch` |
| `"balancing"` | reinforcing | error `loop.polarity-mismatch` |
| `"reinforcing"` or `"balancing"` | unknown or ambiguous | warning `loop.polarity-unverifiable` |
| `"reinforcing"` or `"balancing"` | the same as asserted | no finding |
| `"ambiguous"` | reinforcing or balancing | error `loop.polarity-mismatch` |
| `"ambiguous"` | unknown | warning `loop.polarity-unverifiable` |
| `"ambiguous"` | ambiguous | no finding |
| `"unknown"`, or no `polarity` | anything | no check |

A loop's links fully determine its derived polarity, so asserting
`"ambiguous"` for a loop whose links all have definite signs is a
contradiction inside the model (D32.12).

*Note (informative):* a loop through an ambiguous link often has the
asserted polarity of the regime its authors describe. The warning,
rather than an error, leaves room for that reading. An asserted
`"unknown"` is not checked because it claims nothing to check.

## 9. Includes and the resolved model

A model can be split across several files (D2). This section defines
how the files combine (D13).

### 9.1 The resolved model

*Clause:* `include.model`

A model is a root file together with every file it includes,
transitively. Every file uses the same JSON Schema. A validator is run
on a root file, or on a view file, which names a model's root file
(Section 14.3).

### 9.2 Include entries

*Clause:* `include.entries`

`includes` is an array of include entries. Each entry is an object
with these members (D32.13):

| Member | Required | Value |
|---|---|---|
| `path` | yes | relative path of the included file (Section 9.3) |
| `hash` | no | `sha256:` followed by 64 lowercase hexadecimal digits |

For example:
`{ "path": "shared/nodes.cldif.json", "hash": "sha256:3a7b…" }`.
The `hash` is written in the same format as model identity (Section
11.2), with the algorithm named in the value so that later versions
can add others. The inputs differ: a pin hashes one file's canonical
form (Section 9.4), and identity hashes the flattened model, so the
two values differ even for a model made of one file.

### 9.3 Paths

*Clause:* `include.paths`

1. An include path is a relative path, with segments separated by `/`.
   It is resolved against the directory of the file that contains it.
2. Absolute paths and URLs are not allowed (D13.2). The JSON Schema
   rejects them with the include-path pattern of Section 3.8, and they
   are reported as `schema.invalid`.
3. The **root directory** is the directory that contains the root
   file. A path leaves the root directory, and is reported as
   `include.outside-root`, if either:
   - while it is normalized (item 4), a `..` segment would go above the
     root directory, even if later segments come back into it. This is
     decided from the text of the path alone (D39); or
   - reaching the file on disk would pass through a symbolic link (or a
     similar redirection) to a location outside the root directory. A
     validator MUST NOT follow such a link (D39).
4. A path is **normalized** by resolving it against the including
   file's directory, removing `.` segments and resolving each `..`
   segment against the segment before it, giving a path relative to
   the root directory. A validator normalizes a path before it touches
   the file system, so segments that a `..` removes need not exist:
   `missing/../nodes.cldif.json` names `nodes.cldif.json` (D44).
   Paths are case-sensitive: every segment of the normalized path
   MUST match the name of the stored directory or file exactly,
   including case, comparing code points. A validator on a
   file system that ignores case MUST compare the path with the actual
   names and report `include.not-found` when the case differs, so that
   a model is valid or invalid regardless of the machine it is checked
   on (D40).
5. An include path that names no file is reported as
   `include.not-found`.
6. An include path that names a file the validator finds but cannot
   read, for example for lack of permission or because of an I/O
   error, is reported as `include.unreadable` (D54). So is one whose
   directories cannot be listed to check item 4.

*Note (informative):* the same accented name, such as
`modèle.cldif.json`, can be stored in composed or decomposed Unicode
form depending on the system and tool that created it, and the two
forms do not match under item 4. Models that are shared between
systems are best kept to ASCII file and directory names.

A validator checks item 3 before item 5 and never looks for a file
outside the root directory, so a path that leaves the root directory
is always `include.outside-root`, whether or not a file exists there
(D38; Section 13.2).

Errors in this section are reported in the including file, with a
pointer to the include entry (for example `/includes/0`).

### 9.4 Loading, diamonds and cycles

*Clause:* `include.loading`

1. A file reached by more than one include path (a "diamond") is
   loaded once, identified by its normalized path (D13.6).
2. If following includes from a file leads back to that file, the
   includes form a cycle. This is reported as `include.cycle`, and the
   report SHOULD name every file in the cycle. When the includes
   contain several cycles, a validator that reports every error
   reports `include.cycle` at least once, at the location below for
   one of them; which others it reports is not specified (D46).
3. If an include entry has a `hash`, the validator computes the
   SHA-256 of the included file's **canonical form** (Section 11.2:
   the file's parsed JSON value serialized as in RFC 8785), not of its
   raw bytes, so that reformatting a file does not break pins
   (D24.3). A pin covers that one file, not the files it in turn
   includes. A mismatch is reported as `include.hash-mismatch`. A pin
   is checked only when the included file passed the `parse` and
   `schema` stages (D46).

Locations (D36):

- `include.cycle` is reported in the file of the cycle whose
  normalized path sorts first by code point (Section 12.4), with a pointer to its
  include entry that leads to the next file in the cycle (for example
  `/includes/1`).
- `include.hash-mismatch` is reported in the including file, with a
  pointer to the entry's `hash` member (for example
  `/includes/0/hash`).

### 9.5 Merging

*Clause:* `include.merge`

The resolved model's `nodes`, `links` and `loops` are the **union** of
those members across all its files (D13.3).

- Each ID MUST be defined once, in one collection of one file
  (Section 4.1). A second definition is reported as
  `model.duplicate-id`, and its message SHOULD name both files. So
  that reports are deterministic, definitions are ordered first by
  the normalized path of their file, then by the name of their
  collection (`links`, `loops`, `nodes`), comparing code points
  (Section 12.4, D32.14). The error is reported at every definition
  after the first in this order. Within each
  collection, the other model-stage checks use only the first
  definition of an ID in that order; later definitions get only
  `model.duplicate-id` (D46).
- Nothing overrides anything. Because of that, the order of includes,
  and of entries within `includes`, never changes the resolved model.

### 9.6 Version agreement

*Clause:* `include.versions`

Every file declares its spec version (Section 3.3). While the version
is below 1.0, all files of one model MUST declare the same major **and
minor** version, because minor versions may break compatibility before
1.0 (D29.6, refining D13.7). From 1.0 on, they MUST share the same
major version. A file that does not agree with the root is reported as
`include.version-mismatch`, in that file, with the pointer `/cldif`
(D36).

### 9.7 Document members

*Clause:* `include.root-members`

Document members (`uri`, `metadata` and the file-level `extensions`
object, Section 3.4) are taken from the root file and MUST NOT appear
in a fragment (D13.7, D31). Each one found in a fragment is reported as
`include.document-member-in-fragment`, in the fragment, with a pointer
to the member. An empty `metadata` or `extensions` object counts as
absent (Section 3.9, D40), so it is not reported. Element-level
`extensions` are allowed in every file.

### 9.8 Where checks run

*Clause:* `include.check-scope`

On its own, a fragment only has to pass the `parse` and `schema` stages
(Section 12.1). Every rule in Sections 4.1 (uniqueness), 6, 7 and 8 that
relates elements to each other runs on the resolved model, never on a
single fragment (D13.5).

## 10. Extensions

### 10.1 The `extensions` object

*Clause:* `extension.object`

The root file, every node, every link and every named loop MAY carry
an `extensions` object (D18.1), and so may a view and each of its
style objects (Section 14.1). The keys of an `extensions` object are
namespaces (Section 10.2); each value MUST be a JSON object, whose
contents this specification does not constrain. Fragments MUST NOT
have a file-level `extensions` object (Section 9.7).

### 10.2 Namespaces

*Clause:* `extension.namespaces`

A namespace is written in reverse-domain form, such as
`org.example.risk`: two or more segments separated by `.`, each
starting with a lowercase ASCII letter followed by lowercase ASCII
letters, digits or `-` (D32.15). That is, it matches
`^[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*)+$`.

The JSON Schema accepts any key in an `extensions` object; the
validator checks namespaces in the model stage (D30). A key that is not
a valid or permitted namespace (one that is not reserved) is
reported as
`extension.invalid-namespace`, with a pointer to the key's member.

Every namespace starting `cldif.` is reserved for this specification
(D18.6, D28); `cldif` alone cannot match the grammar. A document MUST NOT use a
reserved namespace that this specification does not define. Version
0.1 defines none, so a document MUST NOT use any `cldif.*` namespace;
one that is used is reported as `extension.invalid-namespace` (D32.16). This
includes `cldif.fcm`, which is reserved for possible numeric weights for
fuzzy cognitive maps in a later version; nothing is promised there
(D23). Until then, such data goes in a namespace of its own.

*Note (informative):* a modeler who needs numeric link weights now,
for example for a fuzzy cognitive map, can put them in the link's
`extensions` under a namespace they control, such as
`{"org.example.fcm": {"weight": 0.7}}`. The core `polarity` still
gives the sign, and Section 10.3 forbids an extension to carry
polarity, so record the weight's magnitude, not a signed number. A
later version that defines `cldif.fcm` is not bound to read such
private namespaces; tools will have to map them.

### 10.3 Rules for extensions

*Clause:* `extension.rules`

1. Extensions MUST NOT change the meaning of any core field, and MUST
   NOT carry connectivity, polarity or delay. Core fields always take
   precedence over anything in an extension (D18.4, D1).
2. Tools that read and write CLDIF documents MUST preserve extensions
   they do not understand, unchanged, on read and on write (D18.3).
   "Unchanged" means an equal JSON value: the same members with equal
   values and arrays in the same order, with numbers compared after
   rounding to doubles (Section 3.1). Whitespace, number formatting
   and the order of members may change (D58).

Associating a namespace with a JSON Schema for its content (D18.5) is
deferred beyond version 0.1 (D32.17). A later minor version can add it
without making existing documents invalid.

## 11. Flattening and canonical forms

### 11.1 Flattened model

*Clause:* `flatten`

Flattening writes a resolved model as one file (D13.8). The flattened
model:

- has `cldif`, `uri`, `metadata` and the file-level `extensions` from
  the root file;
- has no `includes` member;
- has `nodes`, `links` and `loops` that are the union from Section 9.5;
- omits every optional core member whose value is its default
  (`"delay": false`), an empty object or an empty array (D32.18;
  Section 3.9). An `extensions` object that is empty is therefore
  omitted;
- sorts the items of every `roles`, `tags`, `sameAs`, `dependsOn` and
  `moderatedBy` array, comparing strings by UTF-16 code units as in
  Section 11.2 (D51). The order of these items means nothing. Other
  arrays keep their order: `authors` records credit, and a loop's
  `links` say where the loop starts;
- omits a loop's `"polarity": "unknown"`, which means the same as no
  `polarity` (Section 8.5, D51);
- otherwise keeps every element's `extensions` object, with the value
  under each namespace unchanged.

These rules mean that documents which differ only in such members or
in the order of such items, such as a link with `"delay": false` and
one with no `delay` member, or a node with `"tags": ["a", "b"]` and one
with `"tags": ["b", "a"]`, flatten and hash the same. Other differences
change the hash even where they do not change the meaning, such as the
order of `authors` and every change to `metadata`, `uri`, provenance
and extensions. Include hash pins are not affected: they are computed
over each file's own canonical form (Section 9.4). It applies only to core members: nothing inside the
value under an extension namespace is ever changed, even an empty
object or array there.

The flattened model is itself a valid single-file CLDIF document, and
it is the input to later tools, including the Lean formalization.
Flattening a model twice gives the same result, and flattening does not
depend on how the model was split into files.

### 11.2 Hash form and model identity

*Clause:* `hash`

The identity of a model version is computed from its flattened model
(D24.1):

1. serialize the flattened model with the JSON Canonicalization Scheme
   (RFC 8785);
2. compute the SHA-256 of the resulting bytes;
3. write it as `sha256:` followed by 64 lowercase hexadecimal digits.

Two models with the same flattened content have the same identity,
however they are split into files. Views and analysis documents are
hashed separately.

RFC 8785 serializes with no whitespace, sorts the members of every
object (recursively) by the UTF-16 code units of their names, keeps
the order of array items, writes strings as they are apart from the
escapes it requires, applies no Unicode normalization, and encodes
the result as UTF-8. Notes on how this applies to CLDIF (D34):

1. Every member name defined by this specification, and every ID, is
   ASCII, so for the core, UTF-16 order is the same as byte order and
   code point order. Member names inside extension values may be
   non-ASCII; for them, RFC 8785's UTF-16 order applies, which differs
   from code point order for some characters.
2. Numbers are serialized by the ECMAScript number-to-string algorithm
   that RFC 8785 cites: `1.50` becomes `1.5`, `1E3` becomes `1000`,
   `-0` becomes `0`, and integers are exact only up to 2⁵³ − 1
   (Section 3.1). Because model files hold no numbers in core fields
   (Section 3.6), this affects a model's identity only through numbers
   inside `extensions` (D24.2); a view's identity (Section 14.12) also
   depends on its `curvature` and positions.
3. RFC 8785 requires I-JSON input, which Section 3.1 already requires
   of every file.
4. The hash MUST be computed over the exact UTF-8 bytes RFC 8785
   produces, with no byte-order mark and no trailing newline.

RFC 8785 is an Informational RFC, not a Standards Track one. CLDIF
cites it as a fixed, published algorithm.

### 11.3 Storage form (lint, not validity)

*Clause:* `storage-form`

Files kept in version control SHOULD use the storage form (D24.4):
UTF-8; LF line endings; 2-space indentation; object keys sorted as in
RFC 8785; strings and numbers written as RFC 8785 writes them, so
that the storage form and the hash form differ only in whitespace
(D34); a trailing newline; no trailing whitespace. Whether a file is
in storage form never affects its validity (D24.5). The reference tool
provides `cldif fmt` and `cldif fmt --check`; continuous integration
MAY enforce the format.

## 12. Validation

### 12.1 Stages

*Clause:* `validation.stages`

Validation proceeds in four stages. Every error and warning belongs to
exactly one stage (D14, D15):

| Stage | Checks |
|---|---|
| `parse` | each file is well-formed UTF-8 JSON, without duplicate keys, I-JSON, and no deeper than 64 levels (Section 3.1) |
| `schema` | each file conforms to the JSON Schema for its declared version |
| `include` | includes resolve: paths, cycles, hash pins, version agreement, root-only members (Section 9); a view's model path (Section 14.3) |
| `model` | the resolved model satisfies the rules checked outside the schema (Sections 4.1, 6, 7, 8, 10.2); then, for a view, the view satisfies Section 14 |

Failures found by applying the JSON Schema are reported only as
`schema.invalid`. Every more specific code comes from a check the
validator makes itself, outside the JSON Schema (D30). The only such
checks in the schema stage are made before the schema is chosen
(Section 3.3): the check that a file is an object with a well-formed
`cldif` member, which reports `schema.invalid`, and
`version.unsupported`.

Each file reached by includes is parsed and checked against the schema
before its own includes are followed. A file that fails the `parse` or
`schema` stage, including one whose version is unsupported, is not
followed further: its includes are not followed and its own pin is not
checked (Section 9.4). A file with an `include`-stage finding of its
own, such as a document member in a fragment, is still followed. Model-stage checks run only if
every file passed the earlier stages. A validator MAY stop at the first
error, or MAY report every error it finds; both are conforming.
Validity (Section 12.2) is the result conforming validators always
agree on; the list of findings can differ only where Sections 3.1,
9.4 and this section allow it.
Sections 9.4 and 9.5 say what one that reports every error reports
where the list would otherwise depend on the implementation (D46).
Conformance cases tagged `multi-fault` apply only to validators that
report every error; one that stops at the first error skips them
(Section 13.4).

### 12.2 Validity

*Clause:* `validation.validity`

A model is **valid** if and only if validation reports no errors.
Warnings never affect validity (D17).

### 12.3 Locations

*Clause:* `validation.locations`

Every error and warning MUST report:

- an error code from Section 12.5 or 12.6;
- the file it was found in, as its normalized path (Section 9.3):
  relative to the root directory, using `/`, with no `.` or `..`
  segments (D38). The root file is reported by its file name. When a
  validator is run on a view, the root directory is the view's
  directory (Section 14.3);
- for `include` and `model` findings, a JSON Pointer within that file
  (D13.9). For `schema` findings a pointer SHOULD be given but MAY
  differ between validators, except for the checks of Section 3.3,
  whose pointers are fixed there.

Unless the section defining a code says otherwise, the pointer of a
model-stage finding names the whole element it is about, such as
`/loops/R1` or `/links/l3`, not a member inside it (D36). Some codes
in Sections 6.3, 7.1, 7.5, 8.1, 10.2 and 14 name a member or array
item instead, where those sections say so. Sections 9.3, 9.4, 9.6, 9.7
and 14.3 give the locations of include-stage findings.

A model-stage finding about an element is located in the file that
defines the element. Messages are for people; conformance never depends
on their wording.

### 12.4 Order of IDs and paths

*Clause:* `validation.id-order`

Where a finding could be located at one of several places, this
specification fixes the place by ordering IDs or paths. Each order
compares strings by their Unicode code points, which for ASCII is
byte order. The rules that use it are:

| Section | Finding | Located at |
|---|---|---|
| 6.1 | `node.duplicate-label` | every node whose label equals that of a node with a smaller ID |
| 8.4 | `loop.duplicate-cycle` | every loop after the first, by loop ID, that describes the same cycle |
| 9.4 | `include.cycle` | the file of the cycle whose normalized path comes first |
| 9.5 | `model.duplicate-id` | every definition after the first, by normalized path, then by collection name |

Canonical forms (Section 11.2) sort member names by UTF-16 code
units instead, as RFC 8785 requires. The two orders agree for ASCII
but not for all of Unicode (Appendix D).

### 12.5 Error codes in 0.2

*Clause:* `validation.errors`

| Code | Stage | Meaning | Section |
|---|---|---|---|
| `json.parse-error` | parse | A file is not well-formed JSON | 3.1 |
| `json.duplicate-key` | parse | An object repeats a key | 3.1 |
| `json.not-i-json` | parse | A file has an unpaired surrogate or a number outside the double range | 3.1 |
| `json.too-deep` | parse | A file nests arrays and objects more than 64 levels deep | 3.1 |
| `version.unsupported` | schema | A file declares a spec version the validator does not support | 3.3 |
| `schema.invalid` | schema | A file fails the JSON Schema (including invalid IDs, unknown members, invalid values and invalid paths) | 3–11 |
| `include.not-found` | include | An include path names no file, including a name that differs only in case and a directory | 9.3 |
| `include.outside-root` | include | An include path resolves outside the root directory | 9.3 |
| `include.unreadable` | include | An include path names a file that exists but cannot be read | 9.3 |
| `include.cycle` | include | Includes form a cycle | 9.4 |
| `include.hash-mismatch` | include | A pinned hash does not match the included file | 9.4 |
| `include.version-mismatch` | include | A file's spec version does not agree with the root | 9.6 |
| `include.document-member-in-fragment` | include | A fragment has `uri`, `metadata` or a file-level `extensions` object | 9.7 |
| `model.duplicate-id` | model | An ID is defined more than once | 4.1, 9.5 |
| `link.unknown-endpoint` | model | A link's source or target is not a node | 7.1 |
| `node.invalid-role` | model | A role is neither a core role nor a permitted extension role | 6.3 |
| `link.ambiguity-without-ambiguous` | model | `ambiguity` on a link whose polarity is not `"ambiguous"` | 7.5 |
| `link.depends-on-without-interaction` | model | `dependsOn` on an ambiguity whose reason is not `"interaction"` | 7.5 |
| `link.depends-on-unknown-node` | model | `dependsOn` names a node that does not exist | 7.5 |
| `link.delay-detail-without-delay` | model | `delayDetail` on a link whose `delay` is not `true` | 7.6 |
| `link.moderated-by-unknown-node` | model | `moderatedBy` names a node that does not exist | 7.10 |
| `loop.empty` | model | A named loop lists no links | 8.1 |
| `loop.unknown-link` | model | A named loop lists an ID that is not a link | 8.1 |
| `loop.not-closed` | model | A named loop's links do not join into a closed cycle | 8.2 |
| `loop.not-elementary` | model | A named loop visits a node more than once | 8.3 |
| `loop.polarity-mismatch` | model | An asserted loop polarity contradicts its definite derived polarity | 8.5 |
| `extension.invalid-namespace` | model | An `extensions` key is not a valid or permitted namespace | 10.2 |
| `view.model-not-a-model` | include | A view's model path names a file with a `kind` member | 14.3 |
| `view.unknown-reference` | model | A view names an ID that is not, in its model, an element of the kind that place accepts | 14.4, 14.7, 14.9 |

Some model-stage errors, such as `link.delay-detail-without-delay`
and `node.invalid-role`, depend on a single object and could be
expressed in JSON Schema. They are model-stage checks anyway, so that
every implementation reports the same code with a pointer (D30).

### 12.6 Warning codes in 0.2

*Clause:* `validation.warnings`

| Code | Meaning | Section |
|---|---|---|
| `node.duplicate-label` | Two nodes share a label | 6.1 |
| `node.exogenous-has-inputs` | A node with role `exogenous` is the target of a link | 6.3 |
| `link.opposing-mechanisms-unsplit` | A link is ambiguous because of opposing mechanisms; consider splitting it | 7.5 |
| `loop.duplicate-cycle` | A named loop describes the same cycle as a loop with a smaller ID | 8.4 |
| `loop.polarity-unverifiable` | A loop asserts reinforcing or balancing but derives unknown or ambiguous, or asserts ambiguous but derives unknown | 8.5 |
| `view.unused-position` | A view gives a position for a node or loop icon it doesn't draw | 14.9 |
| `view.partial-loop` | A loop the view names is only partly in the view, so its icon is omitted | 14.6 |
| `view.model-changed` | A view pins a model identity that no longer matches its model | 14.3 |
| `view.empty` | A view selects nothing | 14.4 |

All warnings are in the `model` stage.

### 12.7 Codes reserved for later releases

*Clause:* `validation.reserved-codes`

These codes are registered now and are not reported by 0.2 validators.
They are tested from the release that introduces their document type
(D26): `analysis.unknown-reference`,
`analysis.unknown-archetype-role` (v0.3).

### 12.8 Stability of codes

*Clause:* `validation.code-stability`

Error and warning codes are lowercase, dot-separated segments with
hyphens. The first segment names what the rule is about: the JSON text
(`json`), the schema (`schema`), the `cldif` version (`version`),
includes, nodes, links, loops, extensions, or the resolved model as a
whole (`model`). It does not name the stage, which the tables in
Sections 12.5 and 12.6 give separately (D56). A code is never reused
for a different meaning, in any release. A code never changes between
error and warning: a rule whose severity changes gets a new code, and
the old one is removed (D56). Before 1.0 a release may rename or
remove a code, as it may change anything else; from 1.0 on, a code is
never renamed (D48).

Each rename or removal of a code or clause name is listed in the
changelog and in the specification of the release that makes it, in a
table giving the old name, the new name or "removed", and the version.

A clause that later needs splitting keeps its name for one of the
rules it held, and the others get new names. A split is therefore not
a rename, and a case that cites the old name still cites a rule it
tests (D56).

This version makes no renames and removes nothing since 0.1. Version
0.1 made these renames since 0.1.0rc1 (D56); conformance case IDs
follow the same rules (D48) and are listed with them.

| Kind | Old name | New name | Version |
|---|---|---|---|
| Error code | `model.dangling-reference` | `link.unknown-endpoint` | 0.1 |
| Warning code | `link.opposing-mechanisms` | `link.opposing-mechanisms-unsplit` | 0.1 |
| Clause name | `validation.order` | `validation.id-order` | 0.1 |
| Case ID | `invalid/model-dangling-reference` | `invalid/link-unknown-endpoint` | 0.1 |
| Case ID | `invalid/model-dangling-reference-to-loop` | `invalid/link-unknown-endpoint-to-loop` | 0.1 |
| Case ID | `invalid/model-dangling-source-in-fragment` | `invalid/link-unknown-source-in-fragment` | 0.1 |
| Case ID | `valid/warning-opposing-mechanisms` | `valid/warning-opposing-mechanisms-unsplit` | 0.1 |

## 13. Conformance

### 13.1 Conforming documents

*Clause:* `conformance.documents`

A **conforming file** passes the `parse` and `schema` stages. Whether
a fragment is used correctly, such as having no document members, is
checked in the `include` stage and is a property of the model, not of
the file. A
**conforming model** is a root file whose resolved model is valid
(Section 12.2). A **conforming view** is a view file whose model is
valid and which has no errors under Section 14.

### 13.2 Conforming validators

*Clause:* `conformance.validators`

A conforming validator:

1. implements the checks of Sections 3–10 and 14 and reports the codes
   of Sections 12.5 and 12.6, warnings as well as errors, whenever
   their conditions hold, with the locations of Section 12.3;
2. decides validity as in Section 12.2;
3. resolves includes only within the model's root directory, and never
   reads from the network or from files outside the root directory.

A conforming validator that also produces the flattened model
(Section 11.1) and the identity (Section 11.2) of every valid model
conforms to the further class **flattening and identity**. The suite's
expected flattened models and hashes test that class; a validator
that does not claim it skips them (D47, D58).

A validator MAY claim conformance for a subset of stages (for example,
`model` only, as a Lean implementation may at first), or for model
documents only, without Section 14. Such a claim MUST name what it
covers.

### 13.3 Conforming tools

*Clause:* `conformance.tools`

A tool that reads and writes CLDIF documents MUST preserve unknown
extensions (Section 10.3), MUST write polarity values with the
spellings of Section 7.4, and MUST NOT write core members this
specification does not define.

A tool that splits, merges or re-routes a link SHOULD update every
named loop that lists the link, so that the loop stays closed and
keeps its ID (D55).

A tool that imports a named loop from another format SHOULD derive its
polarity from its links (Section 8.5), and keep an imported polarity
only if it agrees or the user confirms it (D58).

A tool that reports validation results SHOULD say, where its users
will see it, that a valid model is internally consistent and nothing
more: validation does not show that links exist or that their
polarities are right (Section 1.3).

A tool that draws a view MUST compute its selection, ghost nodes and
loop icons as in Sections 14.4–14.6, and MUST show polarity and delay
as Section 14.11 requires.

### 13.4 The conformance suite

*Clause:* `conformance.suite`

The conformance suite, designed in
[conformance-suite-design.md](../conformance-suite-design.md), consists
of language-neutral JSON test cases. Each case names the clauses of
this specification it tests (Section 2.5). Where this text is unclear,
the suite settles what implementations must do until the text is fixed
(D27). A case that contradicts clear text is a defect in the suite
(Section 2.1, D58). Every valid case also gives the model's identity
(Section 11.2), and most give the flattened model, for validators of
the class flattening and identity (Section 13.2, D47). Every valid view
case gives the view's selection: its selected nodes, drawn links,
boundary links that are drawn, ghost nodes and drawn loop icons
(Sections 14.4–14.6, D60.11), and the view's identity (Section 14.12)
as its hash. The
suite never compares drawings.
The suite uses synthetic models only (D29.4).

## 14. View documents

A view picks part of a model and says how to draw it, so that a large
model can still give readable diagrams (D4). A view never changes what
the model means (D1, D21.5): a tool that ignores every view still has
the complete model. This section defines view documents (D21, D60,
D61, D62, D63). Appendix A ends with an example view and what it
draws; `examples/workshop/` in the repository has two more.

### 14.1 View files

*Clause:* `view.file`

1. A view is one file, a JSON object with a top-level member
   `"kind": "view"` (D60.1). A file without `kind` is a model file
   (Section 3.4). Model files have no `kind` member in 0.2, and
   `"view"` is the only `kind`: a 0.2 file with any other `kind` is
   checked as a view and is `schema.invalid`.
2. A view file MUST declare `"cldif": "0.2"` (Section 3.3, D60.12).
3. A view is one view (D60.3), and has no includes (D60.4). Several
   views of one model are several files.
4. View files SHOULD use the extension `.cldif-view.json`, so that
   tools that pick a schema by file name do not check them against the
   model schema (D60.1).
5. Section 3.1 (encoding and parsing), 3.5 (the core is closed), 3.6
   (numbers), 3.7 (free text) and 3.9 (empty values) apply to view
   files as to model files.
6. Section 10 applies to a view's `extensions` object and to the
   `extensions` member of each style object (Section 14.7). A key that
   is not a valid or permitted namespace is reported as
   `extension.invalid-namespace`, in the view file, with a pointer to
   the key's member. It is checked with the other checks of the view,
   once the model is valid.

### 14.2 Top-level members

*Clause:* `view.members`

| Member | Required | Value | Section |
|---|---|---|---|
| `cldif` | yes | `"0.2"` | 3.3 |
| `kind` | yes | `"view"` | 14.1 |
| `model` | yes | model reference | 14.3 |
| `metadata` | no | object with optional `title` and `description` (free text, Section 3.7) | 14.2 |
| `include` | no | array of selectors | 14.4 |
| `exclude` | no | array of selectors | 14.4 |
| `boundaryLinks` | no | `"hide"` (default) or `"ghost"` | 14.5 |
| `styles` | no | array of style rules | 14.7 |
| `elementStyles` | no | object keyed by node or link ID; each value a style object | 14.7 |
| `positions` | no | object keyed by node ID; each value a position | 14.9 |
| `loopPositions` | no | object keyed by loop ID; each value a position | 14.9 |
| `extensions` | no | extensions object | 10 |

`include` and `exclude` select elements of the model; they are not
related to a model's `includes` member, which combines files
(Section 9).

### 14.3 The model reference

*Clause:* `view.model`

1. `model` is an object with a required `path` and an optional `hash`
   (D60.2).
2. `path` names the model's root file. It is a relative path under
   the rules of Section 9.3, resolved against the directory of the
   view file. That directory is the **root directory** for the whole
   validation: the model's files must lie within it, and every finding
   names its file relative to it (Section 12.3). So a view file lives
   in its model's directory or in a directory above it, not in a
   sibling directory such as `views/` (D63.4).
3. For validators: a view file that fails the `parse` or `schema`
   stage is not checked further, and its model is not read (Section
   12.1). Otherwise, a path that names no file, leaves the root
   directory or names a file that cannot be read is reported as
   `include.not-found`, `include.outside-root` or
   `include.unreadable`, in the view file, with the pointer
   `/model/path`. If the named file has a `kind` member, it is not a
   model: a validator reports `view.model-not-a-model`, in the view
   file, with the pointer `/model/path`, and checks nothing further
   (D62). This is checked once the named file has passed the `parse`
   stage and the checks of Section 3.3, before any schema is applied
   to it.
4. The model is validated as in Sections 3–12, from its root file. Its
   own includes are resolved against the directories of the files that
   contain them, as usual. Its files MAY declare `"0.1"` or `"0.2"`,
   and MUST agree with each other (Section 9.6); a 0.2 model file is a
   0.1 model file with a different version string (D60.12). The
   model's errors and warnings are reported in its own files, as for
   any model, together with the view's. The view is checked further
   only if the model is valid.
5. `hash`, if present, is a model identity (Section 11.2): `sha256:`
   followed by 64 lowercase hexadecimal digits. If it differs from the
   identity of the model the path names, a validator reports the
   warning `view.model-changed`, with the pointer `/model/hash`. A
   validator that implements this section computes the model's
   identity for this check, whether or not it claims the class
   "flattening and identity" (Section 13.2). The view is still
   checked: a view over a changed model is usually still useful, and
   the other codes of this section report what broke.

### 14.4 Selectors and the selection

*Clause:* `view.selection`

A **selector** is an object with exactly one of these members, each an
array of one or more strings (D21.2):

| Member | Matches |
|---|---|
| `ids` | the nodes and links with these IDs |
| `loops` | every node and link of the named loops with these IDs |
| `roles` | the nodes that have any of these roles (Section 6.3) |
| `tags` | the nodes and links that have any of these tags (Section 6.4) |
| `idPrefix` | the nodes and links whose IDs start with any of these strings |

The **selection** is computed from the resolved model in this order
(D21.1, D60.5):

1. **Included elements.** If `include` is absent or empty, every node
   and link is included. Otherwise an element is included if any
   selector in `include` matches it, and every link included brings
   its source and target nodes.
2. **Excluded elements.** An element is excluded if any selector in
   `exclude` matches it. Excluding a link does not exclude its nodes.
3. **Selected nodes:** the included nodes that are not excluded.
4. **Drawn links:** every link of the model that is not excluded and
   whose source and target are both selected nodes, whether or not the
   link itself was included. Selecting nodes therefore shows the links
   between them.
5. **Boundary links and ghosts** follow Section 14.5.

A link that is both included and excluded still brings its nodes in
step 1; step 2 then removes the link, not its nodes. The order of
selectors, and of the strings in each, never matters. An `idPrefix`
string may be empty: `""` matches every node and link, so
`{"idPrefix": [""]}` selects the whole model, for example in a style
rule that mutes everything before a later rule emphasizes one loop
(D63.3).

*Note (informative):* tags are model data (Section 6.4). Adding a tag
only to select or style elements in a view changes the model's
identity (Section 11.2), so views that pin it get
`view.model-changed`; `ids` and `idPrefix` selectors avoid this.

*Note (informative):* because of step 4, a view that includes a loop
also draws every other link between that loop's nodes, and the icons
of other loops that lie wholly among them (Section 14.6). To draw one
loop alone, exclude the other links.

An ID in an `ids` selector that is not a node or link, or an ID in a
`loops` selector that is not a named loop, is reported as the error
`view.unknown-reference`, with a pointer to that string (for example
`/include/0/ids/2`). A `roles`, `tags` or `idPrefix` selector that
matches nothing is not an error.

If no node is selected, a validator reports the warning `view.empty`,
with the pointer `""` (D60.10).

### 14.5 Boundary links and ghost nodes

*Clause:* `view.boundary`

A **boundary link** is a link of the model that is not excluded and
has exactly one end among the selected nodes; its other end is its
**outside end**. `boundaryLinks` says what happens to boundary links
(D21.3):

- `"hide"` (the default): boundary links are not drawn.
- `"ghost"`: boundary links are drawn, and each outside end that is
  not itself excluded is added as a **ghost node**. A ghost node is
  drawn so that it can be told apart from a selected node. The idea is
  close to Vensim's shadow variables, "defined elsewhere" and drawn in
  angle brackets and, by default, in gray, and to Stella's ghosts
  (variable aliases), images of a variable placed elsewhere in a
  diagram (see References). A boundary link whose outside end is
  excluded is not drawn.

A self-loop (Section 7.2) on a selected node is drawn like any other
link; it is never a boundary link. A link with neither end among the
selected nodes is never drawn, even when both its ends are ghosts: a
view shows its selection and one step beyond it, not the links among
the nodes beyond (D63.2).

### 14.6 Loop icons

*Clause:* `view.loops`

A named loop's icon (its R or B marker and label) is drawn if and only
if every link of the loop is drawn and every node of the loop is a
selected node, not a ghost (D21.6). A loop whose icon is not drawn
but at least one of whose links is drawn, either between selected
nodes or, with `"ghost"`, as a boundary link, is **partial**.

A view that names a partial loop, in a `loops` selector (in
`include`, in `exclude` or in a style rule's `match`) or as a key of
`loopPositions`, gets the warning `view.partial-loop`, with a pointer
to that string or member: one warning for each place that names it. A
key of `loopPositions` for a partial loop also gets
`view.unused-position` (Section 14.9), since its icon is not drawn.
Loops the view does not name are not reported, so a view of part of a
large model does not warn about every loop it cuts; excluding a node
or link silently removes the icons of such loops through it.

How an icon shows a loop whose polarity is `unknown` or `ambiguous`
(Section 8.5) is up to the tool. Styles apply to nodes and links, not
to loop icons (Section 14.7).

### 14.7 Styles

*Clause:* `view.styles`

A **style object** has any of the properties in this table, and MAY
have an `extensions` member (Section 10) for properties that tools add
(D60.6):

| Applies to | Property | Values |
|---|---|---|
| nodes | `shape` | `"plain"` (text only), `"box"` or `"ellipse"` |
| nodes, links | `color` | `#` and six lowercase or uppercase hexadecimal digits, an sRGB color |
| nodes, links | `emphasis` | `"normal"`, `"strong"` or `"muted"` |
| links | `curvature` | a number from −1 to 1 (Section 14.8) |
| nodes | `label` | a display label (Section 14.10) |

A property set on an element type it does not apply to is ignored.

`styles` is an array of **style rules**, each an object with a
selector, `match`, a style object, `style`, and an optional
`description`: free text (Section 3.7) saying what the rule shows,
such as "the managers' group", so that a tool can build a legend
(D63.6). A rule applies to
every drawn element its selector matches, including ghost nodes. Rules
are applied in array order, and a later rule's value for a property
replaces an earlier one's. Then `elementStyles` applies, keyed by
element ID, and its values replace those of every rule (D21.4).

An ID in a rule's `ids` or `loops` selector that Section 14.4 does
not accept, or a key of `elementStyles` that is not a node or link, is
reported as `view.unknown-reference`, with a pointer to that string or
member. A rule that matches
nothing is not reported (D60.10).

How `"strong"` and `"muted"` look, where a `color` is applied (a
node's text, outline or fill; a link's line, arrowhead and marks), and
how a tool draws an element with no style, are up to the tool. Styles
do not apply to loop icons. No style property hides a link's
polarity, its delay or a loop icon (Section 14.11).

### 14.8 Curvature

*Clause:* `view.curvature`

`curvature` bends a drawn link. `0`, the default, draws it straight.
Otherwise the midpoint of the curve lies off the straight line from
source to target by `|curvature|` times half the line's length, to
the left of the direction from source to target, as seen on a display
where `y` increases downward, when `curvature` is positive, and to the
right when it is negative. In coordinates, for a link from a source at
(x₁, y₁) to a target at (x₂, y₂), the curve's midpoint is the line's
midpoint plus (curvature ÷ 2) × (y₂ − y₁, x₁ − x₂): a link drawn from
left to right with positive curvature bows upward on the display. So
two links in opposite directions between the same nodes, both with
positive curvature, bend apart. The shape of
the curve through that point is up to the tool. A self-loop ignores
`curvature`.

### 14.9 Positions

*Clause:* `view.positions`

A **position** is an object `{"x": …, "y": …}` of two numbers, in
abstract units, with `x` increasing to the right and `y` increasing
downward (D60.9). Numbers MAY be fractional; Section 3.1 makes them
finite.

- `positions` places nodes, keyed by node ID. A ghost node is placed
  by its node ID, like any other.
- `loopPositions` places loop icons, keyed by loop ID.
- A node or loop icon without a position is placed by the tool. A view
  with no positions at all is laid out entirely by the tool.
- Links are routed by the tool; only `curvature` (Section 14.8)
  affects them.

A key of `positions` that is not a node, or of `loopPositions` that is
not a named loop, is reported as `view.unknown-reference`, with a
pointer to the member. A position for a node that is neither selected
nor a ghost, or for a loop whose icon is not drawn, is reported as the
warning `view.unused-position`, with a pointer to the member (D21.6).

### 14.10 Display labels

*Clause:* `view.labels`

A style object's `label` replaces a node's label in this view only
(D60.7). It is free text (Section 3.7) and MUST NOT be empty. It
SHOULD name the same variable as the model's label, typically in a
shorter form: a display label that names a different variable makes
the drawing claim something the model does not (D63.5). It never
changes the model: identity does not depend on labels (Section 4), and
a view never changes the model's meaning. A tool that shows a display
label SHOULD also make the model's label available, for example on
hover or in a legend.

### 14.11 Polarity and delay are always shown

*Clause:* `view.marks`

Every link a view draws MUST be drawn with its polarity, including
`"unknown"` and `"ambiguous"` (Section 7.4), and with its delay mark
if its `delay` is `true` (Section 7.6) (D1, D60.8). A view may change
how they look, through `color` and `emphasis`, but not whether they
are shown: marks on a `"muted"` link stay legible. How a view shows a
link's moderators (Section 7.10), if at all, is up to the tool. A tool MAY export a picture without them, but such a picture
is not a drawing of the view.

### 14.12 View identity

*Clause:* `view.hash`

A view's identity is computed as in Section 11.2 from its
**normalized form**: the view file's parsed JSON value with every
optional member whose value is an empty object or an empty array
removed, at any depth but never inside the value under an extension
namespace (Section 3.9), and with `"boundaryLinks": "hide"`, the
default, removed (D63.1). A style rule's `style` is required, so it
is kept even when empty. Nothing is sorted: the order of style rules
matters, and other orders are kept as written. Views have no
includes, so nothing else is resolved. Two view files that differ
only in such members have the same identity.

A view's identity is separate from the model's identity (D24.1):
changing a view never changes the model's identity, and the reverse.

## 15. Later releases (informative)

- **v0.3, analysis.** Analysis documents hold interpretations, such as
  archetype instances with role bindings to model IDs and a status of
  `candidate`, `confirmed` or `rejected`. Named loops stay in the model.
  A `hypotheses` slot is reserved and left undesigned (D25). They will
  declare `"kind": "analysis"` (D60.1).
- **Later, views.** Ordered reveal steps, for presenting a diagram
  loop by loop, and includes in views (D21.7, D60.4, D60.13).

Known limitations deferred beyond these releases include variants and
overrides, module namespaces, multilingual labels, aligning variables
across models, interaction effects beyond naming the variables a
link depends on (Sections 7.5 and 7.10), levels of abstraction and
links to
XMILE models (see [risk-assessment.md](../risk-assessment.md)).

---

## Appendix A. Example (informative)

A model split across two files.

`model.cldif.json` (root):

```json
{
  "cldif": "0.1",
  "metadata": { "title": "Population growth", "language": "en" },
  "includes": [
    { "path": "shared/population.cldif.json" }
  ],
  "links": {
    "l1": { "source": "population", "target": "births", "polarity": "+" },
    "l2": { "source": "births", "target": "population", "polarity": "+" },
    "l3": { "source": "population", "target": "deaths", "polarity": "+" },
    "l4": { "source": "deaths", "target": "population", "polarity": "-" },
    "l5": { "source": "population", "target": "crowding", "polarity": "+" },
    "l6": {
      "source": "crowding",
      "target": "births",
      "polarity": "-",
      "delay": true,
      "delayDetail": { "magnitude": "medium", "timeScale": "a few years" },
      "mechanism": "crowding lowers fertility"
    },
    "l7": {
      "source": "crowding",
      "target": "deaths",
      "polarity": "+",
      "moderatedBy": ["healthcare"]
    }
  },
  "loops": {
    "R1": { "links": ["l1", "l2"], "label": "Growth", "polarity": "reinforcing" },
    "B1": { "links": ["l3", "l4"], "label": "Mortality", "polarity": "balancing" },
    "B2": { "links": ["l5", "l6", "l2"], "label": "Crowding", "polarity": "balancing" }
  }
}
```

`shared/population.cldif.json` (fragment):

```json
{
  "cldif": "0.1",
  "nodes": {
    "population": { "label": "Population", "roles": ["stock"] },
    "births": { "label": "Births" },
    "deaths": { "label": "Deaths" },
    "crowding": { "label": "Crowding" },
    "healthcare": { "label": "Healthcare", "roles": ["exogenous"] }
  }
}
```

The links in the root refer to nodes defined in the fragment, which is
allowed (Section 9.8). Loop `R1` derives as reinforcing (two `"+"`
links), `B1` as balancing (one `"-"` link) and `B2` as balancing (one
`"-"` link), so all three assertions hold. Births have two inputs of
opposite sign, `l1` and `l6`; each gives the effect through its own
mechanism, so they do not conflict (Section 7.3). The delay is on
`l6`, since crowding takes time to change fertility. `l7` keeps its
sign while naming `healthcare` as the variable that changes its size
(Section 7.10). A loop `{ "links": ["l5", "l6", "l2"], "polarity":
"reinforcing" }` would be reported as `loop.polarity-mismatch`.

A view of the crowding loop, `crowding.cldif-view.json`, in the same
directory as `model.cldif.json` (Section 14):

```json
{
  "cldif": "0.2",
  "kind": "view",
  "model": { "path": "model.cldif.json" },
  "metadata": { "title": "The crowding loop" },
  "include": [{ "loops": ["B2"] }],
  "boundaryLinks": "ghost",
  "styles": [
    { "match": { "loops": ["B2"] }, "style": { "emphasis": "strong" } }
  ],
  "elementStyles": {
    "l1": { "curvature": 0.3 },
    "l2": { "curvature": 0.3 }
  },
  "positions": {
    "population": { "x": 0, "y": 0 },
    "births": { "x": 200, "y": 0 },
    "crowding": { "x": 100, "y": 150 },
    "deaths": { "x": -200, "y": 0 }
  },
  "loopPositions": { "B2": { "x": 100, "y": 60 } }
}
```

The model's files say `"0.1"`, which a 0.2 view allows (Section
14.3). Loop `B2` brings `population`, `crowding` and `births`, the
selected nodes. The drawn links are `l5`, `l6` and `l2`, from the loop,
and `l1`, because both its ends are selected (Section 14.4). With
`"ghost"`, the boundary links `l3`, `l4` and `l7` are drawn to a ghost
`deaths`, which has a position (Section 14.5). The icons of `B2` and
`R1` are drawn; `B1`'s is not, because `deaths` is a ghost (Section
14.6). `l1` and `l2` run in opposite directions and both have positive
curvature, so they bend apart (Section 14.8). `healthcare` is not
drawn: it has no links, since `moderatedBy` is not a link.

## Appendix B. Open questions

Questions raised while drafting, and how they were settled.

| ID | Section | Question | Status |
|---|---|---|---|
| Q1 | 2.1 | Which text wins if the prose and the JSON Schema disagree | The prose (D32.1) |
| Q2 | 3.3 | What is reported for an unsupported `cldif` version | `version.unsupported` (D32.2) |
| Q3 | 3.4 | Whether an empty model is valid | Valid (D32.3) |
| Q4 | 4.1 | One ID space, or one per collection | One space (D32.4) |
| Q5 | 4.2, 9.7 | Fragments in a model URI; `uri` and `metadata` in fragments | No fragment (D32.5); root only (D31) |
| Q6 | 5 | The fields of `metadata` | Listed in Section 5 (D32.6) |
| Q7 | 6.3 | Whether a self-loop counts for `node.exogenous-has-inputs` | It counts (D32.7) |
| Q8 | 3.7, 6.4 | String constraints | Sections 3.7 and 6.4 (D32.8) |
| Q9 | 7.3 | Source and wording of the counterfactual polarity definition | Sterman (2001), checked; the unchecked *Business Dynamics* citation was dropped |
| Q10 | 7.5 | `dependsOn` and `reason` in `ambiguity` | Section 7.5 (D32.9) |
| Q11 | 7.9 | Provenance formats | Section 7.9 (D32.10) |
| Q12 | 8 | Whether loops have a `label` or `description` | Both, optional (D32.11) |
| Q13 | 8.5 | How an asserted `"ambiguous"` loop polarity is checked | Section 8.5 (D32.12) |
| Q14 | 9.2 | Shape of an include entry and the hash format | `{path, hash}` (D32.13) |
| Q15 | 9.5 | Which file `model.duplicate-id` is attributed to | The later path (D32.14) |
| Q16 | 9.5 | How file-level `extensions` of fragments combine | Root only (D31) |
| Q17 | 9.6 | Registry wording for `include.version-mismatch` | Fixed in the registry |
| Q18 | 10.2 | Namespace grammar; stage of `extension.invalid-namespace` | Section 10.2 (D32.15, D30) |
| Q19 | 10.2 | Whether `cldif.fcm` may be used in 0.1 | No (D32.16) |
| Q20 | 10.3 | Where the namespace-to-schema mapping lives | Deferred (D32.17) |
| Q21 | 11.1 | What flattening omits | Defaults and empty values (D32.18) |
| Q22 | 11.2 | Verify RFC 8785 details | Checked; files must be I-JSON (D34) |
| Q23 | 12.5 | Stage of the single-link consistency errors | Model stage (D30) |
| Q24 | 13.4 | How conformance cases cite the spec | Clause names, assigned (D32.19, D35) |
| Q25 | 6.3 | Grammar of extension role names | Section 6.3 (D33); checked as `node.invalid-role` (D37) |
| Q26 | 9.3 | Whether segments before a `..` must exist on disk | No; paths are normalized first (D44) |
| Q27 | 3.1 | Whether nesting depth is limited | 64 levels, `json.too-deep` (D45) |
| Q28 | 9.4, 9.5, 12.1 | What a validator that reports every error reports after the first | Sections 9.4, 9.5 (D46) |
| Q29 | 11.2, 13.4 | Whether the conformance suite states model hashes | Yes, for valid cases (D47) |
| Q30 | 2.5, 12.8 | Whether codes and clause names freeze at 0.1 or at 1.0 | At 1.0; never reused (D48) |
| Q31 | 7.1–7.3, App. A | Whether polarity is per mechanism or the total effect; asymmetric and reversing links; what a missing link claims | Per mechanism (D49) |
| Q32 | 7.5 | How to name a moderating variable without losing a known sign | `moderatedBy` (D50) |
| Q33 | 11.1 | Whether the order of items in order-free arrays changes the hash | No: they are sorted when flattening (D51) |
| Q34 | 3.8 | Which control characters include paths exclude | All of category Cc (D52) |
| Q35 | 5 | How to say what language the labels are in | `metadata.language` (D53) |
| Q36 | 9.3, 12.5 | Which code a file that exists but cannot be read gets | `include.unreadable` (D54) |
| Q37 | 7.4, 8.1, 13.3 | How named loops survive edits; how to record a disputed sign | Tools SHOULD update loops; a note on disputed signs (D55) |
| Q38 | 2.5, 12.8 | Which names to change before 0.1.0, from the standards cold read (N1–N12) | Three renames; prefixes, fixed severity and clause splits defined (D56) |
| Q39 | 7.6 | What a link's delay is significant compared with | The time horizon of the problem (D57) |
| Q40 | 2.1, 3.8, 6.3, 7.8, 10.3, 13 | Seven cold-read findings: authority, impossible dates, flattening, "unchanged", fetching, archetype roles, imported loops | Settled together (D58) |
| Q41 | 2.1 | Where the JSON Schema is published, and what its `$id` is | `https://w3id.org/cldif/schema/0.1`, redirecting to GitHub Pages (D59) |
| Q42 | 14 | The design of view documents | Thirteen questions settled together (D60) |
| Q43 | 3.3, 3.4, 14.1 | Whether a 0.2 model file differs from a 0.1 one, and whether a model file may say `"kind": "model"` | Only the version string differs, and model files have no `kind` (from D60.1 and D60.12) (D61) |
| Q44 | 14.2 | What metadata a view has | Optional `title` and `description` (D61) |
| Q45 | 14.3 | Which codes report a bad model path | The include codes, in the view file, at `/model/path` (D61) |
| Q46 | 14.4 | Whether one selector can combine members (for example a role and a tag, both required) | No; a selector has exactly one member (D61) |
| Q47 | 14.4 | Whether links between selected nodes are drawn when the view did not include them | Yes, unless excluded (D61) |
| Q48 | 14.5 | Whether an excluded node can appear as a ghost | No; its boundary links are not drawn (D61) |
| Q49 | 14.6 | Which partial loops get `view.partial-loop`, and whether a loop through a ghost gets an icon | Only loops the view names; no icon through a ghost (D61) |
| Q50 | 14.7 | How style rules combine | In array order, later wins, then `elementStyles`; inapplicable properties are ignored (D61) |
| Q51 | 14.8 | What a curvature value means geometrically | The curve's midpoint offset, as a fraction of half the link's length, to the left for positive values (D61) |
| Q52 | 14.9 | Whether `view.unused-position` covers loop icons, and which keys are `view.unknown-reference` | Yes, and every ID in a selector, `elementStyles`, `positions` or `loopPositions` (D61) |
| Q53 | 14.3 | What is reported when a view's model path names a view | `view.model-not-a-model` (D62) |
| Q54 | 14.1 | Are the namespaces in a view's extensions checked | Yes: 14.2 and 14.7 apply Section 10, so they are; 14.1 says so (no new decision) |
| Q55 | 3.6, 11.2 | Do views put numbers in core fields | Yes: `curvature`, `x` and `y`; 3.6 and 11.2 now say so (no new decision) |
| Q56 | 14.12 | Is a view's identity taken from the file as written or normalized | Normalized: empty values and `"boundaryLinks": "hide"` removed, nothing sorted (D63) |
| Q57 | 14.5 | Is a link between two ghost nodes drawn | No (D63) |
| Q58 | 14.4 | May an `idPrefix` string be empty | Yes, and `""` matches every node and link (D63) |
| Q59 | 14.3 | May a view name a model outside its own directory | No: the view's directory is the root directory (D63) |
| Q60 | 14.10 | Must a display label name the same variable | It SHOULD (D63) |
| Q61 | 14.7 | Can a style rule say what it shows, for a legend | Yes, an optional `description` (D63) |
| Q62 | 14.3, 14.6 | Are a model's own findings reported for a view, and which mentions of a loop warn | Yes, in the model's files; every `loops` selector and `loopPositions` key, one warning each (no new decision) |

## Appendix C. Traceability

| Section | Decisions |
|---|---|
| 1.2 | Scope and non-goals, D6, D26 |
| 1.3 | Risk assessment, community risk 1 |
| 2.1 | D27, D29.5, D32.1, D58, D59 |
| 2.4 | D39 |
| 2.5 | D32.19, D35, D48 |
| 3.1 | D3, D14, D34, D45 |
| 3.2, 3.3 | D28, D18.2, D32.2, D40, D41, D60, D61 |
| 3.4 | D29.10, D31, D32.3 |
| 3.5 | D18.2 |
| 3.6, 3.7 | D23, D24.2, D32.8 |
| 3.8 | D29.5, D29.11, D32.5, D32.6, D32.10, D38, D39, D40, D41, D52, D58 |
| 3.9 | D32.18, D40 |
| 4 | D13.4, D22, D32.4, D32.5, D58 |
| 5 | D11, D13.7, D31, D32.6, D53 |
| 6 | D3, D20, D22.3, D23, D29.7, D32.7, D32.8, D33, D37, D58 |
| 7.1, 7.2 | D3, D8, D13.5, D49, D56 |
| 7.3–7.5 | D1, D7, D19, D29.2, D32.9, D49, D50, D55, D56 |
| 7.6 | D1, D23, D29.8, D57 |
| 7.7–7.9 | D23, D32.10, D58 |
| 7.10 | D50 |
| 8 | D5, D9, D10, D16, D17, D29.9, D32.11, D32.12, D36, D55 |
| 9 | D2, D13, D24.3, D29.6, D31, D32.13, D32.14, D36, D38, D39, D40, D42, D44, D46, D54 |
| 10 | D1, D18, D23, D28, D30, D31, D32.15–17, D58 |
| 11 | D13.8, D24, D32.18, D34, D47, D51 |
| 12 | D13.9, D14, D15, D17, D26, D30, D31, D32.2, D34, D36, D37, D38, D40, D45, D46, D48, D50, D54, D56, D60 |
| 13 | D12, D15, D27, D29.4, D32.19, D40, D42, D43, D47, D55, D58, D60 |
| 14 | D1, D4, D13.10, D21, D24.1, D60, D61, D62, D63 |
| 15 | D21.7, D25, D26, D60 |

## Appendix D. Notes for implementers (informative)

Known traps in common languages and libraries, each of which leads to
a wrong result on a conformance case. The rules themselves are in the
sections named; this appendix only points out where a library's
default behavior differs from them.

- **Decoding (3.1).** Many decoders silently replace invalid UTF-8
  with U+FFFD or drop a byte-order mark, so a file that must be
  rejected is accepted. In JavaScript, `new TextDecoder("utf-8")` does
  both by default; pass `{ fatal: true, ignoreBOM: true }` and reject a
  leading U+FEFF yourself. Node's `fs.readFileSync(path, "utf8")`
  replaces invalid bytes. Python's `json.loads` rejects a leading
  U+FEFF if the bytes are decoded as `"utf-8"`, not `"utf-8-sig"`.
- **Duplicate keys (3.1).** Python's `json`, JavaScript's
  `JSON.parse` and many other parsers keep the last value of a
  repeated key without an error. Detect duplicates while parsing, for
  example with Python's `object_pairs_hook`.
- **Whole-value patterns (2.4).** JSON Schema patterns are not
  anchored, and Python's `$` also matches before a final newline. Use
  a whole-string match, such as `re.fullmatch` or `\Z`.
- **No lookahead (3.8).** The include-path pattern uses a negative
  lookahead. Engines without lookaround, such as Rust's `regex` crate
  and other RE2-style engines, cannot run it as written; check the
  scheme and drive-letter rule from the prose of Section 3.8 in code.
- **Two string orders (11.2, 12.4).** IDs and paths are ordered by
  code point (Section 12.4), but canonical forms sort member names by
  UTF-16 code units (RFC 8785). JavaScript's `<` and `Array.prototype.sort`
  compare UTF-16 code units, so they need a code-point comparator for
  Section 12.4. Python's `str` comparison and Rust's `String` and
  `BTreeMap` order by code point, so they need a UTF-16 comparator for
  canonical forms. The orders differ for characters above U+FFFF
  against U+E000–U+FFFF: U+1F600 sorts after U+FB33 by code point but
  before it by UTF-16 code units.
- **Number formatting (11.2).** Canonical forms write numbers as
  ECMAScript does. Other languages' defaults differ: Python's `repr`
  writes `1e+16` and `1e-07` and Java's `Double.toString` writes
  `1.0E16` and `1.0E-7`, where ECMAScript writes `10000000000000000`
  and `1e-7`.
- **`__proto__` in extension data (10.3).** Extension contents may
  use any member name and must be preserved. In JavaScript, assigning
  `obj["__proto__"] = value` on a plain object sets its prototype
  instead of adding a member; build copies with `Object.create(null)`,
  `Object.defineProperty` or a `Map`.
- **File paths (9.3).** Normalize include paths as text, as Section
  9.3 says, before using the file system. Functions such as Node's
  `path.resolve` use the working directory, and file system calls
  follow symbolic links.
- **Exact names (9.3).** On a file system that ignores case, opening
  `Nodes.cldif.json` succeeds when the file is `nodes.cldif.json`, and
  existence checks such as Rust's `Path::exists` or Node's
  `fs.existsSync` agree. Windows also drops a trailing dot or space
  when opening a file. To compare names exactly, list each directory
  on the path and compare its entries with the path's segments.

## References

- BCP 14: RFC 2119 and RFC 8174, requirement keywords.
- BCP 47: RFC 5646, Tags for Identifying Languages. Phillips and
  Davis (editors), September 2009, with RFC 4647. Read 2026-12-19:
  <https://www.rfc-editor.org/rfc/rfc5646.html> (syntax in section
  2.1, case in section 2.1.1).
- RFC 3339, date and time on the Internet (`full-date`).
- RFC 3986, Uniform Resource Identifier (URI): generic syntax.
- RFC 6901, JSON Pointer.
- RFC 7493, the I-JSON message format.
- RFC 8259, the JSON data interchange format.
- RFC 8785, JSON Canonicalization Scheme (JCS). Rundgren, Jordan and
  Erdtman, June 2020. Informational.
- ECMA-262, the ECMAScript language specification (regular
  expressions, as used by JSON Schema).
- JSON Schema, draft 2020-12.
- OASIS XMILE 1.0.
- SPDX license expressions (SPDX specification, Annex D).
- isee systems, "Creating and Removing a Variable Alias (Ghost)",
  Stella help. Read 2026-12-26:
  <https://iseesystems.com/resources/help/v3/Content/03-BuildingModels/Creating_variable_aliases.htm>
  ("A variable alias (also called a ghost) is a copy of a stock, flow,
  converter, or module"; the page does not say how a ghost is drawn).
- Sterman, J. D. (2001). System dynamics modeling: tools for learning in
  a complex world. *California Management Review*, 43(4), 8–25.
  Reprint read 2026-12-19:
  <https://faculty.sites.iastate.edu/tesfatsi/archive/tesfatsi/SystemDynamics.JohnSterman2001.pdf>
  (the definition is on pp. 18–19).
- Ventana Systems, "Defined & Shadow Variables", Vensim
  documentation. Read 2026-12-26:
  <https://www.vensim.com/documentation/22890.html> ("A Shadow
  variable is a variable that is defined elsewhere"; shown in angle
  brackets, in gray by default).
