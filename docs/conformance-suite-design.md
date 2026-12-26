# Conformance suite design

Status: adopted 2026-12-19 as D15. Builds on D3, D10, D13, D14,
D16–D25, D29–D63 in [design-decisions.md](design-decisions.md).
0.x: names may be renamed before 1.0 (D48). Case IDs and error codes
may be renamed in a 0.x release, with each rename listed, and are
never reused.

The suite ships with the first draft of the schema, alongside the
Python reference validator (D14). It is designed so that a later Lean
implementation can run the **same** cases unchanged, and so that each
case can be traced to the clause of the spec it tests. That
traceability is what later lets a Lean theorem say "this check means
what clause X says".

## Design principles

1. **Data, not code.** Every case is JSON files and nothing else. No
   test logic is written in Python. Any language that can read JSON and
   files can run the suite. Lean 4 has a JSON parser (`Lean.Json`) and
   file IO, which is enough.
2. **JSON only, no YAML or other formats.** Lean has no mature YAML
   parser, and one data format keeps runners trivial.
3. **One fault per invalid case.** Each invalid case contains exactly
   one error. Implementations may then stop at the first error (simpler,
   and natural for a Lean function returning `Except`) or report all
   errors; both pass. A small, separately tagged group of multi-fault
   cases tests implementations that report every error.
4. **Compare codes and locations, never messages.** Wording differs
   between implementations and languages. Results are compared by error
   code, file and JSON Pointer.
5. **Stages are tagged, so implementations can be partial.** Lean has no
   JSON Schema validator, and the Lean work cares about model
   semantics, not syntax. Every case says which stage it tests, so a Lean
   implementation can start with model-stage cases only, and claim
   conformance for the stages it implements.
6. **Each case is a closed set of files.** A case's files form a
   self-contained virtual file system: includes resolve only within the
   case, never against the real disk, network or environment. This
   lets include resolution be a **pure function** from a map of paths
   to file contents, which is what a Lean implementation (and a Lean
   proof) wants. The Python validator works the same way in its test
   runner. Two consequences: paths in a case are compared exactly,
   including case, so the exact-case rule (D40) is testable; but a case
   cannot contain symbolic links, so the rule that validators must not
   follow links leading outside the root directory (D39) is not covered
   by the suite and has to be tested separately by each
   implementation.
7. **Compare JSON values, not bytes, by default.** Expected outputs
   (such as a flattened model) are compared as parsed JSON values, with
   object key order ignored. Byte-exact canonical output is tested only
   in cases tagged `canonical-bytes`, because canonical number
   formatting is hard to reimplement and most implementations won't
   need it.
8. **Deterministic.** No timestamps, randomness, network access or
   environment variables. Generated cases (for scale) are committed as
   files, with their generator and seed kept for reproducibility.
9. **Traceable.** Every case lists the spec clauses it tests, by their
   clause names (such as `loop.closed`; spec Section 2.5, D35).
10. **Stable.** Case IDs and error codes are never reused for a
    different meaning. Before 1.0 they may be renamed or removed, with
    each change listed; from 1.0 on, never (D48).
    Cases that stop applying are marked deprecated, not deleted.

## Layout

```
conformance/
  README.md                 how to run the suite; result protocol
  index.json                list of all case directories (generated, checked in CI)
  error-codes.json          registry of error and warning codes
  schemas/
    case.schema.json        schema for case.json
    result.schema.json      schema for an implementation's output
  cases/
    valid/
      minimal/
        case.json
        files/
          model.json
        expected/
          flattened.json
      includes-diamond/
        case.json
        files/
          model.json
          shared/nodes.json
          a.json
          b.json
        expected/
          flattened.json
    invalid/
      loop-not-closed/
        case.json
        files/
          model.json
```

- **One `case.json` per case**, not one large manifest, so that adding a
  case never conflicts with another change. `index.json` lists every
  case directory for runners that don't want to walk directories; CI
  checks it is up to date.
- **`files/` is the case's virtual file system.** Paths inside it use
  `/`, are case-sensitive, and are UTF-8 without a byte-order mark.
