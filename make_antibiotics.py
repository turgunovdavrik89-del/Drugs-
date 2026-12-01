"""How Drugs Work — 30s Shorts with karaoke subtitles: "Antibiotiklar qanday ishlaydi?"
Reuses style helpers from make_video.py. Also writes antibiotics_short.srt.
Usage: python3 make_antibiotics.py  -> antibiotics_short.mp4 + antibiotics_short.srt
"""
import math, random, subprocess
from PIL import Image, ImageDraw, ImageFont
from make_video import (W, H, FPS, DUR, N, F, FR, BG, BG2, STARS, CYAN, RED, YEL, WHITE, GREEN,
                        BOLD, ease, text_c, wrap_lines, header, cap, music)

SUB = ImageFont.truetype(BOLD, 80)
SUB_Y = 1400      # top of subtitle line
SUB_MAXW = W - 120
BACT = (110, 210, 120)
VIRUS = (235, 90, 120)
MOLD = (90, 170, 190)

SCENES = [  # (start, end, subtitle text)
    (0.0, 3.5, "Antibiotik shamollashni davolamaydi. Nega?"),
    (3.5, 9.0, "Chunki antibiotik faqat bakteriyalarni o'ldiradi. Shamollash va gripp esa viruslardan."),
    (9.0, 14.0, "Masalan, penitsillin bakteriya devorini buzadi va u yorilib ketadi."),
    (14.0, 19.0, "Uni 1928-yilda Aleksandr Fleming oddiy mog'ordan tasodifan topgan."),
    (19.0, 25.5, "Ammo keraksiz ichilgan antibiotik bakteriyalarni chidamli qiladi. "
                 "Chidamli infeksiyalar har yili 1 milliondan ortiq odamni o'ldiradi."),
    (25.5, 30.0, "Antibiotikni faqat shifokor buyrug'i bilan iching. Obuna bo'ling!"),
]


def build_words():
    """Return list of groups: each group = (start, end, [(word, ws, we), ...])."""
    groups = []
    for s, e, txt in SCENES:
        words = txt.split()
        a, b = s + 0.15, e - 0.25
        weights = [len(w) + 3 for w in words]
        tot = sum(weights)
        t = a
        timed = []
        for w, wt in zip(words, weights):
            dt = (b - a) * wt / tot
            timed.append((w, t, t + dt))
            t += dt
        # chunk into groups of max 3 words / ~18 chars, break after punctuation
        cur = []
        for item in timed:
            cur.append(item)
            chars = sum(len(x[0]) + 1 for x in cur)
            if len(cur) == 3 or chars > 14 or item[0][-1] in ".?!,":
                groups.append(cur); cur = []
        if cur:
            groups.append(cur)
    return [(g[0][1], g[-1][2], g) for g in groups]


GROUPS = build_words()


def write_srt(path):
    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    with open(path, "w", encoding="utf-8") as f:
        for k, (s, e, g) in enumerate(GROUPS, 1):
            f.write(f"{k}\n{ts(s)} --> {ts(e)}\n{' '.join(w for w, _, _ in g)}\n\n")


def subtitles(d, t):
    for s, e, g in GROUPS:
        if s <= t < e + 0.12:
            pop = ease((t - s) / 0.15)
            y = SUB_Y + (1 - pop) * 30
            line = " ".join(w for w, _, _ in g)
            font = SUB
            while d.textlength(line, font=font) > SUB_MAXW:
                font = ImageFont.truetype(BOLD, font.size - 4)
            total = d.textlength(line, font=font)
            x = (W - total) / 2
            for w, ws, we in g:
                col = YEL if ws <= t < we else WHITE
                d.text((x, y), w, font=font, fill=col, stroke_width=9, stroke_fill=(8, 12, 28))
                x += d.textlength(w + " ", font=font)
            return


def label(d, x, y, s, font, fill):
    w = d.textlength(s, font=font)
    d.text((x - w / 2, y), s, font=font, fill=fill, stroke_width=5, stroke_fill=(8, 12, 28))


def bacterium(d, cx, cy, s=1.0, col=BACT, t=0.0, wall=1.0, armor=False):
    w, h = 300 * s, 130 * s
    # flagella
    for k in (-1, 1):
        pts = [(cx + w / 2 + i * 8 * s, cy + k * 25 * s + math.sin(t * 10 + i * 0.6) * 14 * s) for i in range(14)]
        d.line(pts, fill=col, width=max(2, int(5 * s)))
    if armor:
        d.rounded_rectangle((cx - w / 2 - 14 * s, cy - h / 2 - 14 * s, cx + w / 2 + 14 * s, cy + h / 2 + 14 * s),
                            h / 2 + 14 * s, outline=RED, width=max(3, int(12 * s)))
    outline = (40, 120, 60)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), h / 2, fill=col,
                        outline=outline, width=max(2, int(10 * s * wall)) if wall > 0.05 else 0)
    # inner DNA squiggle
    pts = [(cx - w * 0.3 + i * w * 0.05, cy + math.sin(i * 1.2 + t * 3) * 18 * s) for i in range(13)]
    d.line(pts, fill=(60, 150, 80), width=max(2, int(6 * s)))


