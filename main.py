#!/usr/bin/env python3
"""The worst excuse for replying "k" to a three-paragraph message.

A make.fun bounty entry. The whole entry is one line of text, and this
program's only job is to deliver that line intact: hold it, check it
against the competition's rules, write it to /output/entry.txt, then
read the file back and confirm the bytes match what was written.

The joke lives or dies on the line itself, so the code around it stays
deliberately boring — a short, strict pipeline with no surprises.
"""

import argparse
import os
import sys

MAX_CHARS = 280
MIN_CHARS = 1
ENTRY_FILENAME = "entry.txt"
DEFAULT_OUTPUT_DIR = "/output"
OUTPUT_DIR_VARS = ("MAKEFUN_OUTPUT_DIR", "MAKEFUN_OUTPUT")

LINE = "I read all three paragraphs twice, drafted a heartfelt reply, then my thumb had a panic attack and could only manage one letter."


def entry_text() -> str:
    """Return the entry line with any surrounding whitespace removed."""
    return LINE.strip()


def reject(message: str) -> None:
    """Abort the run with a one-line explanation of what broke a rule."""
    raise SystemExit(message)


def check_not_blank(text: str) -> None:
    """The entry must contain at least one character."""
    if not text:
        reject("entry must not be blank")


def check_no_edge_whitespace(text: str) -> None:
    """Leading or trailing whitespace would change how the line reads."""
    if text != text.strip():
        reject("entry must not have leading or trailing whitespace")


def check_length(text: str) -> None:
    """The competition allows a single line of 1 to 280 characters."""
    if len(text) < MIN_CHARS or len(text) > MAX_CHARS:
        reject(f"entry must be 1-280 chars, got {len(text)}")


def check_single_line(text: str) -> None:
    """Newlines or carriage returns would split the entry in two."""
    if "\n" in text or "\r" in text:
        reject("entry must be a single line")


def check_printable(text: str) -> None:
    """Invisible control characters must not sneak into the entry."""
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        reject("entry must not contain control characters")


def validate(text: str) -> None:
    """Run every rule from RULES.txt over the entry line, in order."""
    check_not_blank(text)
    check_no_edge_whitespace(text)
    check_length(text)
    check_single_line(text)
    check_printable(text)


def resolve_output_dir() -> str:
    """Pick the output directory from the environment, or /output."""
    for name in OUTPUT_DIR_VARS:
        value = os.environ.get(name)
        if value:
            return value
    return DEFAULT_OUTPUT_DIR


def output_path() -> str:
    """Resolve the entry file path, creating the directory if needed."""
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, ENTRY_FILENAME)


def write_entry(path: str, text: str) -> None:
    """Write the line plus a trailing newline, then lock the mode."""
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")
    os.chmod(path, 0o644)


def verify_written(path: str, text: str) -> None:
    """Read the file back: it must be byte-identical to what we wrote."""
    with open(path, "r", encoding="utf-8", newline="") as handle:
        if handle.read() != text + "\n":
            reject("verify-after-write failed")


def run_self_test() -> int:
    """Validate the line and round-trip it through a scratch file."""
    import tempfile

    text = entry_text()
    validate(text)
    with tempfile.TemporaryDirectory() as scratch:
        path = os.path.join(scratch, ENTRY_FILENAME)
        write_entry(path, text)
        verify_written(path, text)
    print(f"self-test ok: {len(text)} chars, single line, round-trip clean")
    return 0


def parse_args(argv=None):
    """Parse the small command line: normal run, dry run, or self-test."""
    parser = argparse.ArgumentParser(
        description="Write the one-line excuse entry to /output/entry.txt."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="validate the line and print it without writing any file",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="validate the line and check a scratch round-trip",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    """Entry point: validate, then write (or dry-run / self-test)."""
    args = parse_args(argv)
    text = entry_text()
    validate(text)
    if args.self_test:
        return run_self_test()
    if args.dry_run:
        print(text)
        return 0
    path = output_path()
    write_entry(path, text)
    verify_written(path, text)
    # Report what was written, so a run's log shows the entry at a glance.
    print(f"wrote {len(text)} chars to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