- **`expected/` holds expected outputs** for valid cases.

## `case.json`

A valid case:

```json
{
  "id": "valid/includes-diamond",
  "description": "A file included by two other files is loaded once.",
  "spec": ["include.loading"],
  "stage": "model",
  "features": ["includes"],
  "root": "model.json",
  "expect": {
    "valid": true,
    "flattened": "expected/flattened.json"
  }
}
```

An invalid case:

```json
{
  "id": "invalid/loop-not-closed",
  "description": "A named loop whose last link does not end where its first link starts.",
  "spec": ["loop.closed"],
  "stage": "model",
  "features": ["named-loops"],
  "root": "model.json",
  "expect": {
    "valid": false,
    "errors": [
      {
        "code": "loop.not-closed",
        "file": "model.json",
        "pointer": "/loops/growth"
      }
    ]
  }
}
```

Fields:

- `id`: equal to the case's path under `cases/`. Never reused
  (renames as in D48).
- `spec`: the clause names of the spec clauses the case tests.
- `stage`: one of
  - `parse`: the file is not well-formed JSON, has duplicate keys, is
    not I-JSON, or nests too deeply (D3, D34, D45);
  - `schema`: the file is not an object with a well-formed `cldif`
    member, declares an unsupported version, or fails the JSON Schema
    (spec Section 3.3; D30, D40, D41);
  - `include`: include resolution fails;
  - `model`: every file passes the schema and includes resolve, but the
    merged model breaks a rule checked outside the schema, including
    single-object checks such as `node.invalid-role` (D3, D10, D13, D30,
    D37).
- `features`: what the case needs, so partial implementations can skip
  what they don't support. Initial list: `includes`, `named-loops`,
  `self-loops`, `parallel-links`, `unknown-polarity`,
  `ambiguous-polarity`, `duplicate-keys`, `canonical-bytes`, `scale`,
  `multi-fault`. Added for 0.2 (D60.11): `version-0.2`, for cases that
  need a validator supporting CLDIF 0.2, and `views`, for cases about
  view documents. A runner skips cases tagged with a feature its
  implementation does not support, and says how many it skipped.
- `expect.errors`: for invalid cases, exactly one entry unless the case
  is tagged `multi-fault`. `pointer` is required for `include` and
  `model` errors and optional for `schema` errors, because different
  JSON Schema validators locate the same failure differently. The
  exception is the two version checks made before any schema is
  applied, whose pointers the spec fixes (`/cldif`, or `""` for a file
  that is not an object): cases for them give the pointer, and it is
  compared.
- `expect.hash`: optional, and only for cases expected to be valid:
  the identity of the root, as `sha256:` and 64 lowercase hex digits:
  the model's (spec 11.2), or the view's when the root is a view (0.2
  spec 14.12). Every valid case in the suite gives it (D47).
- `expect.selection`: for valid view cases, what the view draws (0.2
  spec 13.4, 14.4–14.6): `nodes` (selected), `links` (drawn between
  selected nodes), `boundaryLinks` (drawn to ghosts), `ghosts` and
  `loops` (drawn icons), each an array of IDs sorted by code point.
  Every valid view case gives it (D60.11). The suite never compares
  drawings.
- `multi-fault` cases contain at most one include cycle, because which
  of several cycles a validator reports is not specified (D46).
- `expect.warnings`: optional, same shape as errors. Compared separately,
  so that a case can expect a warning on an otherwise valid model. For
  a case expected to be valid, a missing list means no warnings; for an
  invalid case, warnings are compared only when listed (D43).
- `deprecated`: optional; the spec version from which the case no longer
  applies.

## Implementation output (the result protocol)

Every implementation, whatever its language, provides a command that
takes a case's `files/` directory and root path, and prints one JSON
object:

```json
{
  "valid": false,
  "errors": [
    { "code": "loop.not-closed", "file": "model.json", "pointer": "/loops/growth", "message": "..." }
  ],
  "warnings": [],
  "flattened": null,
  "hash": null
}
```

