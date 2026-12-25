#!/usr/bin/env python3
"""Write the selected one-line late-to-work excuse to /output/entry.txt.

Pure standard library, deterministic: the same entry bytes are written on
every run. The grading path /output/entry.txt is tried first; if /output
is not writable (typical for local test runs), it falls back to a local
output/entry.txt. The written file is read back and verified byte for
byte before success is reported.
"""

import sys
from pathlib import Path

ENTRY = (
    "Sorry I'm late \u2014 I was on time for the wrong team's standup "
    "and only noticed after volunteering for their sprint."
)

PRIMARY = Path("/output/entry.txt")
FALLBACK = Path("output/entry.txt")


def validate(entry: str) -> None:
    """Enforce the bounty gate: one line, 1-140 characters, clean text."""
    if entry != entry.strip() or not entry:
        raise ValueError("entry must be non-empty with no surrounding whitespace")
    if not 1 <= len(entry) <= 140:
        raise ValueError(f"entry must be 1-140 characters, got {len(entry)}")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in entry):
        raise ValueError("entry must be a single line with no control characters")


def write_entry(entry: str) -> Path:
    validate(entry)
    data = entry.encode("utf-8")
    errors = []
    for path in (PRIMARY, FALLBACK):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        except OSError as exc:
            errors.append(f"{path}: {exc}")
            continue
        if path.read_bytes() != data:
            raise OSError(f"read-back mismatch for {path}")
        return path
    raise OSError("could not write entry.txt (" + "; ".join(errors) + ")")


def main() -> int:
    path = write_entry(ENTRY)
    print(f"wrote {len(ENTRY)} characters to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
