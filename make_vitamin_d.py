"""3D Short (Uzbek): "Vitamin D: ko'p ichsangiz nima bo'ladi?"

  python3 make_vitamin_d.py -> vitamin_d_3d.mp4 + .srt   (22.5 s, 1080x1920, Shorts-safe, loops)
3D layer: 3d/vitamind.html (scenes hook/sun/bone/pile/kidney) rendered by 3d/render3d.js.
Needs: cd 3d && npm ci
Story: skin makes vitamin D in sunlight -> calcium absorption -> fat-soluble, excess builds up -> high blood
calcium -> nausea, kidney damage. Adult upper limit 4000 IU/day unless a doctor prescribes more.
"""
import math, os, shutil, subprocess
import make_v3 as v3
import make_para_3d as p3
from make_video import W, F, CYAN, RED, WHITE, GREEN, YEL
from make_antibiotics import label
from make_paracetamol import warn_tri

CX = W / 2
GOLD = (255, 200, 60)
SCENES = [
    (0.0, 2.5, "Vitamin D ni ko'p ichsangiz nima bo'ladi?", "hook"),
    (2.5, 7.0, "Terimiz uni quyosh nurida hosil qiladi. Qishda esa bu kamayadi.", "sun"),
    (7.0, 11.5, "U kalsiy so'rilishiga yordam beradi, suyaklarni mustahkamlaydi.", "bone"),
    (11.5, 16.5, "Ortiqchasi organizmda to'planib, qonda kalsiyni ko'paytiradi.", "pile"),
    (16.5, 20.5, "Bu ko'ngil aynishi va buyrak shikastlanishiga olib kelishi mumkin.", "kidney"),
    (20.5, 22.5, "Dozani shifokor bilan aniqlang!", "hook"),
]
FR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "3d", "frames", "vitamind")


def overlays(k, d, L, t):
    if k in (0, 5):
        label(d, CX, 250, "VITAMIN D", F[110], GOLD)
        label(d, CX, 925, "ko'pi ham zararmi?", F[56], WHITE)
    elif k == 1:
        label(d, CX, 250, "QUYOSH + TERI", F[72], GOLD)
        if L > 2.8:
            label(d, CX, 925, "qishda kamroq", F[56], CYAN)
    elif k == 2:
        label(d, CX, 250, "SUYAKLAR", F[88], WHITE)
        label(d, CX, 925, "kalsiy so'riladi", F[56], GREEN)
    elif k == 3:
        label(d, CX, 250, "ORTIQCHA DOZA", F[72], RED)
        if L > 1.6:
            label(d, CX, 900, "kattalarga kuniga", F[56], WHITE)
            label(d, CX, 965, "4000 XB dan oshirmang", F[56], WHITE)
    else:
        warn_tri(d, CX, 290, 0.5 + 0.03 * math.sin(t * 8), 1.0)
        if L > 0.6:
            label(d, CX, 925, "BUYRAK XAVF OSTIDA", F[72], RED)


def render_3d():
    for k, (a, b, _, sc) in enumerate(SCENES):
        out = os.path.join(FR, f"s{k}")
        n = round((b - a) * 30)
        if os.path.isdir(out) and len(os.listdir(out)) == n:
            continue
        shutil.rmtree(out, ignore_errors=True)
        l0, l1 = (0, 2.0) if k == 5 else (0, b - a)      # hook is 2 s periodic: end on the opening pose
        subprocess.run(["node", "3d/render3d.js", out, sc, str(l0), str(l1), "30", str(a), "vitamind.html"],
                       check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    p3.SCENES, p3.FR_DIR, p3.overlays = SCENES, FR, overlays
    render_3d()
    v3.defs = p3.defs
    v3.render("vitamin_d_3d")
    os.replace("vitamin_d_3d_v3.mp4", "vitamin_d_3d.mp4")
    os.replace("vitamin_d_3d_v3.srt", "vitamin_d_3d.srt")
