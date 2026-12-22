"""Write a one-line upgraded-egg breakfast idea to entry.txt.

The line was chosen by drafting five candidates (chili-crisp fried egg,
pesto fried egg, cheddar-skirt egg, brown-butter scramble, and a
soy-caramel fried egg) and duelling them pairwise on instant craving,
simplicity, flavour punch, and whether the single addition feels smart
rather than gratuitous. The chili-crisp version won: swapping the
cooking oil for one spoonful of chili crisp is a single, simple move
that delivers heat, garlic, and crunch while the egg itself stays
recognisable, with lacy frizzled edges and a runny yolk for contrast.
"""

import os
import re
import sys
from pathlib import Path

# Final wording of the winning idea. Revision note: the first draft
# opened with "Fry one egg..."; it was revised to lead with the
# three-minute breakfast framing so the speed and the meal land before
# the technique, and "in every bite" became "throughout" to stay
# comfortably inside the character limit.
ENTRY_LINE = (
    "Three-minute breakfast: fry one egg in a spoonful of chili crisp "
    "instead of oil until edges frizzle lacy and golden, yolk runny; "
    "spicy, garlicky crunch throughout."
)

MAX_CHARS = 180
MIN_CHARS = 1
GATE_MAX_CHARS = 199

_URL_RE = re.compile(r"(https?://|www\.)", re.IGNORECASE)
_HASHTAG_RE = re.compile(r"#\w")
# A small guard against words that would break the G-rated requirement.
_BLOCKED_WORDS = ("damn", "hell", "sexy", "drunk", "beer", "wine")


def checked_line(line: str) -> str:
    """Return ``line`` unchanged if it satisfies every entry rule.

    Raises ValueError with a specific reason otherwise, so a bad edit
    fails loudly here instead of silently producing an invalid entry.
    """
    if not isinstance(line, str):
        raise ValueError("entry line must be text")
    if line != line.strip():
        raise ValueError("entry line must not have leading/trailing space")
    if "\n" in line or "\r" in line or "\t" in line:
        raise ValueError("entry must be a single plain-text line")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(line)}"
        )
    if len(line) > GATE_MAX_CHARS:
        raise ValueError("entry exceeds the gate character limit")
    if not line.strip():
        raise ValueError("entry must not be only white space")
    if _URL_RE.search(line):
        raise ValueError("entry must not contain a URL")
    if _HASHTAG_RE.search(line):
        raise ValueError("entry must not contain a hashtag")
    lowered = line.lower()
    for word in _BLOCKED_WORDS:
        if re.search(rf"\b{re.escape(word)}\b", lowered):
            raise ValueError(f"entry must stay G-rated; found {word!r}")
    if "egg" not in lowered:
        raise ValueError("entry must be about upgrading one egg")
    # The upgrade should read as one smart addition, not a shopping list:
    # reject lines that pile up several "and a ..." style extras.
    if lowered.count(" and ") > 2:
        raise ValueError("entry piles up too many additions; keep it simple")
    # Plain ASCII keeps the byte size identical to the character count,
    # which also helps the smaller-text tie-break.
    try:
        line.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError("entry should be plain ASCII text") from exc
    return line


def output_path() -> Path:
    """Where entry.txt belongs: MAKEFUN_OUTPUT_DIR, else /output."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        return Path(configured) / "entry.txt"
    return Path("/output/entry.txt")


def main() -> int:
    line = checked_line(ENTRY_LINE)
    destination = output_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(line, encoding="utf-8")
    print(f"wrote {len(line)} characters to {destination}")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
