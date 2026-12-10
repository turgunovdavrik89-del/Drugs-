"""3D history Short (Uzbek): "Emlash tarixi: chechak qanday yo'q qilindi"  (series 'Dorilar tarixi', ep. 2)

  python3 make_vaccine.py -> emlash_tarixi_3d.mp4 + .srt   (22.5 s, 1080x1920, Shorts-safe, loops)
3D layer: 3d/vaccine.html (scenes hook/syringe/memory/defend/gone) rendered by 3d/render3d.js.
Story: smallpox -> 1796 Jenner's first vaccination -> immune memory + antibodies -> eradicated 1980 (WHO).
"""
import math, os, shutil, subprocess
import make_v3 as v3
import make_para_3d as p3
from make_video import W, F, CYAN, RED, WHITE, GREEN, YEL
from make_antibiotics import label

CX = W / 2
GOLD, PINK = (255, 200, 60), (255, 150, 170)
SCENES = [
    (0.0, 2.5, "Bu virus yuz millionlab odamni o'ldirgan.", "hook"),
    (2.5, 7.0, "1796-yil: Jenner sigir chechagi bilan birinchi emlashni qildi.", "syringe"),
    (7.0, 11.5, "Immun hujayralar virusni tanib, eslab qoldi.", "memory"),
    (11.5, 16.5, "Haqiqiy chechak kelganda antitanalar uni to'xtatdi.", "defend"),
    (16.5, 20.5, "1980-yil: chechak butunlay yo'q qilindi.", "gone"),
    (20.5, 22.5, "Obuna bo'ling: keyingi tarix kutmoqda!", "end"),
]
FR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "3d", "frames", "vaccine")


def overlays(k, d, L, t):
    if k == 0:
        label(d, CX, 270, "CHECHAK VIRUSI", F[72], RED)
        label(d, CX, 925, "1980-yilgacha", F[56], WHITE)
    elif k == 1:
        label(d, CX, 250, "1796 · JENNER", F[72], GOLD)
        label(d, CX, 925, "birinchi emlash", F[56], WHITE)
    elif k == 2:
        label(d, CX, 250, "IMMUN HUJAYRA", F[72], WHITE)
        if L > 1.8:
            label(d, CX, 900, "virusni eslab qoladi", F[56], GREEN)
    elif k == 3:
        label(d, CX, 250, "ANTITANALAR", F[72], GREEN)
        if L > 2.4:
            label(d, CX, 900, "virus to'xtaydi", F[56], WHITE)
    elif k == 4:
        label(d, CX, 250, "1980", F[110], GOLD)
        if L > 1.6:
            label(d, CX, 925, "yer yuzidan yo'qoldi", F[56], GREEN)
    else:
        label(d, CX, 205, "DORILAR TARIXI", F[88], CYAN)
        pl = 1 + 0.05 * math.sin(t * 7)
        bw, bh = 800 * pl, 112 * pl
        d.rounded_rectangle((CX - bw / 2, 985 - bh / 2, CX + bw / 2, 985 + bh / 2), 40, fill=(230, 30, 50))
        v3.text_c(d, 985 - 40, "OBUNA BO'LING", F[72], WHITE, 1.0, base=(230, 30, 50))


def render_3d():
    for k, (a, b, _, sc) in enumerate(SCENES):
        out = os.path.join(FR, f"s{k}")
        n = round((b - a) * 30)
        if os.path.isdir(out) and len(os.listdir(out)) == n:
            continue
        shutil.rmtree(out, ignore_errors=True)
        subprocess.run(["node", "3d/render3d.js", out, sc, "0", str(b - a), "30", str(a), "vaccine.html"],
                       check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    p3.SCENES, p3.FR_DIR, p3.overlays = SCENES, FR, overlays
    render_3d()
    v3.defs = p3.defs
    v3.render("emlash_tarixi_3d")
    os.replace("emlash_tarixi_3d_v3.mp4", "emlash_tarixi_3d.mp4")
    os.replace("emlash_tarixi_3d_v3.srt", "emlash_tarixi_3d.srt")
