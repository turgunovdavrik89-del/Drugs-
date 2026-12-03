"""v3-style Short: "Paratsetamol + spirtli ichimlik" (series 'Bu dorini birga ichma', episode 1).

  python3 make_para_alcohol.py  -> para_alkogol_v3.mp4 + .srt   (22.5 s, Shorts-safe, loops)
"""
import math, random, sys
from PIL import ImageDraw
import make_v3 as v3
from make_video import W, F, FR, CYAN, RED, YEL, WHITE, GREEN, ease
from make_antibiotics import label, check
from make_paracetamol import tablet, warn_tri, ORANGE

AMBER = (235, 165, 50)
LIVER_OK = (170, 70, 60)
LIVER_BAD = (120, 40, 45)
CX, CY = W / 2, 560


def mix(a, b, k):
    k = max(0.0, min(1.0, k))
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def liver(d, cx, cy, s, col, glow=None):
    pts = [(-260, -60), (-180, -140), (0, -150), (180, -120), (270, -60), (230, 0), (80, 60), (-60, 130), (-200, 110), (-270, 30)]
    P = [(cx + x * s, cy + y * s) for x, y in pts]
    if glow is not None:
        d.polygon([(cx + x * s * 1.08, cy + y * s * 1.08) for x, y in pts], outline=glow, width=8)
    d.polygon(P, fill=col, outline=(230, 120, 100))
    d.line((cx - 10 * s, cy - 150 * s, cx + 40 * s, cy + 70 * s), fill=(90, 30, 35), width=int(6 * s))


def glass(d, cx, cy, s, fill=1.0):
    top, bot = cy - 130 * s, cy + 130 * s
    tl, tr, bl, br = cx - 85 * s, cx + 85 * s, cx - 62 * s, cx + 62 * s
    lvl = top + (bot - top) * (1 - fill)
    kx = lambda y, a, b: a + (b - a) * (y - top) / (bot - top)
    if fill > 0:
        d.polygon([(kx(lvl, tl, bl), lvl), (kx(lvl, tr, br), lvl), (br, bot), (bl, bot)], fill=AMBER)
        for k in range(3):
            d.ellipse((cx - 70 * s + k * 55 * s, lvl - 22 * s, cx - 20 * s + k * 55 * s, lvl + 14 * s), fill=(250, 240, 215))
    d.polygon([(tl, top), (tr, top), (br, bot), (bl, bot)], outline=(215, 230, 250), width=6)


def dots(d, cx, cy, n, spread, col, t, seed=1, r=11):
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(0, 6.283)
        rr = rnd.uniform(0.15, 1.0) * spread
        x = cx + math.cos(a) * rr * 1.6 + math.sin(t * 3 + k) * 6
        y = cy + math.sin(a) * rr * 0.6 + math.cos(t * 3 + k) * 6
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)


# ---------------- scenes: (d, t, L) ----------------
def s_hook(d, t, L):
    tablet(d, CX - 230, CY + math.sin(t * 3) * 12, 1.0)
    glass(d, CX + 230, CY, 1.15)
    label(d, CX, CY - 55, "+", F[110], WHITE)
    label(d, CX, 300, "PARATSETAMOL", F[72], CYAN)
    label(d, CX, 790, "+ SPIRT", F[88], AMBER)
    label(d, CX, 930, "birga ichish xavflimi?", F[56], WHITE)


def s_liver(d, t, L):
    liver(d, CX, CY + 20, 1.1, LIVER_OK)
    label(d, CX, 260, "JIGAR", F[88], WHITE)
    a = ease(L / 1.4)
    tablet(d, CX, 380 + (1 - a) * -200 + a * 90, 0.55 * (1 - 0.35 * a))
    if L > 1.8:
        k = ease((L - 1.8) / 0.8)
        dots(d, CX, CY + 20, int(10 * k) + 1, 150, ORANGE, t, 4)
        label(d, CX, 900, "ozgina zaharli modda", F[56], ORANGE)


def s_clean(d, t, L):
    liver(d, CX, CY + 20, 1.1, LIVER_OK, glow=mix((0, 0, 0), GREEN, 0.7 + 0.3 * math.sin(t * 5)))
    label(d, CX, 260, "JIGAR", F[88], WHITE)
    k = ease(L / 2.6)
    dots(d, CX, CY + 20, max(0, int(10 * (1 - k))), 150, ORANGE, t, 4)
    rnd = random.Random(9)
    for i in range(8):                       # green sparkles = detox
        x = CX + rnd.uniform(-250, 250)
        y = CY + 20 + rnd.uniform(-90, 90) - ((t * 60 + i * 40) % 80)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=GREEN)
    if L > 1.6:
        check(d, CX - 345, 905, 0.9)
        label(d, CX + 50, 880, "jigar zararsizlantiradi", F[56], GREEN)


def s_alcohol(d, t, L):
    k = ease(L / 3.0)
    liver(d, CX - 120, CY + 20, 0.95, mix(LIVER_OK, LIVER_BAD, k))
    glass(d, CX + 330, CY - 40, 0.9, fill=1.0 - 0.6 * ease(L / 2.5))
    label(d, CX + 330, 260, "SPIRT", F[72], AMBER)
    label(d, CX - 120, 260, "JIGAR", F[72], WHITE)
    dots(d, CX - 120, CY + 20, 3 + int(18 * k), 150, ORANGE, t, 4)
    for j in range(3):                       # drops flowing from glass to liver
        p = ((t * 0.9 + j / 3) % 1.0)
        x = CX + 330 - 400 * p
        y = CY + 20 - 60 * math.sin(p * math.pi)
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=AMBER)
    if L > 1.4:
        label(d, CX, 880, "zaharli modda to'planadi", F[56], ORANGE)


def s_risk(d, t, L):
    pulse = 0.6 + 0.4 * math.sin(t * 7)
    liver(d, CX, CY + 40, 1.1, LIVER_BAD, glow=mix((60, 0, 0), RED, pulse))
    dots(d, CX, CY + 40, 22, 160, ORANGE, t, 4)
    warn_tri(d, CX, 330, 0.75 + 0.04 * math.sin(t * 8), 1.0)
    if L > 0.8:
        label(d, CX, 890, "xavf oshadi", F[88], RED)


def s_loop(d, t, L):
    s_hook(d, t, 0.3)


def defs(name):
    S = [
        (0.0, 2.5, "Spirtdan keyin paratsetamol ichasizmi? To'xtang!", s_hook),
        (2.5, 7.0, "Paratsetamol jigarda parchalanadi. Bunda ozgina zaharli modda hosil bo'ladi.", s_liver),
        (7.0, 11.5, "Odatda jigar uni tezda zararsizlantiradi.", s_clean),
        (11.5, 16.5, "Spirt esa jigarni charchatadi, zaharli modda to'planib qoladi.", s_alcohol),
        (16.5, 20.5, "Natijada jigar shikastlanish xavfi oshadi.", s_risk),
        (20.5, 22.5, "Doza haqida shifokordan so'rang!", s_loop),
    ]
    return [(a, b, txt, v3.direct(fn)) for a, b, txt, fn in S]


if __name__ == "__main__":
    v3.defs = defs
    v3.render("para_alkogol")
