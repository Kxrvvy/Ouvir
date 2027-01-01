"""Phase 1: can the laptop understand Kirby?

  python engine/phrase_test.py try      say one thing and see the text
  python engine/phrase_test.py record   record the test phrases
  python engine/phrase_test.py score    compare the models on the recordings
"""
import re
import statistics
import sys
import time
import tomllib
import wave
from pathlib import Path

import numpy as np
import sounddevice as sd

from listening import RATE, SILENCE_AFTER_SPEECH, record_command
from matching import apply_corrections, match_names, words
from transcribe import Transcriber

ROOT = Path(__file__).parents[1]
RECORDINGS = ROOT / "recordings"  # ignored by git
CONFIG = tomllib.loads((ROOT / "config.toml").read_text(encoding="utf-8"))
PHRASES = (Path(__file__).parent / "test_phrases.txt").read_text(encoding="utf-8").splitlines()

MAIN_APPS = ["Brave", "Git Bash", "VS Code", "Docker Desktop", "Spotify",
             "Teams", "Claude", "Command Prompt", "Vuelta"]
NAMES = MAIN_APPS + list(CONFIG["nicknames"]) + list(CONFIG["nicknames"].values())
# One-word commands need the help. With "remind me" as a hint, the model left those words out.
HINTS = ", ".join(MAIN_APPS + ["pause", "resume", "mute"])
FILLER = {"a", "an", "the", "please", "um", "uh"}


def fix(text: str) -> str:
    return match_names(apply_corrections(text, CONFIG["corrections"]), NAMES)


def same(heard: str, wanted: str) -> bool:
    def key(text: str) -> list[str]:
        text = re.sub(r"(\d) (am|pm)\b", r"\1\2", words(text))
        text = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", text)
        return [word for word in text.split() if word not in FILLER]
    return key(heard) == key(wanted)


def path_for(number: int) -> Path:
    return RECORDINGS / f"{number:02}.wav"


def save(audio: np.ndarray, path: Path) -> None:
    with wave.open(str(path), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())


def load(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as file:
        data = file.readframes(file.getnframes())
    return np.frombuffer(data, np.int16).astype(np.float32) / 32768


def try_once() -> None:
    model = Transcriber(CONFIG["speech"]["model"])
    input("Press Enter, then speak.")
    audio = record_command()
    if audio is None:
        print("I heard nothing. Check your microphone.")
        return
    start = time.perf_counter()
    heard = model.text(audio, HINTS)
    print(f"Heard: {heard}\nAfter fixing names: {fix(heard)}")
    print(f"Ran on: {model.device}")
    print(f"Text took {time.perf_counter() - start:.1f} s, plus {SILENCE_AFTER_SPEECH} s of silence")


def record() -> None:
    RECORDINGS.mkdir(exist_ok=True)
    for number, phrase in enumerate(PHRASES, 1):
        path = path_for(number)
        if path.exists():
            continue  # so you can stop and carry on later
        while True:
            input(f"\n{number} of {len(PHRASES)}. Press Enter, then say:  {phrase}")
            audio = record_command()
            if audio is None:
                print("I heard nothing. Check your microphone and try again.")
            elif input("Recorded. Enter to keep, r then Enter to redo: ").lower() != "r":
                save(audio, path)
                break
    print("All phrases are recorded.")


def score() -> None:
    recorded = [(p, path_for(n)) for n, p in enumerate(PHRASES, 1) if path_for(n).exists()]
    if not recorded:
        print("No recordings yet. Run: python engine/phrase_test.py record")
        return
    report = []
    for name in ("small.en", "base.en"):
        model = Transcriber(name)
        for hints in (None, HINTS):
            times, raw, fixed, misses = [], 0, 0, []
            for phrase, path in recorded:
                audio = load(path)
                start = time.perf_counter()
                heard = model.text(audio, hints)
                times.append(time.perf_counter() - start + SILENCE_AFTER_SPEECH)
                raw += same(heard, phrase)
                if same(fix(heard), phrase):
                    fixed += 1
                else:
                    misses.append(f"    wanted: {phrase}\n    heard:  {heard}")
            report.append(
                f"{name} on {model.device}, {'with' if hints else 'without'} hints: "
                f"{raw}/{len(recorded)} exact, {fixed}/{len(recorded)} after fixing names. "
                f"Text after speech: typical {statistics.median(times):.1f} s, "
                f"slowest {max(times):.1f} s\n  Check by hand:\n" + "\n".join(misses))
            print(report[-1], flush=True)
    (RECORDINGS / "results.txt").write_text("\n\n".join(report), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    commands = {"try": try_once, "record": record, "score": score}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    try:
        commands[sys.argv[1]]()
    except sd.PortAudioError as error:
        sys.exit(f"Cannot use the microphone: {error}\n"
                 "Check Windows Settings > Privacy & security > Microphone.")
    except KeyboardInterrupt:
        print("\nStopped.")
