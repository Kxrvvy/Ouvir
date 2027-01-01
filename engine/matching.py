"""Fixes misheard app names."""
import re

from rapidfuzz import fuzz

CLOSE_ENOUGH = 80  # out of 100


def words(text: str) -> str:
    """Lower case without punctuation, so "V.S. Code!" reads as "vs code"."""
    text = re.sub(r"(?<=\b\w)\.", "", text.lower())
    return " ".join(re.findall(r"[\w']+", text))


def apply_corrections(text: str, corrections: dict[str, str]) -> str:
    text = words(text)
    for wrong, right in corrections.items():
        text = re.sub(rf"\b{re.escape(words(wrong))}\b", words(right), text)
    return text


def match_names(text: str, names: list[str]) -> str:
    # shortcut: looks everywhere, so a song title close to an app name changes too.
    # Phase 3 rules should match only where an app name is expected.
    said = words(text).split()
    found = []
    for size in (1, 2, 3):
        for start in range(len(said) - size + 1):
            joined = "".join(said[start:start + size])
            if len(joined) < 4:
                continue
            for name in names:
                score = fuzz.ratio(joined, words(name).replace(" ", ""))
                if score >= CLOSE_ENOUGH:
                    found.append((score, size, start, words(name)))

    used: set[int] = set()
    replacements = {}
    for _, size, start, name in sorted(found, reverse=True):
        span = set(range(start, start + size))
        if not span & used:
            used |= span
            replacements[start] = name
    result = [replacements.get(i, "" if i in used else word) for i, word in enumerate(said)]
    return " ".join(word for word in result if word)
