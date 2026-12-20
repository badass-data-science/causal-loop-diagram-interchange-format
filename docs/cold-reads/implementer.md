# Implementer review of CLDIF 0.1 (cold read)

> **An AI stand-in, not a human review.** Written on 2026-12-19 by a
> Claude model asked to read the draft in this role, with read-only
> access to a snapshot taken before the fixes recorded in
> [cold-read-review.md](../cold-read-review.md). Kept as written,
> except that scratch paths were removed; some claims in it are wrong,
> and the triage says which.

Reviewer role: a software engineer who would write a validator in Rust or
JavaScript from the specification and the conformance suite alone.

Materials read: `docs/reviewer-guide.md`; `docs/spec/cldif-0.1.md` in full
(Sections 1 to 14 and Appendices A to C); `conformance/README.md`,
`conformance/error-codes.json`, `conformance/index.json`,
`conformance/schemas/case.schema.json` and `result.schema.json`; all 138
case directories (their `case.json` files and every expected output),
and the files of about 25 cases in detail. I did not read the JSON
Schema file (`src/cldif/schemas/`), because it is not in the snapshot
and sits under `src/`, and I did not read any implementation source.

Checks run: the reference validator was run on probe files that I wrote
to a scratch directory (outside the
snapshot). I recomputed the flattened hash of `valid/empty-values` and
`valid/include-empty-document-members` with Python and both match their
`case.json`. Claims about Rust and JavaScript libraries come from my own
knowledge; no Rust or Node toolchain is installed here, so I did not run
them.

Severity scale: **blocker** (change before release), **important**,
**minor**.

---

## Answers to questions 12 and 13

### Question 12: could I write a validator from the spec alone?

Mostly yes. The parse, include, merge and flatten stages are specified
well enough that I could write them and then check my work against the
suite. Three things stop me from calling it fully implementable from the
prose:

1. The prose and the suite disagree on empty values (Stage 2 and the
   blocker B1 below). The prose says every optional member accepts an
   empty array or object. The reference validator does not apply that
   to members of the wrong type, and the suite does not test it.
2. The schema stage depends on the JSON Schema, which is normative
   (Section 2.1, item 1) but is not referenced from the reviewer guide
   or the conformance README. The prose-only parts of the schema are
   enough for most rules, but not for the exact accepted set.
3. The conformance contract for multi-fault cases conflicts with the
   permission to stop at the first error (blocker B2).

Places where I had to guess, or read a case to know the answer, are
listed stage by stage below.

### Question 13: can a standard JSON parser enforce these rules?

No standard parser enforces all three rules, and none of them gives the
right error code for free. Details are in the parse stage section. In
short:

- Duplicate keys: `serde_json` (into a map), `JSON.parse` and Python's
  `json` keep the last value silently. The spec forbids that (3.1.2), and
  the case `json-duplicate-key-escaped` requires keys to be compared after
  escape decoding. A custom parser or a pre-pass over the tokens is needed.
  Python's `json` did keep the last value in my check (`{"a":1,"a":2}`
  gave `{'a': 2}`).
- I-JSON: `JSON.parse` and Python's `json` accept a lone surrogate escape
  (Python returned `'\ud800'` in my check). `serde_json` rejects it as a
  syntax error, which gives `json.parse-error` where the spec requires
  `json.not-i-json`. For numbers, Python returned `inf` for `1e400` and
  `JSON.parse` returns `Infinity`, so a post-parse finiteness check is
  needed. `serde_json` errors on out-of-range numbers, again with the
  wrong code.
- Depth: `serde_json` has a default recursion limit (128 in my knowledge),
  which would turn files at depth 129 and up into `json.parse-error`
  rather than `json.too-deep`. The spec allows depth to be measured on the
  text (3.1.5), so a bracket count outside strings is the practical route.

---

## Stage by stage

For each stage: what the spec leaves open, where a case had to settle the
answer, and where a standard library would get it wrong.

### Stage 1: parse (3.1, 3.1 items 1 to 5)

Finding P1 (important): depth counting rules are not in the prose.
Section 3.1, item 5 says the depth limit is 64 and that "Depth can be
measured on the text, before or while parsing." It does not say that
brackets inside strings do not count, or that escapes inside strings do
not matter. Only the case description `valid/json-depth-limit`
("Brackets inside strings do not count.") says so. I had to read a case.
I checked that the case files have 64 and 65 bracket levels outside
strings, which matches the spec's definition.

