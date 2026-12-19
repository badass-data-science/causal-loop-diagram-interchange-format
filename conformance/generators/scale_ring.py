"""Generate the files of conformance case ``valid/scale-ring``.

Usage: python conformance/generators/scale_ring.py [OUTPUT]

Writes the root file in storage form to OUTPUT (default: the case's
``files/model.cldif.json``). The output is deterministic: there is no
randomness, so there is no seed. 2000 nodes ``v0000``-``v1999`` sit on
one ring of links ``r0000``-``r1999``; every 500th ring link is
negative (four in all, so the ring is reinforcing); every 10th node
has a chord ``cNNNN`` to the node 7 steps ahead. Loop ``R`` runs the
whole ring.
"""

from __future__ import annotations

import sys
from pathlib import Path

from cldif.jcs import storage_form

N = 2000
CASE = Path(__file__).resolve().parents[1] / "cases" / "valid" / "scale-ring"


def link(source: str, target: str, polarity: str) -> dict[str, str]:
    return {"source": source, "target": target, "polarity": polarity}


def model() -> dict[str, object]:
    ids = [f"v{i:04d}" for i in range(N)]
    ring = {
        f"r{i:04d}": link(ids[i], ids[(i + 1) % N], "-" if i % 500 == 0 else "+") for i in range(N)
    }
    chords = {f"c{i:04d}": link(ids[i], ids[(i + 7) % N], "+") for i in range(0, N, 10)}
    return {
        "cldif": "0.1",
        "nodes": {i: {"label": f"Variable {i[1:]}"} for i in ids},
        "links": {**ring, **chords},
        "loops": {"R": {"links": list(ring), "polarity": "reinforcing"}},
    }


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else CASE / "files" / "model.cldif.json"
    # Bytes, not text, so that Windows does not write CRLF line endings.
    out.write_bytes(storage_form(model()).encode("utf-8"))


if __name__ == "__main__":
    main()
