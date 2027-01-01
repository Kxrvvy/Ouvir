"""Which app was meant, and which windows are that app's. No Windows calls here."""
from ntpath import basename, dirname
from typing import NamedTuple

from rapidfuzz import fuzz

from matching import words

TERMINAL = "CASCADIA_HOSTING_WINDOW_CLASS"
SIMILAR_ENOUGH = 75  # out of 100, to be offered as a choice


class App(NamedTuple):
    name: str
    id: str  # Start menu id
    target: str = ""  # program the Start menu shortcut points to, if it has one
    path: str = ""  # program or web address from a nickname in config.toml


class Window(NamedTuple):
    handle: int
    title: str
    kind: str  # Windows class name
    exe: str
    aumid: str


def usable(apps: list[App]) -> list[App]:
    """One entry per name, and never an uninstaller."""
    found: dict[str, App] = {}
    for app in apps:
        if not words(app.name).startswith("uninstall"):
            found.setdefault(words(app.name), app)
    return list(found.values())


def compact(text: str) -> str:
    return words(text).replace(" ", "")


def resolve(said: str, apps: list[App], nicknames: dict[str, str]) -> tuple[App | None, list[App]]:
    """An exact name gives the app. A similar one only gives choices."""
    by_name = {compact(app.name): app for app in apps}
    for nickname, value in nicknames.items():
        if "\\" in value or "/" in value:
            by_name[compact(nickname)] = App(nickname, "", path=value)
        elif compact(value) in by_name:
            by_name[compact(nickname)] = by_name[compact(value)]
    wanted = compact(said)
    if wanted in by_name:
        return by_name[wanted], []
    scored = sorted(((fuzz.WRatio(wanted, name), name) for name in by_name), reverse=True)
    suggestions = [by_name[name] for score, name in scored if score >= SIMILAR_ENOUGH]
    return None, list(dict.fromkeys(suggestions))[:5]


def belongs(window: Window, app: App) -> bool:
    name, exe, title = words(app.name), window.exe.lower(), window.title.lower()
    # These show their window through another program.
    if name == "git bash":
        return basename(exe) == "mintty.exe"
    if name == "command prompt":
        return window.kind in (TERMINAL, "ConsoleWindowClass") and (
            "command prompt" in title or title.endswith("cmd.exe"))
    if name == "file explorer":
        return window.kind == "CabinetWClass"
    if window.aumid and window.aumid == app.id:
        return True
    if "!" in app.id:  # Store app: its folder is Name_version_arch__hash
        parts = exe.partition("\\windowsapps\\")[2].split("\\")[0].split("_")
        return len(parts) > 1 and f"{parts[0]}_{parts[-1]}" == app.id.split("!")[0].lower()
    target = app.target.lower()
    # Some apps run their window from a folder under the program the shortcut names.
    return bool(target) and basename(exe) == basename(target) and exe.startswith(dirname(target))
