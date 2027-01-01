from types import SimpleNamespace

import numpy as np
import pytest

import transcribe

SOUND = np.zeros(16000, np.float32)


def fake_whisper(monkeypatch, gpu_works_for: int):
    """A stand-in model whose graphics card fails after a number of uses."""
    class Fake:
        def __init__(self, name, device, **options):
            self.device, self.uses = device, 0

        def transcribe(self, audio, **options):
            self.uses += 1
            if self.device == "cuda" and self.uses > gpu_works_for:
                raise RuntimeError("no graphics card")
            return [SimpleNamespace(text=f" {self.device} ")], None

    monkeypatch.setattr(transcribe, "WhisperModel", Fake)
    monkeypatch.setattr(transcribe, "add_cuda_libraries", lambda: None)


@pytest.mark.parametrize("gpu_works_for, device", [(99, "cuda"), (0, "cpu")])
def test_uses_the_graphics_card_only_if_it_works(monkeypatch, gpu_works_for, device):
    fake_whisper(monkeypatch, gpu_works_for)
    assert transcribe.Transcriber("small.en").text(SOUND) == device


def test_falls_back_if_the_graphics_card_fails_later(monkeypatch):
    fake_whisper(monkeypatch, gpu_works_for=1)  # the warm-up works, the request fails
    assert transcribe.Transcriber("small.en").text(SOUND) == "cpu"
