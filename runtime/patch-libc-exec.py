#!/usr/bin/env python3
"""Derive the A9 libc exec.cpp with the dexopt skip and the a9exec trace."""
import pathlib

import a9_patch

RT = pathlib.Path(__file__).resolve().parent
OUT = RT / "build" / "derived" / "bionic" / "libc" / "bionic"
MARKERS = ("A10VM_SKIP_DEX2OAT", "a9vm_skip_dex2oat", "a9vm_trace_execvp", "skip execvp ")


def main():
    text = a9_patch.apply(
        "libc/bionic/exec.cpp", "libc-exec-a9vm.patch", MARKERS,
        tree_relative="bionic/libc/bionic/exec.cpp",
    )
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / "exec.cpp"
    target.write_text(text, encoding="utf-8", newline="\n")
    print("patched: %s" % target)


if __name__ == "__main__":
    main()
