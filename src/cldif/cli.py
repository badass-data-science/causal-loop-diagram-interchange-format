"""The ``cldif`` command.

    cldif validate MODEL [--json]    validate a model from its root file
    cldif flatten MODEL              print the flattened model
    cldif hash MODEL                 print the model's identity
    cldif fmt [--check] FILE...      rewrite files in storage form
    cldif strip-provenance [--check] [--out DIR] MODEL
                                     remove provenance before sharing
    cldif conformance [SUITE]        run the conformance suite

Exit status: 0 on success, 1 if a model is invalid, a file is not in
storage form, a model still has provenance (with --check) or a
conformance case fails, 2 on a usage or I/O error.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__, jcs
from .conformance import run_suite
from .jsonload import LoadError, loads
from .strip import strip_provenance
from .validate import Result, validate


def _print_findings(result: Result) -> None:
    for label, findings in (("error", result.errors), ("warning", result.warnings)):
        for f in findings:
            where = f.file + (f"#{f.pointer}" if f.pointer else "")
            print(f"{label}: {f.code} at {where}: {f.message}")


def _cmd_validate(args: argparse.Namespace) -> int:
    result = validate(args.model)
    if args.json:
        print(jcs.serialize(result.to_json(), "  ", sort_keys=False))
    else:
        _print_findings(result)
        print("valid" if result.valid else "invalid")
        print(
            "Note: a valid model is internally consistent. Validation does not "
            "show that its links exist or that their polarities are right."
        )
    return 0 if result.valid else 1


def _cmd_flatten(args: argparse.Namespace) -> int:
    result = validate(args.model)
    if result.view is not None:
        print("cldif: a view has no flattened form; flatten its model instead", file=sys.stderr)
        return 2
    if not result.valid:
        _print_findings(result)
        return 1
    sys.stdout.write(jcs.storage_form(result.flattened))
    return 0


def _cmd_hash(args: argparse.Namespace) -> int:
    result = validate(args.model)
    if not result.valid:
        _print_findings(result)
        return 1
    print(result.hash)
    return 0


def _cmd_fmt(args: argparse.Namespace) -> int:
    status = 0
    for name in args.files:
        path = Path(name)
        raw = path.read_bytes()
        try:
            value = loads(raw)
        except LoadError as exc:
            print(f"{name}: {exc.code}: {exc.message}", file=sys.stderr)
            status = 2
            continue
        formatted = jcs.storage_form(value).encode("utf-8")
        if formatted == raw:
            continue
        if args.check:
            print(f"{name}: not in storage form")
            status = max(status, 1)
        else:
            path.write_bytes(formatted)
            print(f"{name}: reformatted")
    return status


def _count(n: int, noun: str) -> str:
    return f"{n} {noun}" + ("" if n == 1 else "s")


def _cmd_strip_provenance(args: argparse.Namespace) -> int:
    root = Path(args.model)
    stripped = strip_provenance(root)
    if not stripped.result.valid:
        _print_findings(stripped.result)
        print("invalid: provenance is stripped only from valid models")
        return 1
    if args.check:
        for norm, ptr in stripped.removed:
            print(f"provenance at {norm}#{ptr}")
        if stripped.removed:
            print(_count(len(stripped.removed), "provenance member") + " found")
            return 1
        print("no provenance found")
        return 0
    if args.out is not None:
        out_dir = Path(args.out)
        if out_dir.resolve() == root.parent.resolve():
            print("cldif: --out must not be the model's own directory", file=sys.stderr)
            return 2
        for norm, data in stripped.files.items():
            target = out_dir / norm
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data if data is not None else (root.parent / norm).read_bytes())
        written = out_dir / root.name
    else:
        for norm in stripped.changed:
            data = stripped.files[norm]
            assert data is not None
            (root.parent / norm).write_bytes(data)
        written = root
    for norm in stripped.changed:
        print(
            f"{norm}: provenance removed"
            if any(f == norm for f, _ in stripped.removed)
            else f"{norm}: hash pins updated"
        )
    removed = _count(len(stripped.removed), "provenance member")
    print(f"{removed} removed from {_count(len(stripped.changed), 'file')}")
    if args.out is not None:
        print(f"stripped copy written to {out_dir}")
    # Provenance is part of the flattened model, so the identity changes.
    after = validate(written)
    if after.flattened is None:  # pragma: no cover - stripping keeps a model valid
        _print_findings(after)
        return 1
    print("new model identity: " + jcs.sha256_id(after.flattened))
    return 0


def _cmd_conformance(args: argparse.Namespace) -> int:
    outcomes = run_suite(Path(args.suite))
    failed = [o for o in outcomes if not o.passed]
    skipped = sum(o.skipped for o in outcomes)
    for outcome in failed:
        print(f"FAIL {outcome.case_id}")
        for problem in outcome.problems:
            print(f"  {problem}")
    ran = len(outcomes) - skipped
    note = f", {skipped} skipped (features not supported yet)" if skipped else ""
    print(f"{ran - len(failed)} of {ran} cases passed{note}")
    return 1 if failed else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cldif", description="CLDIF reference tools")
    parser.add_argument("--version", action="version", version=f"cldif {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("validate", help="validate a model from its root file")
    p.add_argument("model")
    p.add_argument("--json", action="store_true", help="print the result protocol as JSON")
    p.set_defaults(func=_cmd_validate)

    p = sub.add_parser("flatten", help="print the flattened model in storage form")
    p.add_argument("model")
    p.set_defaults(func=_cmd_flatten)

    p = sub.add_parser("hash", help="print the model's identity (sha256 of the flattened model)")
    p.add_argument("model")
    p.set_defaults(func=_cmd_hash)

    p = sub.add_parser("fmt", help="rewrite files in storage form")
    p.add_argument("--check", action="store_true", help="report files not in storage form")
    p.add_argument("files", nargs="+")
    p.set_defaults(func=_cmd_fmt)

    p = sub.add_parser(
        "strip-provenance",
        help="remove provenance from every node and link of a model, before sharing it",
    )
    p.add_argument("model", help="the model's root file")
    p.add_argument("--check", action="store_true", help="only report provenance; change nothing")
    p.add_argument(
        "--out", metavar="DIR", help="write a stripped copy of the model's files to DIR instead"
    )
    p.set_defaults(func=_cmd_strip_provenance)

    p = sub.add_parser("conformance", help="run the conformance suite")
    p.add_argument("suite", nargs="?", default="conformance")
    p.set_defaults(func=_cmd_conformance)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        status: int = args.func(args)
        return status
    except (FileNotFoundError, OSError) as exc:
        print(f"cldif: {exc}", file=sys.stderr)
        return 2
