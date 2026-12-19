"""Include paths on disk (spec 9.3)."""

import os

import pytest

from cldif.files import DiskSource, NotFound, OutsideRoot, normalize


@pytest.mark.parametrize(
    "including, raw, expected",
    [
        ("model.cldif.json", "a.json", "a.json"),
        ("model.cldif.json", "./shared/../shared/a.json", "shared/a.json"),
        ("sub/x.json", "../a.json", "a.json"),
        ("sub/x.json", "b.json", "sub/b.json"),
    ],
)
def test_normalize(including, raw, expected):
    assert normalize(including, raw) == expected


@pytest.mark.parametrize(
    "including, raw",
    [
        ("model.cldif.json", "../a.json"),
        # climbs above the root and comes back: still outside (D39)
        ("model.cldif.json", "../root/a.json"),
        ("sub/x.json", "../../a.json"),
    ],
)
def test_normalize_outside_root(including, raw):
    with pytest.raises(OutsideRoot):
        normalize(including, raw)


def test_read_exact_name(tmp_path):
    (tmp_path / "shared").mkdir()
    (tmp_path / "shared" / "a.json").write_bytes(b"{}")
    assert DiskSource(tmp_path).read("shared/a.json") == b"{}"


def test_case_must_match_even_on_case_insensitive_file_systems(tmp_path):
    (tmp_path / "Shared").mkdir()
    (tmp_path / "Shared" / "A.json").write_bytes(b"{}")
    source = DiskSource(tmp_path)
    for wrong in ("shared/A.json", "Shared/a.json"):
        with pytest.raises(NotFound):
            source.read(wrong)


def test_missing_and_directory(tmp_path):
    (tmp_path / "dir").mkdir()
    source = DiskSource(tmp_path)
    for name in ("missing.json", "dir", "dir/missing.json"):
        with pytest.raises(NotFound):
            source.read(name)


def _symlink(target, link):
    try:
        os.symlink(target, link)
    except (OSError, NotImplementedError):
        pytest.skip("symbolic links are not available")


def test_symlink_leading_outside_is_refused(tmp_path):
    outside = tmp_path / "outside.json"
    outside.write_bytes(b"{}")
    root = tmp_path / "root"
    root.mkdir()
    _symlink(outside, root / "link.json")
    with pytest.raises(OutsideRoot):
        DiskSource(root).read("link.json")


def test_symlinked_directory_leading_outside_is_refused(tmp_path):
    (tmp_path / "elsewhere").mkdir()
    (tmp_path / "elsewhere" / "a.json").write_bytes(b"{}")
    root = tmp_path / "root"
    root.mkdir()
    _symlink(tmp_path / "elsewhere", root / "shared")
    with pytest.raises(OutsideRoot):
        DiskSource(root).read("shared/a.json")


def test_symlink_inside_root_is_followed(tmp_path):
    (tmp_path / "real.json").write_bytes(b"{}")
    _symlink(tmp_path / "real.json", tmp_path / "alias.json")
    assert DiskSource(tmp_path).read("alias.json") == b"{}"