def virus(d, cx, cy, r, t, col=VIRUS):
    for k in range(12):
        a = k / 12 * 2 * math.pi + t * 0.5
        x1, y1 = cx + math.cos(a) * r, cy + math.sin(a) * r
        x2, y2 = cx + math.cos(a) * (r + 45), cy + math.sin(a) * (r + 45)
        d.line((x1, y1, x2, y2), fill=col, width=8)
        d.ellipse((x2 - 14, y2 - 14, x2 + 14, y2 + 14), fill=col)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col, outline=(255, 160, 180), width=6)
    for k in range(5):
        a = k * 1.3
        d.ellipse((cx + math.cos(a) * r * .45 - 14, cy + math.sin(a) * r * .45 - 14,
                   cx + math.cos(a) * r * .45 + 14, cy + math.sin(a) * r * .45 + 14), fill=(190, 60, 90))


def check(d, x, y, s, col=GREEN):
    d.line([(x - 40 * s, y), (x - 10 * s, y + 35 * s), (x + 50 * s, y - 40 * s)], fill=col, width=int(16 * s))


def cross(d, x, y, s, col=RED):
    d.line((x - 40 * s, y - 40 * s, x + 40 * s, y + 40 * s), fill=col, width=int(16 * s))
    d.line((x - 40 * s, y + 40 * s, x + 40 * s, y - 40 * s), fill=col, width=int(16 * s))


def scene_hook(d, t, L):
    a = ease(L / 0.5)
    virus(d, W / 2 + 200, 700, 110, t)
    cap(d, W / 2 - 250 + math.sin(t * 3) * 15, 700, 1.4)
    label(d, W / 2 - 25, 640, "?", F[110], WHITE)
    if L > 1.2:
        cross(d, W / 2 + 200, 700, 2.0 * ease((L - 1.2) / 0.3), col=YEL)
    label(d, W / 2, 950, "ANTIBIOTIK", F[110], YEL)
    label(d, W / 2, 1090, "qanday ishlaydi?", F[72], WHITE)


def scene_bact_vs_virus(d, t, L):
    bacterium(d, W / 2 - 230, 620, 0.75, t=t)
    label(d, W / 2 - 230, 740, "BAKTERIYA", F[56], BACT)
    virus(d, W / 2 + 250, 620, 85, t)
    label(d, W / 2 + 250, 740, "VIRUS", F[56], VIRUS)
    # pills fly to both
    k = ease((L - 0.6) / 1.4)
    cap(d, W / 2 - 230, 1150 - 420 * k, 0.6)
    if L < 2.6:
        cap(d, W / 2 + 250, 1150 - 420 * k, 0.6)
    else:  # bounces off virus
        b = ease((L - 2.6) / 0.8)
        cap(d, W / 2 + 250 + 260 * b, 730 + 300 * b, 0.6)
    if L > 2.2:
        check(d, W / 2 - 230, 930, 1.3 * ease((L - 2.2) / 0.3))
    if L > 3.0:
        cross(d, W / 2 + 250, 930, 1.3 * ease((L - 3.0) / 0.3))
    if L > 3.4:
        label(d, W / 2, 1100, "Shamollash, gripp = VIRUS", F[56], WHITE)


def scene_wall(d, t, L):
    label(d, W / 2, 330, "PENITSILLIN", F[72], YEL)
    burst = ease((L - 2.6) / 1.2)
    wall = 1 - ease((L - 1.0) / 1.5)
    cx, cy = W / 2, 760
    if burst < 0.02:
        shake = math.sin(t * 40) * 8 * (1 - wall)
        bacterium(d, cx + shake, cy, 1.4, t=t, wall=wall)
        # pills attacking the wall
        for k in range(6):
            a = k / 6 * 2 * math.pi + t
            rr = 360 - 120 * ease(L / 1.2)
            cap(d, cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.7, 0.35)
        if wall < 0.9:
            label(d, W / 2, 1000, "Devor yemirilmoqda...", F[56], WHITE)
    else:
        rnd = random.Random(5)
        for k in range(22):
            a = rnd.uniform(0, 2 * math.pi)
            sp = rnd.uniform(200, 480)
            x = cx + math.cos(a) * sp * burst
            y = cy + math.sin(a) * sp * burst * 0.8
            r = rnd.uniform(14, 34) * (1 - 0.6 * burst)
            d.ellipse((x - r, y - r, x + r, y + r), fill=BACT if k % 3 else (60, 150, 80))
        label(d, W / 2, 1000, "YORILDI!", F[88], RED)


