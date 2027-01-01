"""Speech to text: on the graphics card if it works, otherwise on the processor."""
import os
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

# Takes about 400 MB of graphics memory, so it fits beside qwen2.5:7b.
GPU = {"device": "cuda", "compute_type": "int8_float16"}
CPU = {"device": "cpu", "compute_type": "int8", "cpu_threads": 8}
GPU_ERRORS = (ImportError, OSError, RuntimeError, ValueError)


def add_cuda_libraries() -> None:
    """Lets Windows find the NVIDIA library installed inside .venv."""
    import nvidia.cublas

    folder = Path(nvidia.cublas.__path__[0]) / "bin"
    os.environ["PATH"] = f"{folder}{os.pathsep}{os.environ['PATH']}"


class Transcriber:
    def __init__(self, model: str) -> None:
        self.name = model
        try:
            add_cuda_libraries()
            self._load(GPU)
            # A missing library only shows up on first use, so use it once now.
            self._run(np.zeros(16000, np.float32), None)
        except GPU_ERRORS as error:
            self._fall_back(error)

    def _load(self, options: dict) -> None:
        self.device = options["device"]
        self.model = WhisperModel(self.name, **options)

    def _fall_back(self, error: Exception) -> None:
        print(f"Graphics card unavailable, using the processor: {error}")
        self._load(CPU)

    def _run(self, audio: np.ndarray, hints: str | None) -> str:
        # The length limit ends the rare loop of one word repeated for a minute.
        segments, _ = self.model.transcribe(
            audio, language="en", hotwords=hints, max_new_tokens=100)
        return " ".join(segment.text.strip() for segment in segments)

    def text(self, audio: np.ndarray, hints: str | None = None) -> str:
        try:
            return self._run(audio, hints)
        except GPU_ERRORS as error:
            if self.device == "cpu":
                raise
            self._fall_back(error)
            return self._run(audio, hints)
