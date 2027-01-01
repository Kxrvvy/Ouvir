import pytest

from apps import App, Window, belongs, resolve, usable

APPS = [App("Brave", "Brave", r"C:\B\brave.exe"),
        App("Visual Studio Code", "Microsoft.VisualStudioCode", r"C:\VS\Code.exe"),
        App("Spotify", "SpotifyAB.SpotifyMusic_zpd!Spotify"),
        App("Microsoft Teams", "MSTeams_8we!MSTeams"),
        App("Git Bash", "auto.git", r"C:\Git\git-bash.exe"),
        App("Command Prompt", r"{1AC}\cmd.exe", r"C:\Windows\system32\cmd.exe"),
        App("Docker Desktop", "Docker.Settings", r"C:\Docker\Docker Desktop.exe")]
NICKNAMES = {"vs code": "Visual Studio Code", "teams": "Microsoft Teams",
             "notes": "https://example.com"}


def window(exe="", aumid="", title="x", kind="Chrome_WidgetWin_1"):
    return Window(1, title, kind, exe, aumid)


@pytest.mark.parametrize("said, name", [
    ("brave", "Brave"), ("vs code", "Visual Studio Code"), ("teams", "Microsoft Teams"),
    ("gitbash", "Git Bash"),
])
def test_exact_names_and_nicknames(said, name):
    assert resolve(said, APPS, NICKNAMES)[0].name == name


def test_close_names_are_offered_not_guessed():
    app, suggestions = resolve("spotfy", APPS, NICKNAMES)
    assert app is None and suggestions[0].name == "Spotify"
    assert len(suggestions) <= 5


def test_nothing_close_offers_nothing():
    assert resolve("xyzzy", APPS, NICKNAMES) == (None, [])


def test_config_address_becomes_something_to_open():
    assert resolve("notes", APPS, NICKNAMES)[0].path == "https://example.com"


def test_uninstallers_are_never_offered():
    assert usable([App("Uninstall Node.js", "a"), App("Brave", "b"), App("Brave", "c")]) == [
        App("Brave", "b")]


@pytest.mark.parametrize("app, found", [
    ("Brave", window(aumid="Brave")),
    ("Visual Studio Code", window(exe=r"C:\VS\Code.exe")),
    ("Docker Desktop", window(exe=r"C:\Docker\frontend\Docker Desktop.exe")),
    ("Spotify", window(exe=r"C:\Program Files\WindowsApps\SpotifyAB.SpotifyMusic_1.2_x64__zpd\Spotify.exe")),
    ("Git Bash", window(exe=r"C:\Git\usr\bin\mintty.exe", kind="mintty")),
    ("Command Prompt", window(title="Command Prompt", kind="CASCADIA_HOSTING_WINDOW_CLASS")),
])
def test_window_belongs_to_app(app, found):
    assert belongs(found, next(a for a in APPS if a.name == app))
    others = [a for a in APPS if a.name != app]
    assert not any(belongs(found, other) for other in others)


def test_other_terminal_tabs_are_not_command_prompt():
    other = window(title="my session", kind="CASCADIA_HOSTING_WINDOW_CLASS")
    assert not belongs(other, APPS[5])