def scene_fleming(d, t, L):
    cx, cy, R = W / 2, 720, 330
    d.ellipse((cx - R - 20, cy - R - 20, cx + R + 20, cy + R + 20), fill=(200, 215, 235))
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(235, 225, 170))
    halo = 70 + 110 * ease((L - 0.8) / 2.0)
    rnd = random.Random(11)
    for _ in range(110):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(0, R - 20)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        dist = math.hypot(x - cx + 60, y - cy + 40)
        if dist < halo:
            continue
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(220, 170, 60))
    mx, my = cx - 60, cy - 40
    d.ellipse((mx - halo, my - halo, mx + halo, my + halo), outline=(255, 255, 255), width=3)
    for k in range(9):
        a = k / 9 * 2 * math.pi + 0.3
        r = 34 + (k % 3) * 8
        d.ellipse((mx + math.cos(a) * 38 - r, my + math.sin(a) * 38 - r, mx + math.cos(a) * 38 + r, my + math.sin(a) * 38 + r), fill=MOLD)
    d.ellipse((mx - 40, my - 40, mx + 40, my + 40), fill=(60, 140, 160))
    a = ease(L / 0.5)
    label(d, W / 2, 230, "1928", F[110], YEL)
    if L > 1.6:
        label(d, W / 2, 1090, "Mog'or bakteriyalarni o'ldirdi", F[56], WHITE)
    if L > 0.6:
        label(d, mx, my + 75, "MOG'OR", F[40], (150, 230, 250))


def scene_resist(d, t, L):
    cols, rows = 5, 4
    sp_x, sp_y = 190, 150
    x0, y0 = W / 2 - (cols - 1) * sp_x / 2, 470
    kill = ease((L - 0.8) / 1.2)
    grow = ease((L - 2.6) / 1.5)
    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c
            x, y = x0 + c * sp_x, y0 + r * sp_y
            survivor = idx == 7
            if survivor:
                bacterium(d, x, y, 0.42, t=t, col=(230, 120, 110), armor=True)
            elif grow > 0 and (idx * 37 % 19) / 19 < grow:
                bacterium(d, x, y, 0.42, t=t, col=(230, 120, 110), armor=True)
            elif kill < 1:
                g = int(110 + (90 - 110) * kill)
                bacterium(d, x, y, 0.42 * (1 - 0.5 * kill), t=t, col=(g, int(210 - 120 * kill), int(120 - 30 * kill)))
    if L < 2.0:
        for k in range(4):
            cap(d, W / 2 - 300 + k * 200, 1150 - 500 * ease(L / 1.0), 0.4)
    if L > 2.2:
        label(d, W / 2, 330, "CHIDAMLI BAKTERIYA", F[56], RED)
    if L > 3.8:
        a = ease((L - 3.8) / 0.4)
        d.rounded_rectangle((120, 1080, W - 120, 1250), 30, fill=(70, 20, 30))
        label(d, W / 2, 1100, "1 000 000+", F[88], RED)
        label(d, W / 2, 1200, "o'lim har yili", FR[34], WHITE)


def scene_outro(d, t, L):
    a = ease(L / 0.5)
    # doctor cross
    cx, cy = W / 2, 560
    d.rounded_rectangle((cx - 55, cy - 150, cx + 55, cy + 150), 20, fill=WHITE)
    d.rounded_rectangle((cx - 150, cy - 55, cx + 150, cy + 55), 20, fill=WHITE)
    d.rounded_rectangle((cx - 40, cy - 135, cx + 40, cy + 135), 14, fill=RED)
    d.rounded_rectangle((cx - 135, cy - 40, cx + 135, cy + 40), 14, fill=RED)
    label(d, W / 2, 760, "Faqat shifokor buyrug'i bilan", F[56], WHITE)
    if L > 2.0:
        pulse = 1 + 0.05 * math.sin(t * 6)
        bw, bh = 760 * pulse, 140 * pulse
        d.rounded_rectangle((W / 2 - bw / 2, 960 - bh / 2, W / 2 + bw / 2, 960 + bh / 2), 40, fill=RED)
        text_c(d, 960 - 45, "OBUNA BO'LING", F[72], WHITE, 1.0, base=RED)
    d.text((W / 2 - d.textlength("Faqat ta'limiy maqsadda. Shifokor bilan maslahatlashing.", font=FR[34]) / 2, 1700),
           "Faqat ta'limiy maqsadda. Shifokor bilan maslahatlashing.", font=FR[34], fill=(170, 180, 210))


SCENE_FUNCS = [scene_hook, scene_bact_vs_virus, scene_wall, scene_fleming, scene_resist, scene_outro]


def frame(i):
    t = i / FPS
    img = BG.copy()
    d = ImageDraw.Draw(img)
    for sx, sy, sr in STARS:
        tw = 0.5 + 0.5 * math.sin(t * 2 + sx)
        c = int(60 + 80 * tw)
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(c, c, c + 30))
    header(d, t)
    for (s, e, _), fn in zip(SCENES, SCENE_FUNCS):
        if s <= t < e:
            fn(d, t, t - s)
            break
    subtitles(d, t)
    if t < 0.4 or t > DUR - 0.4:
        k = min(t, DUR - t) / 0.4
        img = Image.blend(Image.new("RGB", (W, H)), img, max(0, k))
    return img


if __name__ == "__main__":
    write_srt("antibiotics_short.srt")
    music("music.wav")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", "music.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart", "antibiotics_short.mp4"], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    print("done")
