"""Step 1 of understanding: direct wording, with no AI."""
import re

from matching import words

POLITE = r"^(?:(?:please|can you|could you) )*"
PATTERNS = [
    ("open_new", r"(?:open|launch|start) (?:a |an )?new (.+) window"),
    ("open_new", r"(?:open|launch|start) (?:a |an )?new window (?:of|for|in) (.+)"),
    ("open", r"(?:open|launch|start) (.+)"),
    ("switch", r"switch to (.+)"),
    ("close", r"(?:close|quit|exit) (.+)"),
]
SECOND_COMMAND = r" and (?:search|go|play|open|close|switch)\b"


def parse(text: str) -> tuple[str, str] | None:
    """Returns (action, app name as said), or None if no rule fits."""
    said = re.sub(POLITE, "", words(text))
    if re.search(SECOND_COMMAND, said):
        return None
    for action, pattern in PATTERNS:
        if match := re.fullmatch(pattern, said):
            return action, re.sub(r"^the ", "", match[1])
    return None
