#!/usr/bin/env python3
"""Regression test for the tracked A9 direct-execution linker patch."""
import importlib.util
import tarfile
from pathlib import Path

RT = Path(__file__).resolve().parent
ARCHIVE = RT / "downloads" / "bionic-..tar.gz"
SPEC = importlib.util.spec_from_file_location("patch_linker_a9", RT / "patch-linker-a9.py")
PATCHER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PATCHER)


def main():
    if ARCHIVE.is_file():
        with tarfile.open(ARCHIVE) as archive, archive.extractfile("linker/linker_main.cpp") as source:
            original = source.read()
    else:
        original = (PATCHER.UP / "linker_main.cpp").read_bytes()
    patched = PATCHER.patched_linker_main(original)
    required = (
        "getauxval(AT_ENTRY) == reinterpret_cast<uintptr_t>(&_start)",
        "load_direct_executable(exe_to_load)",
        "getauxval(AT_BASE) == 0",
        "reinterpret_cast<ElfW(Addr)*>(args.argv)[-1] = args.argc;",
        "A10VM direct execution requires an absolute path",
    )
    missing = [marker for marker in required if marker not in patched]
    if missing:
        raise SystemExit("direct-execution contract missing: " + ", ".join(missing))
    if "This is %s, the helper program for dynamic executables." in patched:
        raise SystemExit("stock helper-only behavior is still present")
    print("A9 direct-execution patch verified against pinned AOSP source")


if __name__ == "__main__":
    main()
