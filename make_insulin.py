"""3D history Short (Uzbek): "Insulin tarixi: o'lim hukmi qanday bekor qilindi"  (series 'Dorilar tarixi', ep. 1)

  python3 make_insulin.py -> insulin_tarixi_3d.mp4 + .srt   (22.5 s, 1080x1920, Shorts-safe, loops)
3D layer: 3d/insulin.html (scenes hook/locked/vial/key/syringe) rendered by 3d/render3d.js.
Story: sugar (glucose) can't enter cells -> 1922 Banting & Best -> insulin = key that opens the cell gate -> first patient, 14 y.o.
"""
import math, os, shutil, subprocess
import make_v3 as v3
import make_para_3d as p3
from make_video import W, F, CYAN, RED, WHITE, GREEN, YEL
from make_antibiotics import label

CX = W / 2
GOLD, PINK = (255, 200, 60), (255, 150, 170)
SCENES = [
    (0.0, 2.5, "Bir paytlar qandli diabet o'lim hukmi edi.", "hook"),
    (2.5, 7.0, "Qondagi qand hujayraga kira olmasdi, hujayralar och qolardi.", "locked"),
    (7.0, 11.5, "1922-yil: Banting va Best insulinni topdi.", "vial"),
    (11.5, 16.5, "Insulin hujayra eshigini ochadigan kalit.", "key"),
    (16.5, 20.5, "Birinchi bemor, 14 yoshli bola, omon qoldi.", "syringe"),
    (20.5, 22.5, "Obuna bo'ling: keyingi tarix kutmoqda!", "end"),
]
FR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "3d", "frames", "insulin")


def overlays(k, d, L, t):
    if k == 0:
        label(d, CX, 270, "QANDLI DIABET", F[72], CYAN)
        label(d, CX, 925, "1921-yilgacha", F[56], WHITE)
    elif k == 1:
        label(d, CX, 250, "HUJAYRA", F[88], WHITE)
        label(d, CX - 250, 900, "qand", F[56], WHITE)
        label(d, CX + 250, 900, "eshik yopiq", F[56], RED)
    elif k == 2:
        label(d, CX, 250, "1922", F[110], GOLD)
        if L > 1.0:
            label(d, CX, 925, "Banting va Best", F[56], WHITE)
    elif k == 3:
        label(d, CX, 250, "INSULIN = KALIT", F[72], GOLD)
        if L > 2.0:
            label(d, CX, 900, "qand hujayraga kiradi", F[56], GREEN)
    elif k == 4:
        label(d, CX, 250, "14 YOSHLI BEMOR", F[72], WHITE)
        label(d, CX, 925, "1922-yil, yanvar", F[56], GOLD)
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
        subprocess.run(["node", "3d/render3d.js", out, sc, "0", str(b - a), "30", str(a), "insulin.html"],
                       check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    p3.SCENES, p3.FR_DIR, p3.overlays = SCENES, FR, overlays
    render_3d()
    v3.defs = p3.defs
    v3.render("insulin_tarixi_3d")
    os.replace("insulin_tarixi_3d_v3.mp4", "insulin_tarixi_3d.mp4")
    os.replace("insulin_tarixi_3d_v3.srt", "insulin_tarixi_3d.srt")
