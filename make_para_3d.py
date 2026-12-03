"""3D version of the paracetamol + alcohol Short (three.js layer rendered by 3d/render3d.js, composited with PIL).

  python3 make_para_3d.py  -> para_alkogol_3d.mp4 + .srt   (22.5 s, 1080x1920, Shorts-safe, loops)
Needs: cd 3d && npm install three@0.160.0   (Chromium + Playwright for Node are pre-installed here)
"""
import math, os, subprocess, sys
from PIL import Image
import make_v3 as v3
from make_video import W, F, CYAN, RED, YEL, WHITE, GREEN, FPS
from make_antibiotics import label, check
from make_paracetamol import warn_tri

AMBER = (235, 165, 50)
ORANGE = (255, 150, 60)
CX = W / 2
FR_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "3d", "frames")
Y0 = 190                      # the 3D layer (1080x850) sits in the Shorts-safe zone y 190..1040

# (start, end, subtitle, 3D scene)
SCENES = [
    (0.0, 2.5, "Spirtdan keyin paratsetamol ichasizmi? To'xtang!", "hook"),
    (2.5, 7.0, "Paratsetamol jigarda parchalanadi. Bunda ozgina zaharli modda hosil bo'ladi.", "liver_in"),
    (7.0, 11.5, "Odatda jigar uni tezda zararsizlantiradi.", "clean"),
    (11.5, 16.5, "Spirt esa jigarni charchatadi, zaharli modda to'planib qoladi.", "alcohol"),
    (16.5, 20.5, "Natijada jigar shikastlanish xavfi oshadi.", "risk"),
    (20.5, 22.5, "Doza haqida shifokordan so'rang!", "hook"),
]


def render_3d():
    os.makedirs(FR_DIR, exist_ok=True)
    for k, (a, b, _, sc) in enumerate(SCENES):
        out = os.path.join(FR_DIR, f"s{k}")
        n = len([f for f in os.listdir(out)]) if os.path.isdir(out) else 0
        if n == round((b - a) * FPS):
            continue
        subprocess.run(["node", "3d/render3d.js", out, sc, "0", str(b - a), str(FPS), str(a)], check=True,
                       stdout=subprocess.DEVNULL)


def frame3d(k):
    def r(img, t, L):
        a = SCENES[k][0]
        i = min(int(round(L * FPS)), round((SCENES[k][1] - a) * FPS) - 1)
        fr = Image.open(os.path.join(FR_DIR, f"s{k}", f"{i:04d}.png")).convert("RGBA")
        img.paste(fr, (0, Y0), fr)
    return r


def overlays(k, d, L, t):
    if k == 0 or k == 5:
        label(d, CX, 290, "PARATSETAMOL", F[72], CYAN)
        label(d, CX, 520, "+", F[110], WHITE)
        label(d, CX, 835, "+ SPIRT", F[88], AMBER)
        label(d, CX, 965, "birga ichish xavflimi?", F[56], WHITE)
    elif k == 1:
        label(d, CX, 250, "JIGAR", F[88], WHITE)
        if L > 1.8:
            label(d, CX, 900, "ozgina zaharli modda", F[56], ORANGE)
    elif k == 2:
        label(d, CX, 250, "JIGAR", F[88], WHITE)
        if L > 1.6:
            check(d, CX - 345, 925, 0.9)
            label(d, CX + 50, 900, "jigar zararsizlantiradi", F[56], GREEN)
    elif k == 3:
        label(d, CX - 250, 250, "JIGAR", F[72], WHITE)
        label(d, CX + 300, 290, "SPIRT", F[72], AMBER)
        if L > 1.4:
            label(d, CX, 900, "zaharli modda to'planadi", F[56], ORANGE)
    elif k == 4:
        warn_tri(d, CX, 290, 0.5 + 0.03 * math.sin(t * 8), 1.0)
        if L > 0.8:
            label(d, CX, 900, "xavf oshadi", F[88], RED)


def defs(name):
    out = []
    for k, (a, b, txt, _) in enumerate(SCENES):
        def r(img, t, L, k=k):
            frame3d(k)(img, t, L)
            from PIL import ImageDraw
            overlays(k, ImageDraw.Draw(img), L, t)
        out.append((a, b, txt, r))
    return out


if __name__ == "__main__":
    render_3d()
    v3.defs = defs
    v3.render("para_alkogol_3d")
