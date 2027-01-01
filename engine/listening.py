"""Records one spoken command and stops by itself. Sound stays in memory."""
import numpy as np
import sounddevice as sd
from faster_whisper.vad import VadOptions, get_speech_timestamps

RATE = 16000
SILENCE_AFTER_SPEECH = 0.8
GIVE_UP_WITHOUT_SPEECH = 6
LONGEST_RECORDING = 15

# Short silence and no padding, so "end" is where the voice really stopped.
VAD = VadOptions(min_speech_duration_ms=100, min_silence_duration_ms=100, speech_pad_ms=0)


def should_stop(speech: list[dict], length: int) -> bool:
    """speech is the voice found so far; length is the samples recorded."""
    if length >= LONGEST_RECORDING * RATE:
        return True
    if not speech:
        return length >= GIVE_UP_WITHOUT_SPEECH * RATE
    return length - speech[-1]["end"] >= SILENCE_AFTER_SPEECH * RATE


def record_command() -> np.ndarray | None:
    """Returns the sound, or None if nobody spoke."""
    chunks = []
    with sd.InputStream(samplerate=RATE, channels=1, dtype="float32") as stream:
        print("Listening...")  # only once the microphone is really recording
        while True:
            chunk, _ = stream.read(RATE // 10)
            chunks.append(chunk[:, 0].copy())
            audio = np.concatenate(chunks)
            speech = get_speech_timestamps(audio, VAD)
            if should_stop(speech, len(audio)):
                return audio if speech else None
