from actions import Actions
from apps import App, Window

BRAVE = App("Brave", "Brave")
CMD = App("Command Prompt", "cmd")
CONFIG = {"nicknames": {}, "corrections": {}, "ask_before_close": ["Command Prompt"]}


class Desktop:
    def __init__(self, *windows):
        self.open = list(windows)
        self.launched, self.closed = [], []
        self.can_focus, self.closes, self.admin, self.starts = True, True, False, True

    def apps(self): return [BRAVE, CMD]
    def windows(self): return list(self.open)
    def focus(self, handle): return self.can_focus
    def is_open(self, handle): return any(w.handle == handle for w in self.open)
    def sleep(self, seconds): pass

    def launch(self, app):
        self.launched.append(app.name)
        if self.starts:
            self.open.insert(0, brave(100 + len(self.launched)))

    def close(self, handle):
        if self.admin:
            raise PermissionError
        self.closed.append(handle)
        if self.closes:
            self.open = [w for w in self.open if w.handle != handle]


def brave(handle, title="Tab"):
    return Window(handle, title, "Chrome_WidgetWin_1", "", "Brave")


def run(desktop, action, name="brave"):
    return Actions(CONFIG, desktop).run(7, action, name)


def test_open_starts_the_app_and_checks_for_a_window():
    desktop = Desktop()
    reply = run(desktop, "open")
    assert reply["ok"] and reply["message"] == "Opened Brave"


def test_open_does_not_claim_success_without_a_window():
    desktop = Desktop()
    desktop.starts = False
    assert run(desktop, "open")["ok"] is False


def test_open_brings_a_running_app_forward():
    desktop = Desktop(brave(1))
    assert run(desktop, "open")["ok"]
    assert desktop.launched == []


def test_says_when_windows_blocks_switching():
    desktop = Desktop(brave(1))
    desktop.can_focus = False
    assert run(desktop, "switch")["ok"] is False


def test_switch_offers_to_open():
    desktop = Desktop()
    actions = Actions(CONFIG, desktop)
    question = actions.run(7, "switch", "brave")
    assert question["type"] == "ask" and desktop.launched == []
    assert actions.choose(7, question["choices"][0]["value"])["ok"]
    assert desktop.launched == ["Brave"]


def test_several_windows_are_listed_with_all():
    desktop = Desktop(brave(1, "A"), brave(2, "B"))
    actions = Actions(CONFIG, desktop)
    question = actions.run(7, "close", "brave")
    assert [c["label"] for c in question["choices"]] == ["A", "B", "All", "Cancel"]
    assert desktop.closed == []
    assert actions.choose(7, question["choices"][2]["value"])["ok"]
    assert desktop.closed == [1, 2]


def test_command_prompt_asks_even_with_one_window_and_warns_about_tabs():
    window = Window(5, "Command Prompt", "CASCADIA_HOSTING_WINDOW_CLASS", "", "")
    desktop = Desktop(window)
    question = run(desktop, "close", "command prompt")
    assert question["type"] == "ask" and desktop.closed == []
    assert "every tab" in question["details"][0]


def test_cancel_and_stale_answers_do_nothing():
    desktop = Desktop(brave(1), brave(2))
    actions = Actions(CONFIG, desktop)
    question = actions.run(7, "close", "brave")
    assert actions.choose(6, "0") is None
    assert actions.choose(7, "99") is None
    actions.choose(7, question["choices"][-1]["value"])
    assert desktop.closed == []


def test_a_window_that_stays_is_not_called_closed():
    desktop = Desktop(brave(1))
    desktop.closes = False
    reply = run(desktop, "close")
    assert reply["ok"] is False and "still open" in reply["message"]


def test_administrator_windows_are_reported():
    desktop = Desktop(brave(1))
    desktop.admin = True
    assert "administrator" in run(desktop, "close")["message"]


def test_two_things_in_one_request_are_refused_not_guessed():
    for said in ("brave and command prompt", "brave and type hello", "brave then type hello"):
        desktop = Desktop()
        reply = run(desktop, "open", said)
        assert reply["type"] == "result" and "one thing at a time" in reply["message"]
        assert desktop.launched == []
