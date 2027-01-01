"""What Python answers to each message from the app. Phase 2 only echoes."""


def result(request_id: int, ok: bool, message: str, **extra: object) -> dict:
    return {"type": "result", "id": request_id, "ok": ok, "message": message, **extra}


def ready(config: dict) -> dict:
    return {"type": "ready", "shortcuts": config["shortcuts"],
            "start_with_windows": config["start_with_windows"],
            "wake_enabled": config["wake"]["enabled"]}


def handle(message: object, config: dict) -> list[dict]:
    if not isinstance(message, dict) or not isinstance(message.get("id"), int):
        return []
    kind, request_id = message.get("type"), message["id"]
    if kind == "listen":
        return [result(request_id, False, "Voice arrives in Phase 4. Use Ctrl+Alt+T to type.")]
    if kind == "choose" and isinstance(message.get("value"), str):
        return [result(request_id, True, f"You picked: {message['value']}")]
    text = message.get("text")
    if kind != "text" or not isinstance(text, str) or not text.strip():
        return []
    # "choices" and "list" are Phase 2 samples, so the notch can be seen growing.
    if text == "choices":
        return [{"type": "ask", "id": request_id, "message": "Did you mean...?",
                 "details": ["A sample question"], "voice_reply": False,
                 "choices": [{"label": name, "value": name}
                             for name in ("Brave", "Git Bash", "VS Code")]}]
    if text == "list":
        return [result(request_id, True, "A sample list",
                       items=[f"Item {number}" for number in range(1, 31)])]
    return [result(request_id, True, f"You typed: {text}")]
