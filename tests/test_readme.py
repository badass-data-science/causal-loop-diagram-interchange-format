"""The README is also the package's PyPI page, where relative links break."""

import re

import pytest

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
    if not (REPO / ".git").exists():
        pytest.skip("needs a checkout of the repository; the sdist holds only part of it")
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


def _example(tmp_path, change=None):
    import json

    block = re.findall(r"```json\n(.*?)```", README.read_text("utf-8"), re.S)[0]
    model = json.loads(block)
    if change:
        change(model)
    path = tmp_path / "model.cldif.json"
    path.write_text(json.dumps(model), "utf-8")
    return path


def test_the_first_model_is_valid_as_shown(tmp_path, capsys):
    from cldif.cli import main

    assert main(["validate", str(_example(tmp_path))]) == 0
    first_lines = capsys.readouterr().out.splitlines()[:2]
    shown = README.read_text("utf-8").split("$ cldif validate model.cldif.json\n", 1)[1]
    assert shown.splitlines()[:2] == first_lines


def test_the_shown_error_is_what_the_validator_reports(tmp_path, capsys):
    from cldif.cli import main

    def flip(model):
        model["links"]["l4"]["polarity"] = "+"

    path = _example(tmp_path, flip)
    assert main(["validate", str(path)]) == 1
    error = capsys.readouterr().out.splitlines()[0]
    assert f"```\n{error}\ninvalid\n```" in README.read_text("utf-8")
