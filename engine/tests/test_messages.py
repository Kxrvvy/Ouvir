from messages import handle

CONFIG = {"shortcuts": {"listen": "Ctrl+Alt+Space", "type": "Ctrl+Alt+T"},
          "start_with_windows": False, "wake": {"enabled": False}, "corrections": {}}


class Actions:
    def __init__(self):
        self.calls = []

    def run(self, request_id, action, name):
        self.calls.append((action, name))
        return {"id": request_id}

    def choose(self, request_id, value):
        return None

    def forget(self):
        self.calls.append("forgot")


def test_a_command_reaches_the_actions():
    actions = Actions()
    assert handle({"type": "text", "id": 3, "text": "open Brave"}, CONFIG, actions) == [{"id": 3}]
    assert actions.calls == [("open", "brave")]


def test_other_requests_are_refused():
    (reply,) = handle({"type": "text", "id": 3, "text": "tell me a joke"}, CONFIG, Actions())
    assert reply["ok"] is False


def test_cancel_forgets_the_question():
    actions = Actions()
    assert handle({"type": "cancel", "id": 3}, CONFIG, actions) == []
    assert actions.calls == ["forgot"]


def test_bad_and_stale_messages_are_ignored():
    for bad in (None, [], "text", {}, {"type": "text", "id": 1}, {"type": "text", "id": 1, "text": 5},
                {"type": "nonsense", "id": 1}, {"type": "choose", "id": 1, "value": "0"}):
        assert handle(bad, CONFIG, Actions()) == []