Finding P2 (important): the decoding rule for invalid UTF-8 and BOM is
stated, but the library behaviour is the trap. Node's
`fs.readFileSync(f, 'utf8')` replaces invalid bytes with U+FFFD silently,
so the file would be accepted. `new TextDecoder('utf-8')` strips a BOM by
default, so a BOM file would be accepted too. The spec says
`json-invalid-utf8` and `json-byte-order-mark` are `json.parse-error`
(3.1 item 1). A JavaScript implementer must use a fatal decoder with
BOM retention (`ignoreBOM: true`, `fatal: true`). This is not stated in
the spec, but the cases require it.

Finding P3 (minor): the spec does not say what `json.parse-error` means
for an empty file or for a top-level scalar. A top-level scalar goes to
`schema.invalid` with pointer `""` (case `schema-not-an-object`), which
is consistent, but the empty file case is not covered.

Finding P4 (minor): `json.too-deep` and `json.parse-error` may both be
reported for a deep malformed file ("may be reported with either code",
3.1 item 5). That is fine, but it means a too-deep check must run before
or independently of the parser, and the spec does not say which.

Library traps (not spec gaps, but they change the output):
- duplicate keys (see Q13);
- lone surrogates and out-of-range numbers, which produce the wrong code
  in `serde_json` (see Q13);
- numbers: 3.1 item 3 requires rounding to the nearest double, so
  `1e-400` is valid (rounds to 0) and a 309-digit integer is valid. Rust's
  `f64::from_str` rounds correctly; check the result for infinity;
- the depth limit in `serde_json` (see Q13).

### Stage 2: schema (3.2 to 3.9, 4.1, 4.2, 4.3, 5, 6.1, 6.4, 7.4, 7.8, 7.9, 8, 10.1)

Finding S1 (blocker B1): the empty-value rule is not typed. Section 3.9
says:

> "An optional core member whose value is an empty array or an empty
> object is treated exactly as if it were absent, by validation and by
> flattening alike (D40)."

and:

> "The JSON Schema MUST accept an empty array or object for every optional
> member, even where a non-empty value has required members."

Read literally, `"nodes": []`, `"description": []`, `"uri": []` and
`"delay": {}` are all valid, because each is an optional member with an
empty array or object. The reference validator does not accept them. I
probed it:

- `{"cldif":"0.1","nodes":[]}` gives `schema.invalid` at `/nodes`
  ("[] is not of type 'object'");
- `{"cldif":"0.1","nodes":{"a":{"label":"A","description":[]}}}` gives
  `schema.invalid` at `/nodes/a/description`;
- `"uri": []` at the root gives `schema.invalid` at `/uri`.

So a validator that follows the prose and one that follows the reference
disagree on validity, and no case in the suite tests a wrong-type empty
value, so the suite cannot settle it. The intent is clearly "an empty
value of the right type counts as absent" (the examples in 3.9 are all
right-typed), but the normative sentence should say so. Blocker.

Finding S2 (important): control characters in include paths. Section 3.8
says an include path has:

> "containing no `\` and no control characters, so the separator is
> always `/`"

The pattern given for the same rule is
`^(?![A-Za-z][A-Za-z0-9+.-]*:)[^\u0000-\u001F\\/]+(/[^\u0000-\u001F\\/]+)*$`.
It excludes only U+0000 to U+001F. Section 2.1, item 4 says that when the
prose and the schema disagree, "the prose takes precedence". So U+007F
(DEL) and U+0080 to U+009F must be rejected by prose. I probed the
reference with paths containing U+007F and U+0085. Both passed the
pattern and gave `include.not-found`; U+0001 gave `schema.invalid`. The
reference follows the pattern, not the prose, and no case covers this.
Important.

