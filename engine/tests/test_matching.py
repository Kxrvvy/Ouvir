import pytest

from matching import apply_corrections, match_names, words

NAMES = ["Brave", "Git Bash", "VS Code", "Visual Studio Code", "Docker Desktop",
         "Spotify", "Teams", "Claude", "Command Prompt", "Vuelta"]


@pytest.mark.parametrize("heard, meant", [
    ("Open spot a fy.", "open spotify"),
    ("open get bash", "open git bash"),
    ("Close Vuelto", "close vuelta"),
    ("switch to docker desktop", "switch to docker desktop"),
    ("open V.S. code", "open vs code"),
])
def test_fixes_app_names(heard, meant):
    assert match_names(heard, NAMES) == meant


@pytest.mark.parametrize("text", [
    "close the window", "pause", "what is my battery", "volume 40",
    "remind me to pay rent tomorrow at 5pm", "play something by adele",
    "go to youtube",
])
def test_leaves_ordinary_words_alone(text):
    assert match_names(text, NAMES) == text


def test_corrections_replace_whole_words_only():
    corrections = {"spot if i": "spotify", "cloud": "claude"}
    assert apply_corrections("Open spot if I", corrections) == "open spotify"
    assert apply_corrections("cloudy weather", corrections) == "cloudy weather"


def test_words_ignores_capitals_and_punctuation():
    assert words("Open, Git-Bash!") == "open git bash"
