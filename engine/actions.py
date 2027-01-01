"""Open, switch to and close apps, and report only what was checked."""
import re
from collections.abc import Callable

from apps import TERMINAL, App, Window, belongs, resolve, usable
from matching import words
from replies import ask, result

POLL = 0.25
OPEN_WAIT = 10  # seconds for a window to appear
CLOSE_WAIT = 3


class Actions:
    def __init__(self, config: dict, desktop) -> None:
        self.config, self.desktop = config, desktop
        # shortcut: read once, so a newly installed app needs a restart.
        self.apps = usable(desktop.apps())
        self.forget()

    def forget(self) -> None:
        self.question_id, self.answers = None, {}

    def run(self, request_id: int, action: str, name: str) -> dict:
        self.forget()
        app, suggestions = resolve(name, self.apps, self.config["nicknames"])
        if app:
            return self._perform(request_id, action, app)
        # Checked after the exact match, so an app with "and" in its name still works.
        if re.search(r"\b(and|then)\b", name):
            return result(request_id, False, "I can only do one thing at a time.")
        if not suggestions:
            return result(request_id, False, f'I can\'t find an app called "{name}".')
        return self._ask(request_id, "Did you mean...?", [
            (found.name, lambda found=found: self._perform(request_id, action, found))
            for found in suggestions])

    def choose(self, request_id: int, value: str) -> dict | None:
        if request_id != self.question_id or value not in self.answers:
            return None
        answer = self.answers[value]
        self.forget()
        return answer()

    def _ask(self, request_id: int, message: str, options: list[tuple[str, Callable]],
             details: list[str] | None = None) -> dict:
        options = [*options, ("Cancel", lambda: result(request_id, True, "Cancelled"))]
        self.question_id = request_id
        self.answers = {str(number): answer for number, (_, answer) in enumerate(options)}
        choices = [{"label": label, "value": str(number)}
                   for number, (label, _) in enumerate(options)]
        return ask(request_id, message, choices, details or [])

    def _windows(self, app: App) -> list[Window]:
        return [window for window in self.desktop.windows() if belongs(window, app)]

    def _wait(self, seconds: float, done: Callable[[], object]) -> object:
        for _ in range(int(seconds / POLL)):
            if found := done():
                return found
            self.desktop.sleep(POLL)
        return done()

    def _perform(self, request_id: int, action: str, app: App) -> dict:
        if app.path:
            if action not in ("open", "open_new"):
                return result(request_id, False, f"I can only open {app.name}.")
            return self._start(request_id, app)
        windows = self._windows(app)
        if action == "open_new" or (action == "open" and not windows):
            return self._start(request_id, app)
        if action == "open":
            return self._focus(request_id, app, windows[0])
        if action == "switch":
            if windows:
                return self._focus(request_id, app, windows[0])
            return self._ask(request_id, f"{app.name} isn't running. Open it?",
                             [("Open", lambda: self._start(request_id, app))])
        return self._close_request(request_id, app, windows)

    def _start(self, request_id: int, app: App) -> dict:
        before = {window.handle for window in self._windows(app)}
        try:
            self.desktop.launch(app)
        except OSError:
            return result(request_id, False, f"I couldn't start {app.name}.")
        if app.path:
            return result(request_id, False,
                          f"I asked Windows to open {app.name}, but can't check that it did.")
        new = self._wait(OPEN_WAIT, lambda: [w for w in self._windows(app) if w.handle not in before])
        if not new:
            problem = (f"{app.name} did not open a new window." if before
                       else f"I started {app.name}, but no window has appeared yet.")
            return result(request_id, False, problem)
        self.desktop.focus(new[0].handle)
        return result(request_id, True, f"Opened {app.name}")

    def _focus(self, request_id: int, app: App, window: Window) -> dict:
        if self.desktop.focus(window.handle):
            return result(request_id, True, f"Switched to {app.name}")
        return result(request_id, False,
                      f"Windows wouldn't bring {app.name} forward. Click it on the taskbar.")

    def _close_request(self, request_id: int, app: App, windows: list[Window]) -> dict:
        if not windows:
            return result(request_id, False, f"{app.name} has no open window.")
        careful = words(app.name) in [words(n) for n in self.config["ask_before_close"]]
        if len(windows) == 1 and not careful:
            return self._close(request_id, app, windows)
        options = [(w.title, lambda w=w: self._close(request_id, app, [w])) for w in windows]
        if len(windows) > 1:
            options.append(("All", lambda: self._close(request_id, app, windows)))
        details = (["Closing a Terminal window closes every tab in it."]
                   if any(w.kind == TERMINAL for w in windows) else [])
        return self._ask(request_id, f"Close which {app.name} window?", options, details)

    def _close(self, request_id: int, app: App, chosen: list[Window]) -> dict:
        # Look again: since the question, a window may be gone or show another tab.
        now = {window.handle for window in self._windows(app)}
        handles = [window.handle for window in chosen if window.handle in now]
        if not handles:
            return result(request_id, False, "That window has changed, so I left it alone.")
        try:
            for handle in handles:
                self.desktop.focus(handle)  # so a "save your work?" prompt is seen
                self.desktop.close(handle)
        except PermissionError:
            return result(request_id, False,
                          f"{app.name} is running as administrator, so I can't close it.")
        gone = self._wait(CLOSE_WAIT, lambda: not any(map(self.desktop.is_open, handles)))
        if not gone:
            return result(request_id, False,
                          f"{app.name} is still open. It may be asking you to save.")
        count = "window" if len(handles) == 1 else "windows"
        return result(request_id, True, f"Closed the {app.name} {count}")
