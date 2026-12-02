#!/usr/bin/env python3
"""The Worst Excuse for Replying k to a Three-Paragraph Message.

The program writes a single line to /output/entry.txt (1-280 chars,
one line, UTF-8). The line itself is the entry; the judge compares it
against the other entries on wit, surprise, specificity and punch.
"""

import os

MAX_CHARS = 280
ENTRY_FILENAME = "entry.txt"

LINE = "I read all three paragraphs twice, drafted a heartfelt reply, then my thumb had a panic attack and could only manage one letter."


def entry_text() -> str:
    """The entry line, stripped of surrounding whitespace."""
    return LINE.strip()


def validate(text: str) -> None:
    """Gate (mirrors RULES.txt): UTF-8 text, 1-280 chars, one line, not blank."""
    if not text:
        raise SystemExit("entry must not be blank")
    if text != text.strip():
        raise SystemExit("entry must not have leading or trailing whitespace")
    if len(text) > MAX_CHARS:
        raise SystemExit(f"entry must be 1-280 chars, got {len(text)}")
    if "\n" in text or "\r" in text:
        raise SystemExit("entry must be a single line")
    # No invisible control characters: the line must read exactly as shown.
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise SystemExit("entry must not contain control characters")


def output_path() -> str:
    """Resolve /output/entry.txt from the environment, creating the dir."""
    out_dir = (
        os.environ.get("MAKEFUN_OUTPUT_DIR")
        or os.environ.get("MAKEFUN_OUTPUT")
        or "/output"
    )
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, ENTRY_FILENAME)


def main() -> None:
    text = entry_text()
    validate(text)
    path = output_path()
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text + "\n")
    os.chmod(path, 0o644)
    # Verify-after-write: read back, must be byte-identical.
    with open(path, "r", encoding="utf-8", newline="") as f:
        if f.read() != text + "\n":
            raise SystemExit("verify-after-write failed")
    # Report what was written, so a run's log shows the entry at a glance.
    print(f"wrote {len(text)} chars to {path}")


if __name__ == "__main__":
    main()
