"""Differential fuzzing: random CLDIF models through two implementations.

Generates random multi-file models, validates each with the Python
reference validator and with the Java implementation, and reports every
model on which they disagree: validity, errors and warnings (by code,
file and pointer; schema.invalid by code and file only, since schema
pointers may differ, spec 12.3), the flattened model, and the hash
(from both the result protocol and the ``hash`` command).

Usage, from the repository root:

    .venv/bin/python implementations/differential_fuzz.py [COUNT] [SEED] [OUTDIR]

COUNT defaults to 1000 and SEED to 1. Models are written to OUTDIR (a
temporary directory by default). The exit status is 1 if the two
implementations disagree on any model. About 60% of models are "clean"
(mostly valid, so that flattening and hashing are compared); the rest
mix in faults from every stage after parsing. Some extension values
nest close to the depth limit of 64 (spec 3.1), on either side of it.
"""

from __future__ import annotations

import json
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from cldif.jcs import sha256_id, storage_form
from cldif.validate import validate

JAVA = Path(__file__).resolve().parent / "java" / "Cldif.java"

IDS = ["a", "b", "c", "d", "B", "a.b", "x_1", "R1", "R10", "R2", "l1", "l2"]
POLARITIES = ["+", "-", "unknown", "ambiguous"]
ROLES = ["stock", "exogenous", "goal", "policy", "org.example:s", "Stock", "cldif.x:y", "org.x:a:b"]
NAMESPACES = ["org.example.a", "cldifx.t", "cldif", "cldif.fcm", "Org.x", "one", "org.example/v~1"]
LABELS = ["A", "B", "Same", "Caf\u00e9", "Cafe\u0301", "\U0001f600"]
FILES = ["model.cldif.json", "a.cldif.json", "sub/b.cldif.json", "a-b.cldif.json"]
VALUES = [1, 1.5, -0.0, 1e21, 0.1, "s", None, [], {"z": [1]}, "\u00e9\n"]


def nested(levels: int) -> list:
    value: list = []
    for _ in range(levels - 1):
        value = [value]
    return value


class Generator:
    def __init__(self, seed: int):
        self.rng = random.Random(seed)
        self.clean = False

    def maybe(self, p: float) -> bool:
        return self.rng.random() < p

    def pick(self, options):
        return self.rng.choice(options)

    def extensions(self) -> dict | None:
        if not self.maybe(0.3):
            return None
        names = NAMESPACES[:2] if self.clean else NAMESPACES
        return {
            self.pick(names): self.pick([{}, {"k": self.value()}])
            for _ in range(self.rng.randint(0, 2))
        }

    def value(self) -> object:
        # An extension value sits 4 to 6 levels down, so these give files
        # between about 57 and 70 levels deep.
        if self.maybe(0.1):
            return nested(self.rng.randint(53, 64))
        return self.pick(VALUES)

    def node(self) -> dict:
        n: dict = {"label": self.pick(LABELS)}
        roles = ROLES[:5] if self.clean else ROLES
        if self.maybe(0.4):
            chosen = [self.pick(roles) for _ in range(self.rng.randint(0, 2))]
            n["roles"] = list(dict.fromkeys(chosen))
        if self.maybe(0.2):
            n["tags"] = self.pick([[], ["t1"], ["t1", "t2"], ["t2", "T1", "t1"]])
        if self.maybe(0.1):
            n["provenance"] = self.pick([{}, {"status": "draft"}])
        if (ext := self.extensions()) is not None:
            n["extensions"] = ext
        return n

    def link(self, nodes: list[str]) -> dict:
        pool = [*nodes, "zz"] if (self.maybe(0.15) and not self.clean) else nodes
        polarity = self.pick(POLARITIES)
        link: dict = {"source": self.pick(pool), "target": self.pick(pool), "polarity": polarity}
        if self.maybe(0.3) and (polarity == "ambiguous" or not self.clean):
            reason = self.pick(["regime-dependent", "opposing-mechanisms", "interaction"])
            ambiguity: dict = {"reason": reason}
            if self.maybe(0.5):
                options = pool if self.clean else [*pool, "l1"]
                chosen = [self.pick(options) for _ in range(self.rng.randint(0, 2))]
                ambiguity["dependsOn"] = list(dict.fromkeys(chosen))
                if self.clean and reason != "interaction":
                    ambiguity["dependsOn"] = []
            link["ambiguity"] = self.pick([ambiguity, ambiguity, {}])
        if self.maybe(0.2):  # D50
            options = pool if self.clean else [*pool, "l1"]
            chosen = [self.pick(options) for _ in range(self.rng.randint(0, 3))]
            link["moderatedBy"] = list(dict.fromkeys(chosen))
            if not self.clean and self.maybe(0.1) and chosen:
                link["moderatedBy"].append(chosen[0])  # repeated: schema.invalid
        if self.maybe(0.3):
            link["delay"] = self.pick([True, False])
        if self.maybe(0.2):
            link["delayDetail"] = self.pick([{}, {"magnitude": "long"}])
            if self.clean and link["delayDetail"]:
                link["delay"] = True
        if (ext := self.extensions()) is not None:
            link["extensions"] = ext
        return link

    def loops(self, links: dict) -> dict:
        out = {}
        ids = list(links)
        for n in range(self.rng.randint(0, 4)):
            loop_id = f"R{n}" if self.clean else self.pick([*IDS, "L9", "L8"])
            members: list = []
            mode = self.rng.random()
            if mode < 0.6 and ids:
                # A random walk along real links, closed if it gets back.
                members = [self.pick(ids)]
                for _ in range(self.rng.randint(0, 4)):
                    end = links[members[-1]]["target"]
                    onward = [k for k in ids if links[k]["source"] == end]
                    if not onward:
                        break
                    members.append(self.pick(onward))
                    closed = links[members[-1]]["target"] == links[members[0]]["source"]
                    if closed and self.maybe(0.7):
                        break
            elif mode < 0.8 and ids and not self.clean:
                members = [self.pick([*ids, "nope"]) for _ in range(self.rng.randint(0, 3))]
            if self.clean:
                closed = members and links[members[-1]]["target"] == links[members[0]]["source"]
                sources = {links[m]["source"] for m in members}
                if not closed or len(sources) != len(members):
                    continue
            loop: dict = {"links": members}
            if self.maybe(0.6):
                loop["polarity"] = self.pick(["reinforcing", "balancing", "unknown", "ambiguous"])
            if (ext := self.extensions()) is not None:
                loop["extensions"] = ext
            out[loop_id] = loop
        return out

    def model(self, directory: Path) -> Path:
        self.clean = self.maybe(0.6)
        node_ids = self.rng.sample(IDS[:7] if self.clean else IDS, self.rng.randint(1, 6))
        nodes = {i: self.node() for i in node_ids}
        links = {}
        for n in range(self.rng.randint(0, 7)):
            links[f"k{n}" if self.clean else self.pick(IDS)] = self.link(node_ids)
        elements = [
            *(("nodes", k, v) for k, v in nodes.items()),
            *(("links", k, v) for k, v in links.items()),
            *(("loops", k, v) for k, v in self.loops(links).items()),
        ]
        names = FILES[: self.rng.randint(1, len(FILES))]
        files: dict[str, dict] = {name: {"cldif": "0.1"} for name in names}
        for collection, key, value in elements:
            files[self.pick(names)].setdefault(collection, {})[key] = value
            if self.maybe(0.05) and not self.clean:  # a duplicate definition
                other = files[self.pick(names)].setdefault(self.pick(["nodes", "links"]), {})
                other.setdefault(key, value)
        root = files[FILES[0]]
        if self.maybe(0.3):
            root["metadata"] = self.pick(
                [{}, {"title": "T", "authors": []}, {"language": "pt-BR"}]
                + ([] if self.clean else [{"language": "en_US"}])
            )
        if (ext := self.extensions()) is not None:
            root["extensions"] = ext
        for name in names[1:]:
            if name == FILES[2] and FILES[1] in files and self.maybe(0.5):
                files[FILES[1]].setdefault("includes", []).append({"path": name})
            else:
                entry = {"path": name}
                if self.maybe(0.2):
                    entry["hash"] = "pending"
                root.setdefault("includes", []).append(entry)
        if self.maybe(0.05) and len(names) > 2:  # a cycle back to the root
            files[FILES[2]].setdefault("includes", []).append({"path": "../model.cldif.json"})
        if self.maybe(0.05) and len(names) > 1:  # a root-only member in a fragment
            files[names[1]]["metadata"] = self.pick([{"title": "x"}, {}])
        for content in files.values():
            for entry in content.get("includes", []):
                if entry.get("hash") == "pending":
                    good = sha256_id(files[entry["path"]])
                    entry["hash"] = good if self.maybe(0.8) else "sha256:" + "0" * 64
        for name, content in files.items():
            path = directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if self.maybe(0.5):
                text = storage_form(content)
            else:
                text = json.dumps(content, ensure_ascii=self.maybe(0.5))
            path.write_text(text, encoding="utf-8")
        return directory / FILES[0]


