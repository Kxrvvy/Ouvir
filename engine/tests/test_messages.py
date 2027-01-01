from messages import handle

CONFIG = {"shortcuts": {"listen": "Ctrl+Alt+Space", "type": "Ctrl+Alt+T"},
          "start_with_windows": False, "wake": {"enabled": False}}


def test_text_is_echoed_with_the_same_id():
    assert handle({"type": "text", "id": 3, "text": "hello"}, CONFIG) == [
        {"type": "result", "id": 3, "ok": True, "message": "You typed: hello"}]


def test_choosing_reports_the_value():
    (question,) = handle({"type": "text", "id": 1, "text": "choices"}, CONFIG)
    assert question["type"] == "ask"
    value = question["choices"][0]["value"]
    (reply,) = handle({"type": "choose", "id": 1, "value": value}, CONFIG)
    assert value in reply["message"]


def test_voice_says_it_is_not_ready():
    (reply,) = handle({"type": "listen", "id": 2}, CONFIG)
    assert reply["ok"] is False


def test_bad_messages_are_ignored():
    for bad in (None, [], "text", {}, {"type": "text", "id": 1}, {"type": "text", "id": 1, "text": 5},
                {"type": "nonsense", "id": 1}):
        assert handle(bad, CONFIG) == []
