# Other implementations

The Python package in `src/cldif/` is the reference validator. This
directory holds a second implementation, used to test the
specification itself, and a tool that compares the two.

## `java/Cldif.java`

A complete CLDIF 0.1 validator in one Java file, with no dependencies.
It covers every stage, flattening and hashing. It was written from the
prose specification (`docs/spec/cldif-0.1.md`), not translated from
the Python. It has its own strict JSON parser, its own RFC 8785
serializer and number formatting, and its own include resolution, and
it checks the schema rules by hand from the spec's member tables,
without the JSON Schema. If two separate readings of the text agree
on every case, the text is clear enough to implement. Where they
disagree, the spec or the suite has a gap.

It needs Java 21 or later. No build step:

```
java implementations/java/Cldif.java validate [--json] MODEL...
java implementations/java/Cldif.java flatten MODEL
java implementations/java/Cldif.java hash MODEL...
java implementations/java/Cldif.java conformance [SUITE]
```

`validate --json` prints the result protocol of
`conformance/schemas/result.schema.json`. With several models it
prints one result per line. `conformance` runs the suite with its own
runner, which follows the comparison rules in `conformance/README.md`.

### Results

- It passes all 126 conformance cases.
- Mutation checks: breaking the key order, the number format, the
  location of a cycle, the precedence of unknown over ambiguous, or
  the pruning of empty values each makes at least one case fail.
  Matching paths without regard to case fails only on file systems
  that ignore case, which is where those cases matter. CI runs the
  suite on macOS and Windows too.
- Differential fuzzing (below) over 18,000 random models found no
  disagreement with the reference validator.

### What it found

- Section 9.3 does not say whether the directories named before a
  `..` must exist (`missing/../nodes.cldif.json`). Both
  implementations normalize the path text first and accept it. The
  question is open as proposal P11.
- Nothing limits nesting depth. At 20,000 levels, the reference
  validator reports `json.parse-error` and this implementation accepts
  the file; with Python 3.11 the reference validator already gives up
  at 1000. That is proposal P12. It also led to fixing a crash in the
  reference validator's `hash` at about 1000 levels.

### Limits

- It supports only version 0.1, so, like the reference validator, it
  cannot reach `include.version-mismatch` (D42).
- It gives pointers for `schema.invalid`, but they are not always the
  same as the reference validator's. The spec allows that (12.3).
- It is not as independent as a second implementation by different
  people would be. It was written by the same AI model that wrote the
  reference validator, in a later session, working from the spec. The
  two may share blind spots in how they read the text. An
  implementation by someone else is still needed.

## `differential_fuzz.py`

Generates random multi-file models, runs both implementations on each,
and reports every model where they disagree on validity, errors,
warnings, the flattened model or the hash. About 60% of the models are
mostly valid, so that flattening and hashing get compared; the rest
mix in faults from every stage after parsing. Run it from the
repository root after setting up the Python environment:

```
.venv/bin/python implementations/differential_fuzz.py [COUNT] [SEED] [OUTDIR]
```

The exit status is 1 if there is any disagreement. CI runs 2000 models
with a fixed seed.
