"""How Drugs Work — Penitsillin, two 30s Shorts versions with karaoke subtitles.
  python3 make_penicillin_v2.py anim    -> penicillin_v2_animatsion.mp4 (+ .srt)
  python3 make_penicillin_v2.py poster  -> penicillin_v2_rasmli.mp4      (+ .srt)
The poster version uses assets/penitsillin_poster1.png and assets/penitsillin_poster2.png.
"""
import math, sys, subprocess
from PIL import Image, ImageDraw, ImageFilter
import make_antibiotics as ab
from make_video import W, H, FPS, DUR, N, F, FR, BG, STARS, CYAN, RED, YEL, WHITE, GREEN, ease, text_c, header, cap, music
from make_antibiotics import label, scene_fleming, scene_wall
import make_penicillin as mp

ab.SCENES = [
    (0.0, 3.5, "Millionlab insonlarni qutqargan dori bu — penitsillin!"),
    (3.5, 8.5, "1928-yilda Aleksandr Fleming Penicillium zamburug'i bakteriyalarni o'ldirishini tasodifan aniqladi."),
    (8.5, 13.5, "Flori va Chein uni toza holda ajratib olishdi. 1945-yilda uchalasi Nobel mukofotini olishdi."),
    (13.5, 17.5, "Penitsillin bakteriya hujayra devorini buzadi va bakteriya halok bo'ladi."),
    (17.5, 21.5, "Organizmdan asosan buyrak orqali o'zgarmagan holda chiqariladi."),
    (21.5, 24.5, "Zotiljam, saramas va skarlatina kasalliklarida qo'llanadi."),
    (24.5, 30.0, "Diqqat: penitsillinga allergiya bo'lishi mumkin. "
                 "Faqat shifokor tavsiyasi bilan qabul qilishni unutmang! Obuna bo'ling!"),
]
ab.GROUPS = ab.build_words()


# ---------- shared ----------
def title_card(d, L):
    """Zastavka: 'PENITSILLIN antibiotigini o'rganamiz!'"""
    a = ease(L / 0.4)
    y = 200 - (1 - a) * 60
    d.rounded_rectangle((60, y, W - 60, y + 190), 40, fill=(200, 40, 60), outline=WHITE, width=5)
    text_c(d, y + 18, "PENITSILLIN", F[88], WHITE, 1.0, base=(200, 40, 60))
    text_c(d, y + 120, "antibiotigini o'rganamiz!", F[56], (255, 230, 120), 1.0, base=(200, 40, 60))


def kidney(d, cx, cy, flip, col=(190, 80, 80)):
    s = -1 if flip else 1
    d.ellipse((cx - 110, cy - 170, cx + 110, cy + 170), fill=col, outline=(240, 140, 130), width=6)
    nx = cx + s * 105
    d.ellipse((nx - 55, cy - 60, nx + 55, cy + 60), fill=(18, 30, 62))
    d.line((cx + s * 60, cy, cx + s * 150, cy + 260), fill=(230, 200, 120), width=14)


def lungs(d, cx, cy, t):
    br = 1 + 0.04 * math.sin(t * 3)
    d.rounded_rectangle((cx - 22, cy - 260, cx + 22, cy - 40), 16, fill=(210, 210, 230))
    for sgn in (-1, 1):
        x = cx + sgn * 160
        d.ellipse((x - 135 * br, cy - 200 * br, x + 135 * br, cy + 220 * br), fill=(240, 140, 170), outline=(255, 190, 210), width=6)
        d.line((cx, cy - 40, x - sgn * 40, cy + 40), fill=(210, 210, 230), width=14)


def chips(d, names, L, y0):
    for k, n in enumerate(names):
        a = ease((L - 0.3 - k * 0.5) / 0.3)
        if a <= 0:
            continue
        w = d.textlength(n, font=F[56]) + 80
        x = W / 2 - w / 2
        y = y0 + k * 120
        d.rounded_rectangle((x, y, x + w, y + 100), 50, fill=(30, 50, 100), outline=CYAN, width=4)
        label(d, W / 2, y + 18, n, F[56], WHITE)


# ---------- version B: animated ----------
def b_hook(d, t, L):
    title_card(d, L)
    mp.penicillium(d, W / 2 - 170, 1000, 1.0, t)
    cap(d, W / 2 + 230, 820 + math.sin(t * 3) * 15, 1.3)


def b_fleming(d, t, L):
    mp.scene_fleming2(d, t, L)


def b_nobel(d, t, L):
    mp.scene_nobel(d, t, L)


def b_wall(d, t, L):
    scene_wall(d, t, L)


def b_kidney(d, t, L):
    kidney(d, W / 2 - 200, 650, False)
    kidney(d, W / 2 + 200, 650, True)
    # pills flowing out through the ureters
    for k in range(6):
        p = ((t * 0.8 + k / 6) % 1.0)
        for sgn in (-1, 1):
            x0, y0 = W / 2 + sgn * 140, 650
            x, y = x0 - sgn * 90 * p, y0 + 300 * p
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=WHITE)
    d.ellipse((W / 2 - 120, 930, W / 2 + 120, 1060), fill=(230, 200, 120))
    label(d, W / 2, 330, "BUYRAK", F[88], (255, 160, 150))
    if L > 1.0:
        label(d, W / 2, 1100, "o'zgarmagan holda chiqadi", F[56], WHITE)


