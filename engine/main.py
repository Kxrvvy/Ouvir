"""The Python half: one JSON message per line on stdin and stdout."""
import json
import logging
import os
import sys
import tomllib
from logging.handlers import RotatingFileHandler
from pathlib import Path

import windows
from actions import Actions
from messages import handle, ready

CONFIG_PATH = Path(__file__).parents[1] / "config.toml"


def start_log(debug: bool) -> None:
    folder = Path(os.environ["LOCALAPPDATA"]) / "Ouvir"
    folder.mkdir(parents=True, exist_ok=True)
    # Two files of 500 KB keep the log under 1 MB.
    handler = RotatingFileHandler(folder / "log.txt", maxBytes=500_000, backupCount=1,
                                  encoding="utf-8")
    logging.basicConfig(handlers=[handler], level=logging.DEBUG if debug else logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")


def send(message: dict) -> None:
    print(json.dumps(message, ensure_ascii=False), flush=True)


def main() -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        config = tomllib.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        start_log(config["debug"])
    except (OSError, KeyError, tomllib.TOMLDecodeError) as error:
        send({"type": "error", "message": f"Problem with config.toml: {error}"})
        return
    try:
        actions = Actions(config, windows)
    except Exception:
        logging.exception("could not read the app list")
        send({"type": "error", "message": "I couldn't read the app list. See the log."})
        return
    send(ready(config))
    logging.info("started")
    for line in sys.stdin:
        try:
            message = json.loads(line)
            # Opening an app can take seconds, so say something first.
            if isinstance(message, dict) and message.get("type") in ("text", "choose"):
                send({"type": "status", "id": message.get("id"), "state": "working"})
            for reply in handle(message, config, actions):
                send(reply)
            # Typed text is only logged when debug is on.
            logging.info("handled %s", message.get("type") if isinstance(message, dict) else "?")
            logging.debug("message %s", line.strip())
        except Exception:
            logging.exception("could not handle a message")
            send({"type": "error", "message": "Something went wrong. See the log."})


if __name__ == "__main__":
    main()
