"""Tokenize src/FORCES.txt into bin/FORCES.8xp for the TI-84 Plus CE.

Requires: pip install tivars
Usage:    python3 tools/build.py
"""
import os

from tivars.models import TI_84PCE
from tivars.types import TIProgram

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "src", "FORCES.txt")
OUT = os.path.join(ROOT, "bin", "FORCES.8xp")


def main():
    with open(SRC, encoding="utf-8") as f:
        source = f.read().strip("\n")

    prog = TIProgram(name="FORCES")
    prog.load_string(source, model=TI_84PCE)

    # Round-trip check: the tokens must turn back into exactly the same text,
    # otherwise something was tokenized wrong.
    back = prog.string()
    if back.strip() != source.strip():
        for i, (a, b) in enumerate(zip(source.splitlines(), back.splitlines()), 1):
            if a != b:
                raise SystemExit(f"round-trip mismatch on line {i}:\n  {a!r}\n  {b!r}")
        raise SystemExit("round-trip mismatch (line count)")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prog.save(OUT, model=TI_84PCE)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes, {len(prog.data)} bytes of tokens)")


if __name__ == "__main__":
    main()
