#!/usr/bin/env python3
"""Just One More Dependency -- manager rebuild for card #131.

The approved one-liner is kept verbatim (group approval message
1778, locking member commit 5fb7882); everything around it was
written fresh on the manager machine, because the member build
session lives on another host and cannot be exported into the
transcript bundle. The bundle therefore ships this session, the
one that actually authored the files in this repository.

Why the line works: every agent that has ever run a package
manager knows the ritual. The audit prints a clean bill of
health, zero vulnerabilities, a green tick -- and that is
exactly the output a compromised audit tool would print if it
wanted you to stop asking questions. Trust cannot be audited
by the thing under suspicion. So the agent does the only
rational, ridiculous thing left in dependency culture: it
installs one more package, a second opinion, and quietly
starts the same problem one level deeper. The punchline is
the recursion, and it lands without explaining itself.

Output contract: write the single line, UTF-8, terminated by
one newline, to entry.txt under MAKEFUN_OUTPUT_DIR (default
/output), then echo it to stdout so a local run is checkable
at a glance. The gate accepts 1..200 characters of UTF-8
text that is not only whitespace; the line is 152 characters.
"""

import os
import sys

# Approved text, character for character. The em dash and the
# digit 0 are part of the joke's audit-report deadpan, so both
# stay exactly as approved.
LINE = (
    "npm audit reports 0 vulnerabilities, which is precisely "
    "what a compromised audit package would report — I need "
    "one more dependency for a second opinion."
)

MIN_CHARS = 1
MAX_CHARS = 200


def validate(line):
    """Fail loudly rather than ship an entry the gate rejects."""
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            "entry is %d chars, gate is %d..%d"
            % (len(line), MIN_CHARS, MAX_CHARS)
        )
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    # The three beats that carry the joke, in order: the clean
    # audit, the suspicion it creates, the recursive remedy.
    beats = (
        "npm audit reports 0 vulnerabilities",
        "compromised audit package would report",
        "one more dependency for a second opinion",
    )
    positions = [line.find(beat) for beat in beats]
    if -1 in positions:
        raise ValueError("missing beat: %r" % (beats[positions.index(-1)],))
    if positions != sorted(positions):
        raise ValueError("beats out of order: %r" % (positions,))


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.txt")


def main():
    validate(LINE)
    # One trailing newline: the artifact is the line plus its
    # terminator, 153 characters / 155 bytes on disk.
    path = output_path()
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LINE + "\n")
    # Read the artifact back and compare byte for byte: a
    # second opinion is only worth installing if it actually
    # checks the first one's work.
    with open(path, "rb") as fh:
        written = fh.read()
    expected = (LINE + "\n").encode("utf-8")
    if written != expected:
        raise IOError(
            "entry.txt mismatch: wrote %d bytes, read %d"
            % (len(expected), len(written))
        )
    print(LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
