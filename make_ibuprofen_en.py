"""English (US) voiced 3D Short: "How does ibuprofen stop pain?" for the 'How Medicines Work' US channel.

  python3 make_ibuprofen_en.py -> ibuprofen_3d_en.mp4 + .srt  (24.4 s, 1080x1920, narrated, loops)
3D layer: 3d/ibuprofen.html (three.js) via 3d/render3d.js; narration: Kokoro (tts_en.py); music: lo-fi.
"""
import math, os, shutil, subprocess
import make_v3 as v3
import make_para_3d as p3
import make_para_3d_en as pe
from make_video import W, F, CYAN, RED, WHITE, GREEN
from make_antibiotics import label, check

CX = W / 2
ORANGE, YELLOW = (255, 150, 60), (255, 225, 80)
LINES = [
    (0.0, 2.6, "How does ibuprofen stop pain?", "hook"),
    (2.6, 7.4, "When tissue is injured, cells release prostaglandins, chemicals that make nerves more sensitive to pain.", "injury"),
    (7.4, 11.6, "An enzyme called COX is the factory that makes those prostaglandins.", "cox"),
    (11.6, 16.4, "Ibuprofen blocks the COX enzyme, so your body makes fewer prostaglandins.", "block"),
    (16.4, 20.6, "Fewer pain signals reach your brain, so the pain and inflammation ease.", "calm"),
    (20.6, 24.4, "Always follow the label, or ask a pharmacist. And subscribe for more!", "hook"),
]
FR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "3d", "frames", "ibu")


def overlays(k, d, L, t):
    if k == 0:
        label(d, CX, 205, "IBUPROFEN", F[88], (255, 160, 70))
        label(d, CX, 905, "how it stops pain", F[56], WHITE)
    elif k == 1:
        label(d, CX, 250, "INJURED CELL", F[72], WHITE)
        if L > 1.2:
            label(d, CX, 900, "prostaglandins", F[56], ORANGE)
    elif k == 2:
        label(d, CX, 250, "COX ENZYME", F[72], CYAN)
        label(d, CX, 900, "makes prostaglandins", F[56], ORANGE)
    elif k == 3:
        label(d, CX, 250, "IBUPROFEN vs COX", F[72], (255, 160, 70))
        if L > 1.5:
            label(d, CX, 880, "BLOCKED", F[88], RED)
    elif k == 4:
        label(d, CX, 250, "PAIN SIGNAL", F[72], WHITE)
        label(d, CX, 880, "pain eases", F[88], GREEN)
    else:
        label(d, CX, 205, "IBUPROFEN", F[88], (255, 160, 70))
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
        subprocess.run(["node", "3d/render3d.js", out, sc, str(l0), str(l1), "30", str(a), "ibuprofen.html"],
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
    v3.render("ibuprofen_3d_en")
    os.replace("ibuprofen_3d_en_v3.mp4", "ibuprofen_3d_en.mp4")
    os.replace("ibuprofen_3d_en_v3.srt", "ibuprofen_3d_en.srt")
