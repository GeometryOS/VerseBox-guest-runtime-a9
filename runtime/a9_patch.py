#!/usr/bin/env python3
"""Apply a tracked patch to a pinned AOSP file and verify the result."""
import pathlib
import subprocess
import tarfile
import tempfile

RT = pathlib.Path(__file__).resolve().parent
UP = RT / "upstream"
ARCHIVE = RT / "downloads" / "bionic-..tar.gz"


def pinned_bytes(relative, tree_relative=None):
    """[relative] is the path inside the AOSP archive, [tree_relative] the path
    under runtime/upstream (the archive is extracted into a per-repo directory)."""
    if ARCHIVE.is_file():
        with tarfile.open(ARCHIVE) as archive:
            member = archive.extractfile(relative)
            if member is None:
                raise RuntimeError("pinned archive lacks " + relative)
            return member.read()
    tree = UP / (tree_relative or relative)
    if not tree.is_file():
        raise RuntimeError("pinned source missing: " + str(tree))
    return tree.read_bytes()


def apply(relative, patch_name, markers, original=None, tree_relative=None):
    """Patched text of [relative]. Every marker must survive, so a silent
    source refresh cannot hand the build an unpatched file."""
    if original is None:
        original = pinned_bytes(relative, tree_relative)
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
            # An already patched tree (local rebuild without the archive) makes
            # patch report a reversed patch. Accept it only when every marker
            # is present, so a partial application still fails loudly.
            text = original.decode("utf-8")
            if not all(marker in text for marker in markers):
                raise RuntimeError(relative + ": " + result.stderr.decode(errors="replace"))
            return text
        text = target.read_text(encoding="utf-8")
    missing = [marker for marker in markers if marker not in text]
    if missing:
        raise RuntimeError("%s patch lacks markers: %s" % (relative, ", ".join(missing)))
    return text
