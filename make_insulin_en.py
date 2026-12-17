"""English (US) voiced 3D history Short: "The discovery of insulin" for the 'How Medicines Work' US channel.

  python3 make_insulin_en.py -> insulin_history_en.mp4 + .srt  (24.4 s, 1080x1920, narrated, loops)
3D layer: 3d/insulin.html via 3d/render3d.js; narration: Kokoro (tts_en.py); music: lo-fi.
"""
import math, os, shutil, subprocess
import make_v3 as v3
import make_para_3d as p3
import make_para_3d_en as pe
from make_video import W, F, CYAN, RED, WHITE, GREEN
from make_antibiotics import label

CX = W / 2
GOLD = (255, 200, 60)
LINES = [
    (0.0, 2.6, "Before 1922, diabetes was a death sentence.", "hook"),
    (2.6, 7.4, "Sugar piled up in the blood, but cells couldn't let it in, so they starved.", "locked"),
    (7.4, 11.6, "In 1922, Banting and Best discovered insulin.", "vial"),
    (11.6, 16.4, "Insulin works like a key that opens the cell's door for sugar.", "key"),
    (16.4, 20.6, "A 14-year-old boy was the first patient, and it kept him alive.", "syringe"),
    (20.6, 24.4, "It controls diabetes, it doesn't cure it. Subscribe for more!", "end"),
]
FR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "3d", "frames", "insulin_en")


def overlays(k, d, L, t):
    if k == 0:
        label(d, CX, 270, "DIABETES", F[88], CYAN)
        label(d, CX, 925, "before 1922", F[56], WHITE)
    elif k == 1:
        label(d, CX, 250, "CELL", F[88], WHITE)
        label(d, CX - 250, 900, "sugar", F[56], WHITE)
        label(d, CX + 250, 900, "door locked", F[56], RED)
    elif k == 2:
        label(d, CX, 250, "1922", F[110], GOLD)
        if L > 1.0:
            label(d, CX, 925, "Banting & Best", F[56], WHITE)
    elif k == 3:
        label(d, CX, 250, "INSULIN = KEY", F[72], GOLD)
        if L > 2.0:
            label(d, CX, 900, "sugar gets in", F[56], GREEN)
    elif k == 4:
        label(d, CX, 250, "AGE 14", F[88], WHITE)
        label(d, CX, 925, "first patient, 1922", F[56], GOLD)
    else:
        label(d, CX, 205, "MEDICINE HISTORY", F[72], CYAN)
        pl = 1 + 0.05 * math.sin(t * 7)
        bw, bh = 640 * pl, 112 * pl
        d.rounded_rectangle((CX - bw / 2, 985 - bh / 2, CX + bw / 2, 985 + bh / 2), 40, fill=(230, 30, 50))
        v3.text_c(d, 985 - 40, "SUBSCRIBE", F[72], WHITE, 1.0, base=(230, 30, 50))


def render_3d():
    for k, (a, b, _, sc) in enumerate(LINES):
        out = os.path.join(FR, f"s{k}")
        n = round((b - a) * 30)
        if os.path.isdir(out) and len(os.listdir(out)) == n:
            continue
        shutil.rmtree(out, ignore_errors=True)
        l0, l1 = (0.2, 4.0) if k == 5 else (0, b - a)     # hook is 2 s periodic: end on the opening pose
        subprocess.run(["node", "3d/render3d.js", out, sc, str(l0), str(l1), "30", str(a), "insulin.html"],
                       check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    p3.SCENES = LINES
    p3.FR_DIR = FR
    p3.overlays = overlays
    pe.LINES = LINES
    render_3d()
    v3.defs = p3.defs
    v3.badge = pe.badge
    v3.lofi = pe.make_audio
    v3.DISCLAIMER = "For education only. Not medical advice."
    v3.render("insulin_history_en")
    os.replace("insulin_history_en_v3.mp4", "insulin_history_en.mp4")
    os.replace("insulin_history_en_v3.srt", "insulin_history_en.srt")
