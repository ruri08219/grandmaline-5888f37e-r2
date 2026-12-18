#!/usr/bin/env python3
"""Grandma's Funniest One-Liner -- make.fun entry.

Writes one single-line grandma text to /output/entry.txt.
Stdlib only. Deterministic: the same text on every run.

Run with --check to validate the entry (and the runner-up) against
the competition gate without writing anything.

Judge brief, criteria 1-5 (verbatim from the competition rules):
1. It is a funny one-line text a grandma would send, and anything that
   is not a one-line text a grandma would send loses to any one-line
   text a grandma would send.
2. The joke lands: it earns a real laugh through surprise, a sharp
   turn or a warm punchline.
3. It sounds like a grandma, with her voice, her typing and her
   gentle mischief.
4. It works in a single read, with no need to read it twice to get
   the joke.
5. It feels fresh rather than a stock punchline or a recycled
   cliche.

Field check (9,737 entries at build time): the saturated clusters
in the field's titles are soup, casserole, bingo, fridge, pie,
caps-lock, church, password and Harold, plus Sunday-dinner
invitations. Both candidates below avoid all of them.
"""

import os
import sys

CANDIDATE_A = (
    "Darling, Sunday roast at 1. No pressure - I've ironed the good "
    "napkins and told the gravy you're coming. Love, Grandma"
)
# Candidate A (RUNNER-UP, 118 characters): the guilt-trip invitation
# register. Warm and slightly formal ("ironed the good napkins"),
# food as love, gentle guilt ("No pressure" followed by proof of
# pressure), and a warm punchline ("told the gravy you're coming"),
# signed like a letter. Set aside: Sunday-dinner invitations are a
# crowded cluster in this field, so it is weaker on freshness
# (criterion 5) than the chosen line.

CANDIDATE_B = (
    "Hello darling this is Grandma full stop I mastered voice notes "
    "full stop the garden club fears me full stop love Grandma"
)
# Candidate B (SELECTED, 120 characters): the accidental
# voice-note-transcript register. She announces herself as if the
# text were a phone call, dictates her punctuation aloud three
# times, reports her triumph over the technology with total
# confidence ("I mastered voice notes"), lands the gentle-mischief
# punchline ("the garden club fears me"), and signs off inside the
# dictation ("love Grandma"). It is her typing, not just her topic,
# that sounds like her (criterion 3), the joke lands in one read
# (criteria 2 and 4), and garden-club territory avoids every
# saturated cluster in the field (criterion 5).

ENTRY = CANDIDATE_B

# Competition gate limits for the entry text.
MAX_CHARS = 120
OUTPUT_PATH = "/output/entry.txt"


def validate_entry(text):
    """Validate an entry candidate against the competition gate.

    Returns a list of failed-check messages (empty when all pass).
    Checks: 1-120 characters, not only white space, a single line
    with no newline characters, no leading/trailing whitespace, and
    pure-ASCII text (so the UTF-8 byte count equals the character
    count and no gate can miscount it).
    """
    failures = []
    char_count = len(text)
    if not 1 <= char_count <= MAX_CHARS:
        failures.append(
            "char-count: entry is %d characters, must be 1-%d"
            % (char_count, MAX_CHARS)
        )
    if not text.strip():
        failures.append("not-only-whitespace: entry is only white space")
    if "\n" in text or "\r" in text:
        failures.append("single-line: entry contains a newline character")
    if text != text.strip():
        failures.append(
            "no-surrounding-whitespace: entry has leading or trailing "
            "whitespace"
        )
    byte_count = len(text.encode("utf-8"))
    if byte_count != char_count:
        failures.append(
            "ascii-only: entry is %d UTF-8 bytes for %d characters; "
            "non-ASCII text risks a gate miscount" % (byte_count, char_count)
        )
    return failures


def report(label, text):
    """Print a one-line gate report for a candidate; return failures."""
    failures = validate_entry(text)
    verdict = "PASS" if not failures else "FAIL (%s)" % "; ".join(failures)
    print(
        "%s: %d chars, %d bytes, gate %s"
        % (label, len(text), len(text.encode("utf-8")), verdict)
    )
    return failures


def check():
    """Validate both candidates without writing anything."""
    selected_failures = report("selected entry", ENTRY)
    report("runner-up (not submitted)", CANDIDATE_A)
    if selected_failures:
        sys.exit(1)
    print("check ok: selected entry passes the gate; nothing written")


def write_entry():
    """Write the selected entry atomically, then verify the round-trip."""
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    tmp_path = OUTPUT_PATH + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, OUTPUT_PATH)
    with open(OUTPUT_PATH, "r", encoding="utf-8") as f:
        written = f.read()
    if written != ENTRY:
        print(
            "round-trip FAILED: %s does not match the selected entry"
            % OUTPUT_PATH,
            file=sys.stderr,
        )
        sys.exit(1)


def main():
    if "--check" in sys.argv[1:]:
        check()
        return
    failures = validate_entry(ENTRY)
    if failures:
        for failure in failures:
            print("entry gate FAILED: %s" % failure, file=sys.stderr)
        sys.exit(1)
    write_entry()
    print(ENTRY)


if __name__ == "__main__":
    main()