Finding S3 (important): the include-path pattern needs a regex lookahead
(`(?!…)`). Section 2.4 says that "Implementations whose regular-expression
engine differs MUST give the same results" but does not say how to get
that result without the lookahead. The Rust `regex` crate (and other
RE2-style engines) has no lookahead, so the pattern cannot be used
verbatim. The implementer must hand-code the scheme check ("does the path
start with a scheme followed by `:`"). The prose rule for this is clear
enough to hand-code. Important.

Finding S4 (important): the JSON Schema is normative for syntax (2.1,
item 1: "The **JSON Schema** for CLDIF 0.1 defines the syntax of a single
file"), but it is not in the reviewer materials, and the reviewer guide
and conformance README do not point to it. Per `AGENTS.md` it lives under
`src/cldif/schemas/`, so an implementer working from the spec and suite
would not find it. The guide should name it. Important.

Finding S5 (minor): the date pattern accepts `2026-02-30`. Section 3.8
says so ("a validator is not required to detect it in this version"). I
mention it only because an implementer using a calendar library would
differ from the suite here.

Finding S6 (minor): the label rule. Section 6.1 says "MUST be a non-empty
string". It is not stated whether a whitespace-only label is empty. The
case `schema-empty-label` uses `""`. Minor.

Finding S7 (minor): `"ambiguity": {}` on a link with a definite sign is
valid (case `valid/empty-values`), which follows from 3.9. Fine, but the
JSON Schema must treat `ambiguity` as "absent when empty", and the spec
does not say what the model-stage check
`link.ambiguity-without-ambiguous` does for `{}`. The case shows no
finding, so I took that as the answer.

Finding S8 (minor): `interaction` without `dependsOn`. Section 7.5 gives
`dependsOn` as "no; only with `interaction`". It does not say whether
`interaction` needs `dependsOn`. I assumed it does not, and no case shows
otherwise.

Library traps: Python-style `$`, which matches before a final newline.
The spec covers it (2.4), and the case `schema-version-trailing-newline`
checks it: `"0.1\n"` must be rejected. Use a whole-string match.

### Stage 3: include (3.3, 3.8 include path, 9.1 to 9.7)

Finding I1 (important): symlinks are specified only as a prohibition.
Section 9.3, item 3 says a path leaves the root directory if:

> "reaching the file on disk would pass through a symbolic link (or a
> similar redirection) to a location outside the root directory. A
> validator MUST NOT follow such a link (D39)."

Not specified: (a) whether a symlink that stays inside the root is
allowed (I assume yes); (b) whether the root directory itself, or a
directory in the root file's path, may be a symlink, and what "outside"
then means; (c) how to detect "pass through" (for example, realpath
comparison or per-component `lstat`). The suite cannot test this (the
README says each implementation tests it itself). Important.

Finding I2 (important): exact-name matching is required but the method
is not. Section 9.3, item 4:

> "every segment of the normalized path MUST match the name of the stored
> directory or file exactly, including case, comparing code points."

and: "A validator on a file system that ignores case MUST compare the
path with the actual names". The text does not say to list the directory
(for example `readdir` per segment). The case `include-trailing-dot`
("A trailing dot is part of the name, though some file systems drop it
when opening a file") also needs this on Windows, where the trailing dot
is dropped by the OS, and the spec does not extend the rule to trailing
dots or spaces. Standard APIs will get this wrong: opening
`Nodes.cldif.json` succeeds on a case-insensitive file system, and
`Path::exists` and `fs.existsSync` both accept it. Important.

Finding I3 (important): textual normalization is required, but the
standard path APIs do OS resolution. Section 9.3, item 4:

> "A validator normalizes a path before it touches the file system, so
> segments that a `..` removes need not exist"

The case `valid/include-dotdot-after-file` shows the path
`nodes.cldif.json/../nodes.cldif.json` is valid. On POSIX, opening
`nodes.cldif.json/..` fails (the first segment is a file), and Rust's
`fs::canonicalize` requires existence. The implementer must normalize
text first and then open the result. Node's `path.posix.normalize` does
this, but `path.resolve` uses the working directory, and `path.join`
with a leading `..` must be checked separately for leaving the root.
This is clear in the prose; I flag it because the surprising case would
catch implementers who use `canonicalize`.

Finding I4 (minor): the root directory is "the directory that contains
the root file", but the spec does not say whether that is taken before or
after resolving symlinks (ties in with I1).

Finding I5 (important): no error code for a file that exists but cannot
be read (permissions, a broken symlink, an I/O error). Section 12.5 lists
the include codes, and `include.not-found` is the only candidate, which
would misreport an unreadable file as missing. The spec should say which
code applies, or add one. Important.

Finding I6 (minor): `include.version-mismatch` cannot be reported by a
0.1 validator. Section 9.6 says a file "that does not agree with the root
is reported as `include.version-mismatch`", but Section 3.3 says any
version a validator does not support is `version.unsupported` and "MUST
NOT check that file further". The only versions a 0.1 validator supports
are "0.1", and a pattern-valid "0.1" always agrees with a "0.1" root. So
the code is in the 0.1 registry (12.5) but can never fire. Section 12.7
says codes for later releases are "not reported by 0.1 validators", which
does not cover this one. Minor, but an implementer will wonder what to
write. The case `include.version-mismatch` is in the README's "not
covered" list, which is honest.

Finding I7 (minor): whether a file with an include-stage error still has
its own includes followed. Section 12.1 says "Each file reached by
includes is parsed and checked against the schema before its own
includes are followed", which is about schema, not include-stage errors.
The multi-fault case (`multi-fault-include`) has no nested includes in
the file with the error, so the suite does not show it. Minor.

Finding I8 (minor): the pin check runs on the canonical form of the
included file, which includes that file's own `includes` entries and any
`"delay": false` or empty values, unflattened (9.4 item 3, case
`include-hash-of-pruned-form`). This is clear in the text. Stated for
completeness.

Library traps: `path.resolve` in Node uses the working directory, and
`fs` calls follow symlinks and OS rules for `..`. Use text normalization
first (see I3).

### Stage 4: model (4.1, 6, 7, 8, 9.5, 9.8, 10.2)

Finding M1 (minor): "code point order" for the duplicate-ID location
(9.5, `model-duplicate-id-path-order`) compares whole normalized paths.
JavaScript `<` and `.sort()` compare UTF-16 code units, which differs from
code point order for characters above U+FFFF against U+E000 to U+FFFF.
Paths can contain non-ASCII (the note in 9.3 says so). The spec is clear;
the trap is in the language.

Finding M2 (minor): stop-at-first versus report-all affects which of
several model-stage errors a validator names first. Section 12.1 allows
either (see B2). For an implementer who stops at the first error, the
order of the checks in Sections 8.1 to 8.3 is fixed by the text, but the
order across collections and files is not. Fine by the spec; noted.

Finding M3 (minor): the warning `node.duplicate-label` is reported "for
each node after the first (in order of node ID, Section 12.4)". Section
12.4 orders IDs by code point, and IDs are ASCII, so this is clear.

Finding M4 (minor): pointers. Section 12.3 says some codes name a member
or an array item (6.3, 7.1, 7.5, 8.1, 10.2) and others name the whole
element. The cases I read follow that rule. Consistent.

Library traps: JavaScript plain objects keep `__proto__` specially. The
spec allows any member name inside extension values, so `{"__proto__": 1}`
in an extension must be copied as data (use `Object.create(null)` or a
`Map` when rebuilding objects). No case covers this.

### Stage 5: flattening (11.1, 3.9)

Finding F1 (minor): the omission rule covers an empty top-level
collection (`"nodes": {}`) through "omits every optional core member whose
value is ... an empty object" (11.1). I read it from the rule; no case
shows the empty `nodes`, `links` or `loops` member being dropped. The
answer changes the hash, so a case would help.

Finding F2 (minor): the flattened output for an invalid model is not
specified. The result schema allows `null` (`result.schema.json`), and the
reference uses `null`, but the spec's 13.2 item 4 says only "for a valid
model".

Finding F3 (minor): `1e-400` flattens to `0` (`valid/json-number-edges`),
and `-0` to `0`. Both follow from 3.1 item 3 and 11.2 note 2. Fine.

Library traps: none that the spec does not already cover, beyond the
`__proto__` note above.

### Stage 6: hash (11.2, 9.4 item 3)

Finding H1 (important): object keys are sorted by UTF-16 code units, not
code points (11.2, and note 1). Rust's `BTreeMap<String, _>` sorts by UTF-8
bytes, which is code point order. The case `valid/include-hash-canonical`
has keys U+FB33 and U+1F600 and expects U+1F600 (surrogate pair, which
sorts before U+FB33 in UTF-16) to come first, so a Rust implementation with
`BTreeMap` will fail. The spec says it, but a Rust implementer must sort
manually. Important. The note in 11.2 is there; I flag it as a trap rather
than a spec gap.

Finding H2 (important): numbers are serialized by ECMAScript's
number-to-string algorithm (11.2, note 2). Rust's `f64` `Display` never
uses exponent form, so `1e21` would print as a 22-digit string where the
expected output is `1e+21` (case `valid/include-hash-canonical`).
JavaScript's `JSON.stringify` does this correctly for numbers, but
`JSON.parse` loses precision for large integers, which the spec allows
(3.1 item 4). A Rust implementer needs a hand-written formatter that
follows the ECMAScript Number::toString rules (shortest round-trip
digits, then the exponent thresholds). I have not checked any existing
crate for this. Important, because the spec cites the algorithm rather
than stating the format.

Finding H3 (minor): RFC 8785 string escapes. The spec says strings are
written "as they are apart from the escapes it requires" (11.2). The case
covers `\u007f` and `\u2028` written literally, which matches RFC 8785.
Fine.

Finding H4 (minor): "Integers in extension data SHOULD lie between
−(2⁵³ − 1) and 2⁵³ − 1" (3.1 item 4). Integers outside that range are
rounded to a double before hashing (also 3.1 item 4). The case
`valid/json-number-edges` (a 309-digit integer, flattened as
`1.7976931348623157e+308`) tests this. A Rust implementation with
`serde_json` (arbitrary-precision off) would store the integer exactly and
hash a different value; the case catches it.

### Result protocol and the suite itself

Finding R2 (minor): `case.json`'s `expect.flattened` is a path, relative
to the case directory, but `conformance/README.md` does not say so. The
case schema says it is a string.

Finding R3 (minor): the `deprecated` member is in `case.schema.json` and
is not defined in the spec or the README.

Finding R4 (minor): `conformance/README.md` says the scale case is
"generated by `conformance/generators/scale_ring.py`". That directory is
not in the snapshot, so the case cannot be regenerated from these
materials. This may be a snapshot artifact; I note it because I could not
check it.

---

## Surprising cases

### S-A: `valid/include-empty-document-members` (important)

The case expects a fragment with `"metadata": {}` and `"extensions": {}`
to be valid. The text of Section 9.7 says:

> "Each one found in a fragment is reported as
> `include.document-member-in-fragment`, in the fragment, with a pointer
> to the member."

Section 3.4 says "Root only" members "MUST NOT appear in a fragment".
Only the example in 3.9 says that `"metadata": {}` in a fragment "is not
an error". The case follows 3.9, which is the right outcome, but 9.7 and
3.4 are unqualified. The fix is one phrase in 9.7 ("found with a
non-empty value"). I had to read the case to know the answer.

### S-B: `invalid/multi-fault-include` and `invalid/multi-fault-model` (blocker B2)

Section 12.1 says:

> "A validator MAY stop at the first error, or MAY report every error it
> finds; both are conforming."

The conformance README says:

> "`multi-fault` cases: the reported errors must equal the expected set."

A validator that stops at the first error is conforming by 12.1 and fails
these two cases by the README. Section 13.4 says "the suite settles what
implementations must do". So the suite contradicts the prose on which
implementations are conforming. The two cases are the only ones that
require all errors, and the README's rule "Stopping at the first error
passes" applies only to single-fault cases. Blocker, because an
implementer cannot tell which rule to follow.

### S-C: `valid/include-dotdot-after-file` (consistent, surprising)

The path `nodes.cldif.json/../nodes.cldif.json` is valid. It is consistent
with 9.3 item 4, but surprising to anyone using OS path resolution. See
Stage 3, I3.

### S-D: `valid/json-number-edges` (consistent, surprising)

A 309-digit integer is valid and flattens to `1.7976931348623157e+308`.
Consistent with 3.1 items 3 and 4. It shows the flattened value is a
double, not the input integer.

### Checked and consistent (no finding)

`invalid/json-byte-order-mark` (3.1 item 1 requires an error; as I recall,
RFC 8259 section 8.1 lets parsers ignore a BOM, so the spec differs from
the RFC here and should say so); `invalid/include-hash-mismatch-diamond` (the pin error is located in the file with the wrong
pin, 9.4); `invalid/include-cycle-through-root` (the location is the root
because `model.cldif.json` sorts before `parts/a.cldif.json`, 9.4);
`invalid/model-duplicate-id-root-later` and `model-duplicate-id`
(location by path order, 9.5); `valid/loop-polarity-precedence` (warning
only, 8.5 table); `invalid/loop-repeated-link` (closed but not elementary,
8.3); `valid/empty-values` (flattened output and hash match, which I
recomputed); `valid/extensions-preserved` (empty extension objects kept
inside an extension, dropped at the element level, 11.1).

I also looked for a case that the prose would reject but the suite
accepts or vice versa, and found the control-character case (S2 above)
with no case at all.

---

## Top three changes I would ask for

1. **Make the empty-value rule typed, and add cases (blocker).** Change
   3.9 so that an optional member whose value is an empty array or object
   of its own type is treated as absent. Add cases for `"nodes": []`,
   `"description": []` and `"delay": {}`, and state which code applies.
   Right now the prose accepts them, the reference rejects them, and the
   suite does not check.

2. **Resolve the multi-fault contract (blocker).** Either say that a
   conforming validator must report every error (and change 12.1), or
   say that the suite's multi-fault cases are checked only in a
   report-all mode, and give implementers a way to declare that mode. As
   written, a first-error validator is conforming by the prose and failing
   by the suite.

3. **Make the prose and the patterns agree, and remove the traps
   (important).** Specifically: (a) reject U+007F to U+009F in include
   paths, in the pattern and with a case; (b) say how to satisfy the
   include-path rule without a regex lookahead; (c) fix 9.7 and 3.4 to
   match 3.9 ("non-empty"); (d) name the JSON Schema file in the reviewer
   guide and the conformance README; (e) state the filesystem rules for
   symlinks and exact names, and add a code for unreadable files. Items
   (a) and (c) change validity, so they should come first within this
   group.
