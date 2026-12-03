"""English narration with Kokoro (local ONNX model, no cloud). Models: ~/tts_models (GitHub release 'model-files-v1.0')."""
import os
import numpy as np
from kokoro_onnx import Kokoro

_D = os.path.expanduser("~/../home/user/tts_models") if False else "/home/user/tts_models"
_k = None


def say(text, voice="am_michael", speed=1.0):
    global _k
    if _k is None:
        _k = Kokoro(f"{_D}/kokoro-v1.0.onnx", f"{_D}/voices-v1.0.bin")
    samples, sr = _k.create(text, voice=voice, speed=speed, lang="en-us")
    return np.asarray(samples, dtype=np.float64), sr


if __name__ == "__main__":
    for v in ["am_michael", "am_adam", "af_heart"]:
        s, sr = say("Taking Tylenol after drinking? Stop. Here is why.", v)
        print(v, sr, round(len(s) / sr, 2))