def b_lungs(d, t, L):
    lungs(d, W / 2, 620, t)
    chips(d, ["Zotiljam", "Saramas", "Skarlatina"], L, 900)


def b_outro(d, t, L):
    mp.scene_allergy(d, t, L)


# ---------- version A: poster images ----------
P1 = P2 = None
BLUR = {}


def load_posters():
    global P1, P2
    def up(path):
        im = Image.open(path).convert("RGB")
        im = im.resize((im.width * 4, im.height * 4), Image.LANCZOS)
        return im.filter(ImageFilter.UnsharpMask(radius=3, percent=120, threshold=2))
    P1, P2 = up("assets/penitsillin_poster1.png"), up("assets/penitsillin_poster2.png")
    for key, im in (("1", P1), ("2", P2)):
        sc = max(W / im.width, H / im.height)
        bg = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
        bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
        bg = bg.filter(ImageFilter.GaussianBlur(28))
        BLUR[key] = Image.blend(bg, Image.new("RGB", (W, H), (8, 14, 34)), 0.62)


def panel(img, src, box_a, box_b, k, top=300, bottom=1300, maxw=1000):
    """Ken-Burns: crop interpolated from box_a to box_b (source px of 388x515 image), paste as rounded card."""
    k = ease(k)
    box = [(a + (b - a) * k) * 4 for a, b in zip(box_a, box_b)]
    crop = src.crop(tuple(int(v) for v in box))
    sc = min(maxw / crop.width, (bottom - top) / crop.height)
    crop = crop.resize((int(crop.width * sc), int(crop.height * sc)), Image.LANCZOS)
    x, y = (W - crop.width) // 2, top + ((bottom - top) - crop.height) // 2
    mask = Image.new("L", crop.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, crop.width - 1, crop.height - 1), 34, fill=255)
    sh = ImageDraw.Draw(img)
    sh.rounded_rectangle((x - 8, y - 8, x + crop.width + 8, y + crop.height + 8), 40, fill=WHITE)
    img.paste(crop, (x, y), mask)


def a_frame(img, d, idx, t, L, dur):
    k = L / dur
    if idx == 0:
        img.paste(BLUR["1"])
        panel(img, P1, (0, 0, 388, 515), (20, 20, 368, 480), k, top=430, bottom=1290)
        title_card(d, L)
    elif idx == 1:
        img.paste(BLUR["1"])
        scene_fleming(d, t, L)
        if L > 0.8:
            label(d, W / 2, 1170, "Aleksandr Fleming", F[56], CYAN)
    elif idx == 2:
        img.paste(BLUR["1"])
        mp.scene_nobel(d, t, L)
    elif idx == 3:
        img.paste(BLUR["1"])
        panel(img, P1, (200, 170, 385, 310), (204, 172, 385, 306), k)
        label(d, W / 2, 210, "Asosiy ta'sir", F[72], YEL)
    elif idx == 4:
        img.paste(BLUR["2"])
        panel(img, P2, (0, 363, 388, 478), (0, 363, 250, 478), k)
        label(d, W / 2, 210, "Eliminatsiya: BUYRAK", F[72], YEL)
    elif idx == 5:
        img.paste(BLUR["2"])
        panel(img, P2, (0, 197, 388, 295), (0, 197, 260, 295), k, top=300, bottom=900)
        chips(d, ["Zotiljam", "Saramas", "Skarlatina"], L, 930)
    else:
        img.paste(BLUR["1"])
        panel(img, P1, (25, 425, 365, 475), (25, 425, 365, 475), 0, top=1530, bottom=1680)
        d2 = ImageDraw.Draw(img)
        mp.scene_allergy(d2, t, L)


# ---------- render ----------
B_FUNCS = [b_hook, b_fleming, b_nobel, b_wall, b_kidney, b_lungs, b_outro]


def frame(i, mode):
    t = i / FPS
    img = BG.copy()
    d = ImageDraw.Draw(img)
    idx = next(k for k, (s, e, _) in enumerate(ab.SCENES) if s <= t < e or k == len(ab.SCENES) - 1)
    s, e, _ = ab.SCENES[idx]
    if mode == "anim":
        for sx, sy, sr in STARS:
            tw = 0.5 + 0.5 * math.sin(t * 2 + sx)
            c = int(60 + 80 * tw)
            d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(c, c, c + 30))
        B_FUNCS[idx](d, t, t - s)
    else:
        a_frame(img, d, idx, t, t - s, e - s)
        d = ImageDraw.Draw(img)
    header(d, t)
    ab.subtitles(d, t)
    if t < 0.4 or t > DUR - 0.4:
        k = min(t, DUR - t) / 0.4
        img = Image.blend(Image.new("RGB", (W, H)), img, max(0, k))
    return img


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "anim"
    name = "penicillin_v2_animatsion" if mode == "anim" else "penicillin_v2_rasmli"
    if mode != "anim":
        load_posters()
    ab.write_srt(name + ".srt")
    music("music.wav")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", "music.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart", name + ".mp4"], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i, mode).tobytes())
    p.stdin.close(); p.wait()
    print("done", name)
