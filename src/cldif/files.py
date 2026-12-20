"""Reading included files from disk (spec 9.3).

Include paths are resolved from their text alone: a ``..`` that would
climb above the root directory leaves it, even if later segments come
back (D39). On disk, every segment must match the stored name exactly,
including case, even on file systems that ignore case (D40), and no
symbolic link may lead outside the root directory (D39).
"""

from __future__ import annotations

import os
from pathlib import Path


class OutsideRoot(Exception):
    """The path leaves the root directory (``include.outside-root``)."""


class NotFound(Exception):
    """No file has exactly this path (``include.not-found``)."""


class Unreadable(Exception):
    """The file, or a directory on its path, exists but cannot be read
    (``include.unreadable``, D54)."""


def normalize(including: str, raw: str) -> str:
    """Normalize an include path against the including file's path.

    Both are relative to the root directory and use ``/``. Raises
    ``OutsideRoot`` if a ``..`` would climb above the root directory.
    """
    segments = including.split("/")[:-1] + raw.split("/")
    out: list[str] = []
    for segment in segments:
        if segment in ("", "."):
            continue
        if segment == "..":
            if not out:
                raise OutsideRoot(raw)
            out.pop()
        else:
            out.append(segment)
    return "/".join(out)


def _within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return False
    return True


class DiskSource:
    """Files under a root directory on disk."""

    def __init__(self, root_dir: Path):
        self.root_dir = Path(root_dir)
        self._real_root = self.root_dir.resolve()

    def read(self, norm: str) -> bytes:
        """Read the file at a normalized path.

        Raises ``NotFound``, ``Unreadable`` or ``OutsideRoot``.
        """
        current = self.root_dir
        for segment in norm.split("/"):
            try:
                names = os.listdir(current)
            except (FileNotFoundError, NotADirectoryError):
                raise NotFound(norm) from None
            except OSError:
                raise Unreadable(norm) from None
            if segment not in names:  # exact, case-sensitive comparison
                raise NotFound(norm)
            current = current / segment
            if current.is_symlink() and not _within(current.resolve(), self._real_root):
                raise OutsideRoot(norm)
        if not _within(current.resolve(), self._real_root):
            raise OutsideRoot(norm)
        if not current.is_file():
            raise NotFound(norm)
        try:
            return current.read_bytes()
        except OSError:
            raise Unreadable(norm) from None
