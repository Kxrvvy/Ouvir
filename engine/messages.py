"""What Python answers to each message from the app."""
from matching import apply_corrections
from replies import result
from rules import parse


def ready(config: dict) -> dict:
    return {"type": "ready", "shortcuts": config["shortcuts"],
            "start_with_windows": config["start_with_windows"],
            "wake_enabled": config["wake"]["enabled"]}


def handle(message: object, config: dict, actions) -> list[dict]:
    if not isinstance(message, dict) or not isinstance(message.get("id"), int):
        return []
    kind, request_id = message.get("type"), message["id"]
    if kind == "cancel":
        actions.forget()
        return []
    if kind == "listen":
        return [result(request_id, False, "Voice arrives in Phase 4. Use Ctrl+Alt+T to type.")]
    if kind == "choose" and isinstance(message.get("value"), str):
        reply = actions.choose(request_id, message["value"])
        return [reply] if reply else []
    text = message.get("text")
    if kind != "text" or not isinstance(text, str) or not text.strip():
        return []
    command = parse(apply_corrections(text, config["corrections"]))
    if not command:
        return [result(request_id, False, "I can't do that yet.")]
    return [actions.run(request_id, *command)]
