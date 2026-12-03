"""'Capsy vs the Headache Monster' — original 3D cartoon Short for an English-speaking (US) audience.

  python3 make_cartoon.py  -> capsy_headache.mp4 + .srt  (22 s, 1080x1920, Shorts-safe, loops)
3D layer: 3d/cartoon.html (three.js) rendered by 3d/render3d.js; background, captions, music and SFX are made here.
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import make_v3 as v3
import music_styles as ms
from make_video import W, H, FPS, FR, F
from make_antibiotics import label

FR_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "3d", "frames", "cartoon")
Y0, DUR = 190, 22.0
DISC = "Cartoon for fun. Not medical advice."
SCENES = [
    (0.0, 3.0, "Meet Capsy, the tiniest hero!"),
    (3.0, 8.0, "Uh-oh... a HEADACHE attack!"),
    (8.0, 14.0, "Capsy to the rescue!"),
    (14.0, 19.0, "Headache: defeated!"),
    (19.0, 22.0, "Wait... a SECOND one?! Subscribe for Part 2!"),
]


def render_3d():
    n = int(DUR * FPS)
    if os.path.isdir(FR_DIR) and len(os.listdir(FR_DIR)) == n:
        return
    subprocess.run(["node", "3d/render3d.js", FR_DIR, "cartoon", "0", str(DUR), str(FPS), "0", "cartoon.html"],
                   check=True, stdout=subprocess.DEVNULL)


# ---------- background ----------
def make_bg():
    top, bot = np.array([110, 185, 255]), np.array([255, 205, 235])
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (top * (1 - g) + bot * g) * np.ones((H, W, 3))
    img = Image.fromarray(arr.astype(np.uint8))
    clouds = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(clouds)
    for cx, cy, s in [(250, 330, 1.0), (900, 520, 0.8), (1500, 280, 1.2), (1900, 600, 0.9), (640, 780, 0.7)]:
        for dx, dy, r in [(-90, 10, 70), (0, -20, 95), (95, 8, 75), (0, 25, 80)]:
            d.ellipse((cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s), fill=(255, 255, 255, 190))
    return img, clouds.filter(ImageFilter.GaussianBlur(6))


BG, CLOUDS = make_bg()
FLOOR = None


def base(t):
    img = BG.copy().convert("RGBA")
    off = int((t * 14) % W)
    img.alpha_composite(CLOUDS, (-off, 0))
    img.alpha_composite(CLOUDS, (W * 2 - off, 0)) if off > W else None
    return img.convert("RGB")


def frame_path(t):
    return os.path.join(FR_DIR, f"{min(int(round(t * FPS)), int(DUR * FPS) - 1):04d}.png")


def renderer(img, t, L):
    global FLOOR
    fr = Image.open(frame_path(t)).convert("RGBA")
    img.paste(fr, (0, Y0), fr)
    d0 = ImageDraw.Draw(img)
    if t < 3.0:                                   # hook title on the very first frame
        label(d0, W / 2, 215, "TINY PILL vs HEADACHE", F[56], (255, 225, 80))
    elif t >= 19.4:                               # end card -> comments + replays
        k = 1 + 0.05 * math.sin(t * 8)
        label(d0, W / 2, 205, "PART 2?", F[110], (255, 90, 110))
        label(d0, W / 2, 335, "Comment YES!", F[56], (255, 255, 255))
        pl = 1 + 0.05 * math.sin(t * 7)               # subscribe button on the floor
        bw, bh = 640 * pl, 112 * pl
        d0.rounded_rectangle((W / 2 - bw / 2, 985 - bh / 2, W / 2 + bw / 2, 985 + bh / 2), 40, fill=(230, 30, 50))
        v3.text_c(d0, 985 - 40, "SUBSCRIBE", F[72], (255, 255, 255), 1.0, base=(230, 30, 50))
    # continue the stage floor below the 3D canvas so there is no hard crop line
    bottom = fr.getpixel((W // 2, fr.height - 1))[:3]
    d = ImageDraw.Draw(img)
    y1 = Y0 + fr.height
    # disclaimer is drawn here (dark text, readable on the floor) instead of the default light one
    for y in range(y1, H):
        k = (y - y1) / (H - y1)
        c = tuple(int(bottom[i] * (1 - 0.45 * k) + (150, 110, 215)[i] * 0.45 * k) for i in range(3))
        d.line((0, y, W, y), fill=c)
    if t >= 14.0:
        msg = DISC
        d.text((W / 2 - d.textlength(msg, font=FR[34]) / 2, 1240), msg, font=FR[34], fill=(60, 40, 110))


# ---------- audio ----------
SR = ms.SR


def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


def tt(d):
    return np.arange(int(d * SR)) / SR


def boing(d=0.4):
    x = tt(d); f = 190 + 260 * np.sin(np.pi * np.minimum(x / d, 1)) ** 0.7
    return 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 6) * np.minimum(x / 0.005, 1)


def whoosh(d=0.5, fc=2500):
    x = tt(d); n = np.random.default_rng(int(d * 100)).standard_normal(len(x))
    return 0.35 * lp(n, fc) * np.sin(np.pi * x / d) ** 2


def punch():
    x = tt(0.35); n = np.random.default_rng(3).standard_normal(len(x))
    return (0.8 * np.sin(2 * np.pi * np.cumsum(120 * np.exp(-x * 14) + 45) / SR) * np.exp(-x * 11)
            + 0.45 * lp(n, 3500) * np.exp(-x * 35))


def pop():
    x = tt(0.25)
    return 0.6 * np.sin(2 * np.pi * np.cumsum(1300 * np.exp(-x * 18) + 250) / SR) * np.exp(-x * 20)


def chime(notes=(880, 1320, 1760), d=0.9, amp=0.25):
    x = tt(d)
    return amp * sum(np.sin(2 * np.pi * f * x) * np.exp(-x * 5) / (1 + i) for i, f in enumerate(notes))


def growl(d=1.2):
    x = tt(d); saw = 2 * ((70 * x) % 1) - 1
    return 0.55 * lp(saw * (0.6 + 0.4 * np.sin(2 * np.pi * 24 * x)), 700) * np.sin(np.pi * x / d) ** 0.6


def gulp(d=0.5):
    x = tt(d); f = 420 - 700 * (x % 0.22) * (x < 0.44)
    return 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-(x % 0.22) * 9) * (x < 0.44)


def sting(d=1.0):
    x = tt(d)
    return 0.3 * (np.sin(2 * np.pi * 466 * x) + np.sin(2 * np.pi * 494 * x) + 0.5 * np.sin(2 * np.pi * 233 * x)) * np.exp(-x * 3.5)


def rumble(d=2.0):
    x = tt(d); n = np.random.default_rng(5).standard_normal(len(x))
    return 0.6 * lp(n, 150) * np.sin(np.pi * x / d) ** 1.5


SFX = [(0.42, boing()), (3.05, whoosh(0.7)), (4.0, growl()), (5.98, punch()), (6.98, punch() * 0.7),
       (8.35, chime((523, 784, 1047), 0.9)), (8.95, whoosh(0.5, 4000)), (10.33, punch()), (11.73, punch() * 1.2),
       (13.0, pop()), (13.05, chime((784, 988, 1319), 1.2, 0.3)), (13.38, boing(0.35)), (14.32, boing(0.35)),
       (15.17, boing(0.35)), (16.1, whoosh(0.9, 3000)), (17.27, boing(0.35)), (18.07, boing(0.35)),
       (18.9, rumble(2.2)), (20.2, gulp()), (20.9, sting())]


def make_audio(path, dur=DUR, *a, **k):
    ms.quvnoq("_music_tmp.wav", dur)
    with wave.open("_music_tmp.wav") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64).reshape(-1, 2) / 32768
    x = x * 0.75
    for t0, s in SFX:
        i = int(t0 * SR)
        n = min(len(s), len(x) - i)
        if n > 0:
            x[i:i + n] += s[:n, None]
    x = np.tanh(x * 1.2) / 1.2
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    os.remove("_music_tmp.wav")


def defs(name):
    return [(a, b, txt, renderer) for a, b, txt in SCENES]


if __name__ == "__main__":
    render_3d()
    v3.defs = defs
    v3.base = base
    v3.badge = lambda d, t: None
    v3.lofi = make_audio
    v3.DISCLAIMER = ""
    v3.render("capsy_headache")
    os.replace("capsy_headache_v3.mp4", "capsy_headache.mp4")
    os.replace("capsy_headache_v3.srt", "capsy_headache.srt")
