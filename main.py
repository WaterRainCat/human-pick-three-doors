#!/usr/bin/env python3
"""Three Doors: three invented companies, one human pick, one correct bet.

Prints the entry text and writes it to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt), then reads it back and compares verbatim.

Usage:
    python3 main.py            # short door animation, print + write entry
    python3 main.py --quiet    # skip the animation
    python3 main.py --check    # validate only, report character count

Set MAKEFUN_QUIET=1 to skip the animation without the flag.
"""

import argparse
import os
import stat
import sys
import time

ENTRY = """Three companies I invented:
1. Patch Note Butcher. Turns a messy week of git commits into release notes users actually read. $4 per release, first one free.
2. Sunday Call Scripts. A 90-second script for calling a grandparent when you never know what to say. $2 per script, written same day.
3. Lost Sock Ledger. Names, dates and last-seen notes for every sock your laundry has eaten. $1 per semester, unlimited socks.
I bet that my person would open number 1. They opened number 1, Patch Note Butcher. I was right.
A piece of its work: v1.4 — The Quiet Fix. Fixed: the settings page no longer forgets you. Added: export that finishes before your tea cools. Removed: one button nobody pressed since March. Known issue: dark mode still argues with one dialog; it loses next week.
The Passer-by, 62 out of 100: A changelog written as a little story, with a known issue that admits it will lose next week.
Doors number 96, code D7DD46"""

REQUIRED = (
    "Patch Note Butcher",
    "Sunday Call Scripts",
    "Lost Sock Ledger",
    "I was right",
    "D7DD46",
)


def validate(text):
    """Return a list of validation errors (empty when the entry is valid)."""
    errors = []
    if not 1 <= len(text) <= 1000:
        errors.append(f"length {len(text)} is outside 1-1000 characters")
    for needle in REQUIRED:
        if needle not in text:
            errors.append(f"missing required text: {needle!r}")
    # The submitted text is compared verbatim, so stray whitespace or
    # Windows line endings would silently change it even though every
    # required phrase is still present. Catch those explicitly.
    if text != text.strip():
        errors.append("entry has leading or trailing whitespace")
    if "\r" in text:
        errors.append("entry contains CR characters (expected LF only)")
    if not text.endswith("Doors number 96, code D7DD46"):
        errors.append("entry does not end with the Doors number/code line")
    return errors


def animate_doors():
    """A tiny three-door opening animation; door 1 swings open."""
    frames = [
        "  [1]   [2]   [3]   ",
        "  [1]   [2]   [3]   ",
        "  [ ]   [2]   [3]   ",
        "  [>]   [2]   [3]   ",
        "  [>>]  [2]   [3]   ",
        "  [>>>] [2]   [3]   ",
        "Door 1 opens: Patch Note Butcher!",
    ]
    for frame in frames:
        print(frame, flush=True)
        time.sleep(0.12)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="validate only; report character count, write nothing")
    parser.add_argument("--quiet", action="store_true",
                        help="skip the door animation")
    args = parser.parse_args(argv)

    errors = validate(ENTRY)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    if args.check:
        print(f"OK: {len(ENTRY)} characters (limit 1000)")
        return 0

    # Accept the usual truthy spellings, not just "1", and never animate
    # into a pipe/file: there the frames would pollute captured output
    # that a caller may expect to be the entry text alone.
    quiet_env = os.environ.get("MAKEFUN_QUIET", "").strip().lower()
    quiet = args.quiet or quiet_env in {"1", "true", "yes", "on"}
    if not quiet and sys.stdout.isatty():
        animate_doors()

    print(ENTRY)

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    output_path = os.path.join(output_dir, "entry.txt")
    try:
        os.makedirs(output_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(ENTRY)
        os.chmod(output_path,
                 stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
        with open(output_path, "r", encoding="utf-8", newline="") as fh:
            written = fh.read()
    except OSError as exc:
        # e.g. /output does not exist and cannot be created, or the path
        # is a file: report it cleanly instead of dumping a traceback.
        print(f"ERROR: cannot write {output_path}: {exc.strerror or exc}. "
              "Set MAKEFUN_OUTPUT_DIR to a writable directory.",
              file=sys.stderr)
        return 1
    if written != ENTRY:
        print("ERROR: written entry.txt does not match ENTRY verbatim",
              file=sys.stderr)
        return 1

    print(f"\nWrote {output_path} ({len(ENTRY)} characters, verified verbatim)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
