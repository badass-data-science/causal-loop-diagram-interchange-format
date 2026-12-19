# CLDIF conformance suite

Language-neutral test cases for CLDIF 0.1 validators, designed in
[conformance-suite-design.md](../docs/conformance-suite-design.md).
**Unstable until v0.1 is released.**

## Layout

- `index.json`: every case directory, sorted.
- `error-codes.json`: the registry of error and warning codes.
- `schemas/case.schema.json`: the shape of `case.json`.
- `schemas/result.schema.json`: the shape of an implementation's output.
- `cases/valid/…` and `cases/invalid/…`: one directory per case, with
  `case.json`, a `files/` directory (the case's closed set of files) and,
  for some valid cases, `expected/flattened.json`.

## Running it

With the Python reference validator:

```
cldif conformance conformance
```

Any implementation can take part by printing the result protocol (see
`schemas/result.schema.json`) for a case's root file, for example
`cldif validate --json conformance/cases/valid/minimal/files/model.cldif.json`,
and comparing it with `case.json`:

- `valid` must match.
- Single-fault cases: at least one error must be reported, and every
  reported error must match the expected one (code and file, plus
  pointer where the case gives one). Stopping at the first error passes.
- `multi-fault` cases: the reported errors must equal the expected set.
- Warnings, for cases expected to be valid: the reported warnings must
  equal `expect.warnings`. A missing `warnings` list means none. For
  invalid cases, warnings are compared only when listed (D43).
- `expect.flattened`: the output must equal that file as a JSON value.
- Messages are never compared.

## Coverage in v0.1

Valid cases: the minimal model, a self-loop, parallel links, includes
with a hash pin, diamond includes, empty values, and one case for each
warning. Invalid cases: one per v0.1 error code, plus extra cases for
the version and object checks of spec Section 3.3.

Not covered:

- `include.version-mismatch`: a validator that supports only one spec
  version reports `version.unsupported` first (spec 3.3), so no v0.1
  case can trigger it. The reference validator's own tests cover it
  (D42).
- Symbolic links leading outside the root directory: a case is a closed
  set of plain files, so each implementation tests this itself (D39).
