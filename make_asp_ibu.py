"""3D Short (Uzbek): "Ibuprofen + aspirin: birga ichish mumkinmi?"  (series 'Bu dorini birga ichma', ep. 2)

  python3 make_asp_ibu.py -> asp_ibu_3d.mp4 + .srt   (22.5 s, 1080x1920, Shorts-safe, loops)
3D layer: 3d/ibuprofen.html (scenes duo/cox2/shield/weaken/risk) rendered by 3d/render3d.js.
"""
import math, os, shutil, subprocess
import make_v3 as v3
import make_para_3d as p3
from make_video import W, F, CYAN, RED, WHITE, GREEN
from make_antibiotics import label
from make_paracetamol import warn_tri

CX = W / 2
ORANGE, ACID = (255, 160, 70), (255, 110, 60)
SCENES = [
    (0.0, 2.5, "Ibuprofen bilan aspirinni birga ichish mumkinmi?", "duo"),
    (2.5, 7.0, "Ikkalasi ham COX fermentini to'sib qo'yadi.", "cox2"),
    (7.0, 11.5, "COX me'dani himoya qiluvchi prostaglandinlarni ham yasaydi.", "shield"),
    (11.5, 16.5, "Ikki dori birga bo'lsa, himoya yanada kamayadi.", "weaken"),
    (16.5, 20.5, "Me'da yarasi va qon ketish xavfi oshadi.", "risk"),
    (20.5, 22.5, "Shifokor bilan maslahatlashing!", "duo"),
]
FR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "3d", "frames", "aspibu")


def overlays(k, d, L, t):
    if k in (0, 5):
        label(d, CX, 290, "IBUPROFEN + ASPIRIN", F[56], CYAN)
        label(d, CX, 520, "+", F[110], WHITE)
        label(d, CX, 925, "birga ichish xavflimi?", F[56], WHITE)
    elif k == 1:
        label(d, CX, 250, "COX FERMENTI", F[72], CYAN)
        label(d, CX, 900, "ikkalasi uni to'sadi", F[56], ORANGE)
    elif k == 2:
        label(d, CX, 250, "ME'DA DEVORI", F[72], WHITE)
        label(d, CX, 900, "himoya shilliq qavati", F[56], GREEN)
    elif k == 3:
        label(d, CX, 250, "ME'DA DEVORI", F[72], WHITE)
        if L > 1.0:
            label(d, CX, 880, "himoya kamayadi", F[72], ACID)
    else:
        warn_tri(d, CX, 290, 0.5 + 0.03 * math.sin(t * 8), 1.0)
        if L > 0.6:
            label(d, CX, 880, "YARA XAVFI ↑", F[88], RED)


def render_3d():
    for k, (a, b, _, sc) in enumerate(SCENES):
        out = os.path.join(FR, f"s{k}")
        n = round((b - a) * 30)
        if os.path.isdir(out) and len(os.listdir(out)) == n:
            continue
        shutil.rmtree(out, ignore_errors=True)
        l0, l1 = (0.5, 2.5) if k == 5 else (0, b - a)      # duo is 2 s periodic: end on the opening pose
        subprocess.run(["node", "3d/render3d.js", out, sc, str(l0), str(l1), "30", str(a), "ibuprofen.html"],
                       check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    p3.SCENES, p3.FR_DIR, p3.overlays = SCENES, FR, overlays
    render_3d()
    v3.defs = p3.defs
    v3.render("asp_ibu_3d")
    os.replace("asp_ibu_3d_v3.mp4", "asp_ibu_3d.mp4")
    os.replace("asp_ibu_3d_v3.srt", "asp_ibu_3d.srt")
