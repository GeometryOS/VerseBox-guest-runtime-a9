#!/usr/bin/env python3
"""Apply a tracked patch to a pinned AOSP file and verify the result."""
import pathlib
import subprocess
import tarfile
import tempfile

RT = pathlib.Path(__file__).resolve().parent
UP = RT / "upstream"
ARCHIVE = RT / "downloads" / "bionic-..tar.gz"


def pinned_bytes(relative):
    if ARCHIVE.is_file():
        with tarfile.open(ARCHIVE) as archive:
            member = archive.extractfile(relative)
            if member is None:
                raise RuntimeError("pinned archive lacks " + relative)
            return member.read()
    return (UP / relative).read_bytes()


def apply(relative, patch_name, markers, original=None):
    """Patched text of [relative]. Every marker must survive, so a silent
    source refresh cannot hand the build an unpatched file."""
    if original is None:
        original = pinned_bytes(relative)
    original = original.replace(b"\r\n", b"\n")
    with tempfile.TemporaryDirectory(prefix="a9-patch-") as temporary:
        work = pathlib.Path(temporary)
        target = work / relative.rsplit("/", 1)[-1]
        target.write_bytes(original)
        result = subprocess.run(
            ["patch", "--batch", "--forward", "--fuzz=0", "-p0", "-i", str(RT / patch_name)],
            cwd=work, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        if result.returncode != 0:
            raise RuntimeError(relative + ": " + result.stderr.decode(errors="replace"))
        text = target.read_text(encoding="utf-8")
    missing = [marker for marker in markers if marker not in text]
    if missing:
        raise RuntimeError("%s patch lacks markers: %s" % (relative, ", ".join(missing)))
    return text