`hash` is optional: the identity of a valid model (spec 11.2) or view
(0.2 spec 14.12), or `null`. An implementation that does not compute
identities leaves it out (D47). `selection` is optional too: for a
valid view, the object `expect.selection` describes.

A runner, written once in any language, compares this against
`case.json`:

- `valid` must match.
- For single-fault cases: the implementation must report at least one
  error, and every reported error must match the expected one (code and
  file, plus pointer where expected). An implementation that stops at
  the first error passes.
- For `multi-fault` cases: the set of reported errors must equal the
  expected set, ignoring order.
- Warnings, for valid cases: the reported warnings must equal
  `expect.warnings` (none if it is missing), ignoring order. For
  invalid cases, only when the case lists them (D43).
- `message` is ignored.
- For valid cases with an expected `flattened` file: the output must
  equal it as a JSON value.
- When the case gives `expect.hash` and the output gives `hash`, they
  must be equal (D47).
- When the case gives `expect.selection` and the output gives
  `selection`, they must be equal.
- Cases tagged with a feature the implementation does not support are
  skipped and counted separately.
- Expected flattened models and hashes test the further conformance
  class "flattening and identity" (spec 13.2, D58); an implementation
  that does not claim it skips them.

A Lean implementation only has to produce this JSON from a small
executable; the runner does the rest.

## Error code registry (`error-codes.json`)

Each entry has a code, its stage, a one-line description, and the spec
clauses it comes from. Codes are dotted lowercase segments with
hyphens, such as `loop.not-closed`.

**Mapping rule to Lean:** a code maps mechanically to a constructor
name by camel-casing its segments (`loop.not-closed` → `loopNotClosed`),
so a Lean `inductive ErrorCode` can be generated from the registry and
can never drift from it.

Initial codes, from the decisions so far:

| Code | Stage | Meaning | From |
|---|---|---|---|
| `json.parse-error` | parse | A file is not well-formed JSON | — |
| `json.duplicate-key` | parse | An object repeats a key | D3 |
| `json.not-i-json` | parse | A file has an unpaired surrogate or a number outside the double range | D34 |
| `json.too-deep` | parse | A file nests arrays and objects more than 64 levels deep | D45 |
| `version.unsupported` | schema | A file declares a spec version the validator does not support | D32 |
| `schema.invalid` | schema | A file fails the JSON Schema | D30 |
| `include.not-found` | include | An included path does not exist in the case | D13 |
| `include.outside-root` | include | An include path escapes the model's root directory | D13 |
| `include.unreadable` | include | An include path names a file that exists but cannot be read (no case: needs permissions or I/O errors) | D54 |
| `include.cycle` | include | Includes form a cycle | D13 |
| `include.hash-mismatch` | include | A pinned SHA-256 does not match | D13 |
| `include.version-mismatch` | include | A file's spec version does not agree with the root (major and minor below 1.0, major from 1.0) | D13, D29 |
| `include.document-member-in-fragment` | include | A fragment has `uri`, `metadata` or a file-level `extensions` object | D31 |
| `model.duplicate-id` | model | An ID is defined in more than one place, in any collection | D3, D13, D32 |
| `link.unknown-endpoint` | model | A link refers to a node that does not exist | D3, D56 |
| `node.invalid-role` | model | A role is neither a core role nor a permitted extension role | D20, D33, D37 |
| `loop.empty` | model | A named loop lists no links | D10 |
| `loop.unknown-link` | model | A named loop lists a link that does not exist | D10 |
| `loop.not-closed` | model | A named loop's links do not join end to end into a cycle | D10 |
| `loop.not-elementary` | model | A named loop visits a node (or link) more than once | D16 |
| `loop.polarity-mismatch` | model | An asserted loop polarity (reinforcing, balancing or ambiguous) contradicts the definite derived polarity | D17, D32 |
| `link.ambiguity-without-ambiguous` | model | A link has an `ambiguity` object but its polarity isn't `"ambiguous"` | D19 |
| `link.depends-on-without-interaction` | model | An ambiguity has `dependsOn` but its reason isn't `interaction` | D32 |
| `link.depends-on-unknown-node` | model | An ambiguity's `dependsOn` names a node that doesn't exist | D19 |
| `extension.invalid-namespace` | model | An `extensions` key isn't a valid or permitted namespace | D18, D30, D32 |
| `link.delay-detail-without-delay` | model | A link has `delayDetail` but `delay` isn't true | D23 |
| `link.moderated-by-unknown-node` | model | A link's `moderatedBy` names a node that does not exist | D50 |
| `view.unknown-reference` | model | A view names an ID that is not, in its model, an element of the kind that place accepts | D21 |
| `view.model-not-a-model` | include | A view's model path names a file with a `kind` member | D62 |
| `analysis.unknown-reference` | model | An analysis document names an ID that doesn't exist in its model | D25 |
| `analysis.unknown-archetype-role` | model | An archetype binding uses a role the archetype doesn't have | D25 |

