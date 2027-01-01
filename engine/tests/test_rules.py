import pytest

from rules import parse


@pytest.mark.parametrize("text, expected", [
    ("open spotify", ("open", "spotify")),
    ("Open Spotify.", ("open", "spotify")),
    ("please launch the brave", ("open", "brave")),
    ("can you start VS Code", ("open", "vs code")),
    ("open a new brave window", ("open_new", "brave")),
    ("open new window of VS Code", ("open_new", "vs code")),
    ("switch to Teams", ("switch", "teams")),
    ("close Git Bash", ("close", "git bash")),
    ("quit spotify", ("close", "spotify")),
])
def test_understands(text, expected):
    assert parse(text) == expected


@pytest.mark.parametrize("text", [
    "", "open", "close", "switch to", "pause", "don't close brave", "closed the door",
    "what is open", "remind me to close the window tomorrow",
    "open brave and search for cheap flights",
])
def test_leaves_alone(text):
    assert parse(text) is None
