"""The shapes of the messages Python sends. See the table in docs/DESIGN.md."""


def result(request_id: int, ok: bool, message: str) -> dict:
    return {"type": "result", "id": request_id, "ok": ok, "message": message}


def ask(request_id: int, message: str, choices: list[dict], details: list[str]) -> dict:
    return {"type": "ask", "id": request_id, "message": message, "details": details,
            "choices": choices, "voice_reply": False}