Initial warning codes (reported in `warnings`, never affect validity):

| Code | Stage | Meaning | From |
|---|---|---|---|
| `loop.duplicate-cycle` | model | A named loop describes the same cycle as a loop with a smaller ID, possibly from a different starting link | D16, D36 |
| `loop.polarity-unverifiable` | model | A loop asserts reinforcing or balancing but derives unknown or ambiguous, or asserts ambiguous but derives unknown | D17, D32 |
| `link.opposing-mechanisms-unsplit` | model | A link is ambiguous because of opposing mechanisms; consider splitting it into parallel links | D19, D56 |
| `node.exogenous-has-inputs` | model | A node with role `exogenous` has incoming links | D20 |
| `node.duplicate-label` | model | Two nodes share the same label | D29 |
| `view.unused-position` | model | A view gives a position for a node or loop icon it doesn't draw | D21, D61 |
| `view.partial-loop` | model | A loop the view names is only partly in the view, so its icon is omitted | D21, D61 |
| `view.model-changed` | model | A view pins a model identity that no longer matches its model | D60 |
| `view.empty` | model | A view selects nothing | D60 |

The earlier open questions (elementary loops, repeated links, and
whether a polarity mismatch is an error) are settled by D16 and D17.

## Things that need care in a Lean implementation

These are known now. Where possible the suite isolates them behind
feature tags:

- **Duplicate keys.** Whether `Lean.Json`'s parser rejects or silently
  merges duplicate keys is unverified. If it merges them, the Lean
  implementation needs its own duplicate check during parsing. Cases
  testing this are tagged `duplicate-keys`.
- **JSON Schema validation.** Not available in Lean. Lean
  implementations can skip `schema`-stage cases at first, or check the
  subset of the schema the model semantics depend on.
- **Canonical bytes.** Byte-exact canonical JSON, including number
  formatting, is isolated under `canonical-bytes`. (Models should need
  few or no non-integer numbers anyway, which keeps this rare.)
- **Unicode in IDs.** Settled by D22: IDs are ASCII-only and compared
  exactly, so normalization can't arise in IDs. Unicode still appears in
  labels and free text, which are compared as exact code points where
  compared at all. The suite includes non-ASCII IDs as `schema.invalid`
  cases.
- **Scale.** Generated cases with thousands of nodes are tagged `scale`,
  so a slow early implementation can skip them.
- **Patterns in the model stage.** Lean has no regular-expression
  library. Skipping the schema stage avoids most patterns, but two
  model-stage checks use them: extension namespaces (spec Section 10.2)
  and extension role names (spec Section 6.3). Both patterns are simple
  enough to write as small hand-coded matchers; they must give the
  same whole-string results as the ECMA-262 patterns (D39).

## Beyond validation: analysis expectations (later)

Valid cases may later carry optional `analysis` expectations, kept
separate from validator conformance:

- the derived polarity of each named loop (D17);
- for small models, the complete set of elementary cycles, each written
  as a list of link IDs rotated to start at its smallest ID, so that
  sets can be compared exactly.

These are the ground truth for the future verified loop enumeration in
Lean: a Lean enumerator proven complete must reproduce them.
