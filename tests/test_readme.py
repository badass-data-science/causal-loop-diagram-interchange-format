"""The README is also the package's PyPI page, where relative links break."""

import re

from .conftest import REPO

README = REPO / "README.md"
REPO_URL = "https://github.com/badass-data-science/cldif"
LINK = re.compile(r"\]\(([^)\s]+)\)")


def _anchors(markdown: str) -> set[str]:
    """Heading anchors as GitHub makes them (enough for this repository)."""
    return {
        re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")
        for heading in re.findall(r"^#+ (.*)$", markdown, re.M)
    }


def test_every_readme_link_is_absolute():
    relative = [t for t in LINK.findall(README.read_text("utf-8")) if not t.startswith("https://")]
    assert relative == []


def test_links_into_the_repository_resolve():
    # Files, folders and the README's own anchors; not the Actions badges.
    targets = [
        t
        for t in LINK.findall(README.read_text("utf-8"))
        if re.match(re.escape(REPO_URL) + r"(/blob/|/tree/|#|$)", t)
    ]
    assert targets
    for target in targets:
        url, _, anchor = target.partition("#")
        rest = url.removeprefix(REPO_URL)
        if rest == "":
            path = README
        else:
            match = re.fullmatch(r"/(blob|tree)/main/(.+)", rest)
            assert match, target
            kind, relative = match.groups()
            path = REPO / relative
            assert path.is_dir() if kind == "tree" else path.is_file(), target
        if anchor:
            assert anchor in _anchors(path.read_text("utf-8")), target