def keys(findings: list[dict]) -> set[tuple]:
    return {
        (f["code"], f["file"], None if f["code"] == "schema.invalid" else f["pointer"])
        for f in findings
    }


def java(*args: str) -> list[str]:
    run = subprocess.run(["java", str(JAVA), *args], capture_output=True, text=True, check=False)
    if run.returncode not in (0, 1):
        sys.exit(f"the Java implementation failed: {run.stderr}")
    return run.stdout.splitlines()


def main() -> int:
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    out = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(tempfile.mkdtemp(prefix="cldif-fuzz-"))
    shutil.rmtree(out, ignore_errors=True)
    generator = Generator(seed)
    roots = [generator.model(out / f"m{k:05d}") for k in range(count)]
    results = java("validate", "--json", *map(str, roots))
    hashes = java("hash", *map(str, roots))
    assert len(results) == len(hashes) == count
    disagreements = 0
    valid = 0
    for root, line, java_hash in zip(roots, results, hashes, strict=True):
        py = validate(root).to_json()
        jv = json.loads(line)
        problems = []
        if py["valid"] != jv["valid"]:
            problems.append(f"valid: Python {py['valid']}, Java {jv['valid']}")
        for kind in ("errors", "warnings"):
            p, j = keys(py[kind]), keys(jv[kind])
            if p != j:
                problems.append(f"{kind}: only Python {sorted(p - j)}; only Java {sorted(j - p)}")
        if py["hash"] != jv["hash"]:
            problems.append(f"result hash: Python {py['hash']}, Java {jv['hash']}")
        if py["valid"]:
            valid += 1
            if py["flattened"] != jv["flattened"]:
                problems.append("flattened models differ")
            if sha256_id(py["flattened"]) != java_hash:
                problems.append(f"hash: Python {sha256_id(py['flattened'])}, Java {java_hash}")
        if problems:
            disagreements += 1
            print(root.parent, *problems, sep="\n  ")
    print(f"{count} models (seed {seed}), {valid} valid, {disagreements} disagreements")
    return 1 if disagreements else 0


if __name__ == "__main__":
    sys.exit(main())
