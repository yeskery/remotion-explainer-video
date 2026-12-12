"""Local FFmpeg discovery and private working names on the destination volume."""
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
from uuid import uuid4


def binary(project, name, *, system_first=False):
    installed = shutil.which(name)
    if system_first and installed:
        return installed
    filename = name + (".exe" if os.name == "nt" else "")
    for candidate in (Path(project) / "node_modules" / "@remotion").glob("compositor-*/" + filename):
        if candidate.is_file():
            return str(candidate.resolve())
    if not installed:
        raise ValueError(f"Missing {name}. Set --project-root to the Remotion project or install FFmpeg.")
    return installed


@contextmanager
def staging_dir(parent):
    # A 0700 temp directory on Windows gives exported files an owner-only ACL.
    # Inherit project permissions so another account can open the published file.
    work = parent.resolve() / (".render-" + uuid4().hex)
    work.mkdir()
    try:
        yield work
    finally:
        for item in work.iterdir():
            item.unlink()
        work.rmdir()
