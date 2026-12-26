# Other implementations

The Python package in `src/cldif/` is the reference validator. This
directory holds a second implementation, used to test the
specification itself, and a tool that compares the two.

## `java/Cldif.java`

A complete CLDIF validator in one Java file, with no dependencies,
for 0.1 and the 0.2 working draft. It covers every stage, flattening
and hashing, and view documents. It was written from the prose
specification (`docs/spec/cldif-0.1.md`, and Section 14 of
`docs/spec/cldif-0.2.md` for views), not translated from the Python. It has its own strict JSON parser, its own RFC 8785
serializer and number formatting, and its own include resolution, and
it checks the schema rules by hand from the spec's member tables,
without the JSON Schema. If two separate readings of the text agree
on every case, the text is clear enough to implement. Where they
disagree, the spec or the suite has a gap.

It needs Java 21 or later. No build step:

```
java implementations/java/Cldif.java validate [--json] MODEL_OR_VIEW...
java implementations/java/Cldif.java flatten MODEL
java implementations/java/Cldif.java hash MODEL_OR_VIEW...
java implementations/java/Cldif.java conformance [SUITE]
```

`validate --json` prints the result protocol of
`conformance/schemas/result.schema.json`. With several models it
prints one result per line. `conformance` runs the suite with its own
runner, which follows the comparison rules in `conformance/README.md`.

### Static analysis

CI compiles the file with `javac -Xlint:all -Werror` and with
[Error Prone](https://errorprone.info/), which runs inside `javac` and
reports likely bugs. Any warning from either fails the build. To run
Error Prone locally (JDK 21 or later, and curl):

```
sh implementations/java/error-prone.sh
```

The script downloads two pinned jars from Maven Central into
`build/error-prone/` and checks their SHA-256 digests before use. It
runs Error Prone's default checks, except `DefaultPackage`: the file
has no package because it is meant for the Java source launcher.

### Results

- It passes all 198 conformance cases, and gives the expected hash
  for every valid one and the expected selection for every valid
  view.
- Mutation checks: breaking the key order, the number format, the
  location of a cycle, the precedence of unknown over ambiguous, or
  the pruning of empty values each makes at least one case fail. So
  does moving the nesting limit one level either way.
  Matching paths without regard to case fails only on file systems
  that ignore case, which is where those cases matter. CI runs the
  suite on macOS and Windows too.
- Differential fuzzing (below) found no disagreement with the
  reference validator: 18,000 random models before decisions D44–D47,
  and 23,000 after, including files on both sides of the nesting
  limit. After views were added, 3,000 models and about 1,300 views
  (three seeds) gave none either.

### What it found

Writing it raised four questions, settled as D44–D47:

- Section 9.3 did not say whether the directories named before a
  `..` must exist (`missing/../nodes.cldif.json`). Both
  implementations normalized the path text first and accepted it.
  D44 makes that the rule.
- Nothing limited nesting depth. At 20,000 levels, the reference
  validator reported `json.parse-error` and this implementation
  accepted the file; with Python 3.11 the reference validator already
  gave up at 1000. D45 sets a limit of 64 levels, reported as
  `json.too-deep`. The question also led to fixing a crash in the
  reference validator's `hash` at about 1000 levels.
- D46 says what a validator that reports every error reports for
  several include cycles, pins on broken files and duplicated IDs.
- D47 adds expected model hashes to the conformance cases.

Adding views (0.2) found one gap, in the reference validator rather
than the spec: Sections 14.2 and 14.7 apply Section 10 to a view's
`extensions` objects, so their namespaces must be checked, but the
Python validator did not check them. Section 14.1 now says so
explicitly, and the case `invalid/view-extension-invalid-namespace`
covers it.

### Limits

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
warnings, the flattened model or the hash. Model files declare 0.1 or
0.2, sometimes mixed. About 40% of models also get a view, validated
as a root of its own, whose selection is compared too; views are made
mostly of clean models, so that their checks are reached. About 60% of the models are
mostly valid, so that flattening and hashing get compared; the rest
mix in faults from every stage after parsing. Some extension values
nest close to the depth limit, on either side of it. Run it from the
repository root after setting up the Python environment:

```
.venv/bin/python implementations/differential_fuzz.py [COUNT] [SEED] [OUTDIR]
```

The exit status is 1 if there is any disagreement. CI runs 2000 models
with a fixed seed.
