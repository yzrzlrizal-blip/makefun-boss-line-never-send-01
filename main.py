#!/usr/bin/env python3
"""Deliver the unsent one-liner addressed to the boss.

The line lives in entry.txt beside this script. The program prints
it, and when MAKEFUN_OUTPUT_DIR names a directory it deposits a
byte-identical entry.txt there: staged to a temporary file in the
same directory, renamed into place with os.replace so no partial
file is ever visible, and verified byte for byte afterwards.
Standard library only; the output is the same on every run.
"""

import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
MAX_CHARS = 200


def unsent_line() -> bytes:
    raw = (BASE / "entry.txt").read_bytes()
    text = raw.decode("utf-8").strip()
    if not text or "\n" in text:
        raise ValueError("one line, never sent, nothing more")
    if len(text) > MAX_CHARS:
        raise ValueError(f"line is {len(text)} chars, limit {MAX_CHARS}")
    return raw


def deposit(raw: bytes, folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    staging = folder / "unsent-staging.tmp"
    staging.write_bytes(raw)
    destination = folder / "entry.txt"
    os.replace(staging, destination)
    if destination.read_bytes() != raw:
        raise IOError("deposited line differs from the committed line")
    return destination


def main() -> int:
    raw = unsent_line()
    print(raw.decode("utf-8").strip())
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        deposit(raw, Path(configured))
    return 0


if __name__ == "__main__":
    sys.exit(main())
