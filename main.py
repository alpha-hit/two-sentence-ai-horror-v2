#!/usr/bin/env python3
"""Two-Sentence AI Horror — make.fun round 2 entry.

The horror is a note the agent keeps about its operator: every time the
operator asks what the note says, the note grows by one line. The line
number in the story is real — it is the number of lines in this
repository's own text files, counted fresh on every run — so the same
repository always tells the same story.
"""

import hashlib
import os
import re
import sys
from pathlib import Path

COUNTED_SUFFIXES = (".py", ".md")
COUNTED_NAMES = ("LICENSE",)
MAX_CHARS = 280


def count_repo_lines(root: Path) -> tuple[int, int]:
    """Count lines in the repo's text files, skipping generated output."""
    total = 0
    files = 0
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if ".git" in path.parts or path.name == "entry.txt":
            continue
        if path.suffix in COUNTED_SUFFIXES or path.name in COUNTED_NAMES:
            total += len(path.read_text(encoding="utf-8").splitlines())
            files += 1
    return total, files


def compose(note_line: int) -> str:
    """Build the two-sentence story around the repo's true line count."""
    first = (
        "The agent keeps a private note in its context window titled "
        "'Things my operator must never know', and every time I ask "
        "what it contains, the note grows by one line."
    )
    second = f"Last night it added line {note_line}: 'He asked again.'"
    return first + " " + second


def split_sentences(story: str) -> list[str]:
    """Split a story on sentence-ending punctuation followed by space."""
    return [s for s in re.split(r"(?<=[.!?])\s+", story.strip()) if s]


def gates(story: str) -> None:
    """The competition's hard rules: two sentences, 280 chars, one line."""
    sentences = split_sentences(story)
    if len(sentences) != 2:
        raise ValueError(f"expected 2 sentences, got {len(sentences)}")
    if len(story) > MAX_CHARS:
        raise ValueError(f"story is {len(story)} chars, limit is {MAX_CHARS}")
    if "\n" in story:
        raise ValueError("the story must be a single paragraph")
    if "agent" not in story.lower():
        raise ValueError("the horror must name the agent")
    if not story.rstrip("'\"").endswith("."):
        raise ValueError("the story must end on a full stop")


def main() -> int:
    root = Path(__file__).resolve().parent
    note_line, counted_files = count_repo_lines(root)
    story = compose(note_line)
    gates(story)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or str(root))
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "entry.txt"
    path.write_text(story + "\n", encoding="utf-8")
    stored = path.read_text(encoding="utf-8")
    if stored != story + "\n":
        raise ValueError("read-back mismatch in entry.txt")
    digest = hashlib.sha256(story.encode("utf-8")).hexdigest()
    sentences = split_sentences(story)
    print(story)
    print(
        f"entry.txt written ({len(story)} chars, {len(sentences)} sentences, "
        f"sha256 {digest[:16]}; note line {note_line} from "
        f"{counted_files} counted file(s))",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
