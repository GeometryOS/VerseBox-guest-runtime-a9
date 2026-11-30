#!/usr/bin/env python3
"""Regression test for the tracked A9 libc dexopt-skip patch."""
import importlib.util
import pathlib

RT = pathlib.Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("a9_patch", RT / "a9_patch.py")
PATCH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PATCH)

MARKERS = ("A10VM_SKIP_DEX2OAT", "a9vm_skip_dex2oat", "a9vm_trace_execvp", "_exit(0)")


def main():
    text = PATCH.apply(
        "libc/bionic/exec.cpp", "libc-exec-a9vm.patch", MARKERS,
        tree_relative="bionic/libc/bionic/exec.cpp",
    )
    skip = text.index("A10VM_SKIP_DEX2OAT")
    lookup = text.index("// Get the path we're searching.")
    if skip > lookup:
        raise SystemExit("dexopt skip must run before the PATH search")
    if "execvpe(" not in text or text.count("_exit(0)") != 1:
        raise SystemExit("dexopt skip shape changed")
    print("A9 libc dexopt-skip patch verified against pinned AOSP source")


if __name__ == "__main__":
    main()
