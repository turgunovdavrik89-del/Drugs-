"""English (US) voiced 3D Short: "Tylenol (acetaminophen) + alcohol" for the 'How Medicines Work' US channel.

  python3 make_para_3d_en.py -> acetaminophen_alcohol_3d.mp4 + .srt  (22.5 s, 1080x1920, narrated, loops)
Reuses the cached 3D layer from make_para_3d.py; narration = Kokoro (tts_en.py), music = lo-fi (music_styles.py).
"""
import os, wave
import numpy as np
from PIL import ImageDraw
import make_v3 as v3
import make_para_3d as p3
import music_styles as ms
from make_video import W, F, FR, CYAN, RED, WHITE, GREEN, ease
from make_antibiotics import label, check
from make_paracetamol import warn_tri
from tts_en import say

CX = W / 2
AMBER, ORANGE = (235, 165, 50), (255, 150, 60)
LINES = [
    (0.0, 2.5, "Tylenol after drinking? Stop!", "hook"),
    (2.5, 7.0, "Your liver breaks acetaminophen down, making a little toxic byproduct.", "liver_in"),
    (7.0, 11.5, "Normally, your liver neutralizes it quickly, so it does no harm.", "clean"),
    (11.5, 16.5, "But alcohol overloads the liver, so that toxic byproduct can build up.", "alcohol"),
    (16.5, 20.5, "That raises the risk of liver damage, especially with heavy drinking.", "risk"),
    (20.5, 24.0, "Ask a pharmacist about dosing. And subscribe for more!", "hook"),
]
VOICE = "am_adam"


def overlays(k, d, L, t):
    if k in (0, 5):
        label(d, CX, 290, "ACETAMINOPHEN", F[72], CYAN)
        label(d, CX, 520, "+", F[110], WHITE)
        label(d, CX, 800, "+ ALCOHOL", F[88], AMBER)
        if k == 0:
            label(d, CX, 925, "safe to mix?", F[56], WHITE)
        else:                                   # subscribe button (pulsing)
            import math
            pl = 1 + 0.05 * math.sin(t * 7)
            bw, bh = 640 * pl, 112 * pl
            d.rounded_rectangle((CX - bw / 2, 990 - bh / 2, CX + bw / 2, 990 + bh / 2), 40, fill=(230, 30, 50))
            v3.text_c(d, 990 - 40, "SUBSCRIBE", F[72], WHITE, 1.0, base=(230, 30, 50))
    elif k == 1:
        label(d, CX, 250, "LIVER", F[88], WHITE)
        if L > 1.8:
            label(d, CX, 900, "a little toxic byproduct", F[56], ORANGE)
    elif k == 2:
        label(d, CX, 250, "LIVER", F[88], WHITE)
        if L > 1.6:
            check(d, CX - 300, 925, 0.9)
            label(d, CX + 50, 900, "liver neutralizes it", F[56], GREEN)
    elif k == 3:
        label(d, CX - 250, 250, "LIVER", F[72], WHITE)
        label(d, CX + 300, 290, "ALCOHOL", F[72], AMBER)
        if L > 1.4:
            label(d, CX, 900, "toxic byproduct builds up", F[56], ORANGE)
    elif k == 4:
        import math
        warn_tri(d, CX, 290, 0.5 + 0.03 * math.sin(t * 8), 1.0)
        if L > 0.8:
            label(d, CX, 900, "RISK GOES UP", F[88], RED)


def badge(d, t):
    if t < 2.0:
        return
    a = ease((t - 2.0) / 0.4)
    y = 70 - (1 - a) * 40
    d.rounded_rectangle((60, y, W - 60, y + 100), 30, fill=(18, 30, 62), outline=CYAN, width=3)
    v3.text_c(d, y + 22, "HOW MEDICINES WORK", F[56], CYAN, a, base=(18, 30, 62))


def make_audio(path, dur, *a, **k):
    ms.lofi("_m.wav", dur, fade_in=0.05, fade_out=0.4)
    with wave.open("_m.wav") as w:
        m = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64).reshape(-1, 2) / 32768
    os.remove("_m.wav")
    out = m * 0.55
    for s, e, text, _ in LINES:
        win = e - s - 0.15
        x, sr = say(text, VOICE, 1.0)
        n = len(x) / sr
        if n > win:
            x, sr = say(text, VOICE, min(1.4, n / win * 1.02))
        elif n < 0.8 * win:
            x, sr = say(text, VOICE, max(0.85, n / (0.92 * win)))
        print(f"{s:>5}: {len(x)/sr:.2f}s of {win:.2f}s  {text}")
        x = x / max(1e-6, np.abs(x).max()) * 0.9
        x44 = np.interp(np.arange(int(len(x) * 44100 / sr)) / 44100, np.arange(len(x)) / sr, x)
        i = int((s + 0.06) * 44100)
        n = min(len(x44), len(out) - i)
        out[i:i + n] += x44[:n, None]
    out = np.tanh(out * 1.1) / 1.1
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    p3.SCENES = [(a, b, txt, sc) for a, b, txt, sc in LINES]
    p3.overlays = overlays
    import shutil, subprocess
    last = os.path.join(p3.FR_DIR, "s5")           # hook scene is periodic (2 s): render L=0.5..4.0 so the video ends on the opening pose
    if not os.path.isdir(last) or len(os.listdir(last)) != 105:
        shutil.rmtree(last, ignore_errors=True)
        subprocess.run(["node", "3d/render3d.js", last, "hook", "0.5", "4.0", "30", "0"], check=True, stdout=subprocess.DEVNULL)
    p3.render_3d()
    v3.defs = p3.defs
    v3.badge = badge
    v3.lofi = make_audio
    v3.DISCLAIMER = "For education only. Not medical advice."
    v3.render("acetaminophen_alcohol_3d")
    os.replace("acetaminophen_alcohol_3d_v3.mp4", "acetaminophen_alcohol_3d.mp4")
    os.replace("acetaminophen_alcohol_3d_v3.srt", "acetaminophen_alcohol_3d.srt")
