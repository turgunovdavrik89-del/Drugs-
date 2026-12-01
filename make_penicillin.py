"""How Drugs Work — 30s Shorts with karaoke subtitles: "Penitsillin".
Reuses helpers from make_video.py / make_antibiotics.py.
Usage: python3 make_penicillin.py  -> penicillin_short.mp4 + penicillin_short.srt
"""
import math, random, subprocess
from PIL import Image, ImageDraw
import make_antibiotics as ab
from make_video import W, H, FPS, DUR, N, F, FR, BG, STARS, CYAN, RED, YEL, WHITE, GREEN, ease, text_c, header, cap, music
from make_antibiotics import label, bacterium, check, scene_fleming, BACT, MOLD

ab.SCENES = [
    (0.0, 3.5, "Mog'ordan millionlab hayot qutqargan dori. Bu — penitsillin!"),
    (3.5, 8.5, "1928-yilda Aleksandr Fleming Penicillium zamburug'i bakteriyalarni o'ldirishini tasodifan payqadi."),
    (8.5, 13.5, "Flori va Chein uni toza holda ajratib olishdi. 1945-yilda uchalasi Nobel mukofotini olishdi."),
    (13.5, 19.0, "Uning quroli — beta-laktam halqasi. U bakteriya devorini buzadi va bakteriya yorilib ketadi."),
    (19.0, 25.5, "Streptokokk, pnevmokokk, meningokokk va zaxm qo'zg'atuvchisiga qarshi kuchli. "
                 "Zotiljam, saramas va skarlatinada qo'llanadi."),
    (25.5, 30.0, "Diqqat: penitsillinga allergiya bo'lishi mumkin. Faqat shifokor buyrug'i bilan! Obuna bo'ling!"),
]
ab.GROUPS = ab.build_words()
GOLD = (240, 190, 70)


def penicillium(d, cx, cy, s, t):
    # brush-like mould: stalks ending in chains of spores
    for k, (dx, hgt) in enumerate([(-120, 260), (0, 330), (120, 240)]):
        sway = math.sin(t * 2 + k) * 8
        x, top = cx + dx * s, cy - hgt * s
        d.line((x, cy, x + sway, top), fill=MOLD, width=int(10 * s))
        for j in range(-2, 3):
            ang = -math.pi / 2 + j * 0.35
            for m in range(1, 6):
                px = x + sway + math.cos(ang) * m * 26 * s
                py = top + math.sin(ang) * m * 26 * s
                r = 12 * s
                d.ellipse((px - r, py - r, px + r, py + r), fill=(120, 200, 215) if m % 2 else (80, 160, 185))
    d.ellipse((cx - 220 * s, cy - 30 * s, cx + 220 * s, cy + 40 * s), fill=(70, 130, 150))


def medal(d, cx, cy, t):
    d.polygon([(cx - 120, cy - 330), (cx - 20, cy - 330), (cx + 40, cy - 150), (cx - 60, cy - 150)], fill=(60, 100, 200))
    d.polygon([(cx + 120, cy - 330), (cx + 20, cy - 330), (cx - 40, cy - 150), (cx + 60, cy - 150)], fill=(200, 60, 80))
    for r, c in [(190, (200, 150, 40)), (170, GOLD), (130, (225, 175, 55))]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    shine = (math.sin(t * 2) + 1) / 2
    d.arc((cx - 150, cy - 150, cx + 150, cy + 150), 200, 250, fill=(255, 240, 180), width=int(6 + 6 * shine))
    w = d.textlength("NOBEL", font=F[56])
    d.text((cx - w / 2, cy - 75), "NOBEL", font=F[56], fill=(120, 80, 10))
    w = d.textlength("1945", font=F[72])
    d.text((cx - w / 2, cy - 5), "1945", font=F[72], fill=(120, 80, 10))


def atom(d, x, y, sym, col):
    d.ellipse((x - 38, y - 38, x + 38, y + 38), fill=col, outline=WHITE, width=4)
    w = d.textlength(sym, font=F[40])
    d.text((x - w / 2, y - 24), sym, font=F[40], fill=(20, 20, 30))


def molecule(d, cx, cy, glow):
    s = 170
    sq = [(cx - s, cy - s / 2), (cx, cy - s / 2), (cx, cy + s / 2), (cx - s, cy + s / 2)]
    pent = [(cx, cy - s / 2), (cx + s * 0.95, cy - s * 0.85), (cx + s * 1.55, cy), (cx + s * 0.95, cy + s * 0.85), (cx, cy + s / 2)]
    g = int(80 + 120 * glow)
    d.polygon(sq, fill=(g, g, 30))
    d.line(sq + [sq[0]], fill=YEL, width=10)
    d.line(pent, fill=CYAN, width=10)
    # carbonyl O, side chain R, carboxyl
    d.line((sq[3][0], sq[3][1], sq[3][0] - 90, sq[3][1] + 110), fill=WHITE, width=8)
    d.line((sq[0][0], sq[0][1], sq[0][0] - 90, sq[0][1] - 110), fill=WHITE, width=8)
    d.line((pent[3][0], pent[3][1], pent[3][0] + 110, pent[3][1] + 70), fill=WHITE, width=8)
    atom(d, sq[3][0] - 90, sq[3][1] + 110, "O", (255, 120, 120))
    atom(d, sq[0][0] - 90, sq[0][1] - 110, "R", (200, 200, 220))
    atom(d, pent[3][0] + 110, pent[3][1] + 70, "C", (200, 200, 220))
    atom(d, sq[2][0], sq[2][1], "N", (120, 160, 255))
    atom(d, pent[1][0], pent[1][1], "S", (250, 220, 90))


def coccus_chain(d, x, y, n, r, col, pair=False):
    for k in range(n):
        if pair:
            cx = x + (k - (n - 1) / 2) * r * 1.9
            d.ellipse((cx - r * 1.1, y - r * 0.8, cx + r * 0.9, y + r * 0.8), fill=col)
        else:
            cx = x + (k - (n - 1) / 2) * r * 1.9
            cy = y + math.sin(k * 1.1) * r * 0.6
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)


def spirochete(d, x, y, t, col):
    pts = [(x - 120 + i * 6, y + math.sin(i * 0.55 + t * 6) * 22) for i in range(41)]
    d.line(pts, fill=col, width=9)


def scene_hook(d, t, L):
    penicillium(d, W / 2 - 170, 860, 1.0, t)
    cap(d, W / 2 + 230, 700 + math.sin(t * 3) * 15, 1.3)
    label(d, W / 2, 1050, "PENITSILLIN", F[110], YEL)


def scene_fleming2(d, t, L):
    scene_fleming(d, t, L)
    if L > 0.8:
        label(d, W / 2, 1170, "Aleksandr Fleming", F[56], CYAN)


def scene_nobel(d, t, L):
    medal(d, W / 2, 720, t)
    names = ["Fleming", "Flori", "Chein"]
    for k, n in enumerate(names):
        a = ease((L - 0.6 - k * 0.4) / 0.4)
        if a > 0:
            x = W / 2 + (k - 1) * 320
            d.rounded_rectangle((x - 140, 1010, x + 140, 1100), 30, fill=(30, 50, 100), outline=GOLD, width=4)
            label(d, x, 1025, n, F[56], WHITE)


def scene_lactam(d, t, L):
    if L < 3.0:
        glow = 0.5 + 0.5 * math.sin(t * 6)
        molecule(d, W / 2 - 40, 720, glow)
        if L > 0.5:
            label(d, W / 2 - 160, 380, "β-laktam halqasi", F[56], YEL)
            d.line((W / 2 - 160, 450, W / 2 - 130, 590), fill=YEL, width=6)
    else:
        LL = L - 3.0
        burst = ease((LL - 1.0) / 1.0)
        cx, cy = W / 2, 760
        if burst < 0.02:
            wall = 1 - ease(LL / 1.0)
            bacterium(d, cx + math.sin(t * 40) * 8 * (1 - wall), cy, 1.4, t=t, wall=wall)
        else:
            rnd = random.Random(5)
            for k in range(22):
                a = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(200, 480)
                x = cx + math.cos(a) * sp * burst; y = cy + math.sin(a) * sp * burst * 0.8
                r = rnd.uniform(14, 34) * (1 - 0.6 * burst)
                d.ellipse((x - r, y - r, x + r, y + r), fill=BACT if k % 3 else (60, 150, 80))
            label(d, W / 2, 1000, "YORILDI!", F[88], RED)


def scene_targets(d, t, L):
    cards = [("Streptokokk", "chain"), ("Pnevmokokk", "pair"), ("Meningokokk", "pair2"), ("Zaxm", "spiro")]
    for k, (name, kind) in enumerate(cards):
        a = ease((L - k * 0.5) / 0.4)
        if a <= 0:
            continue
        x = W / 2 + (-1 if k % 2 == 0 else 1) * 235
        y = 520 + (k // 2) * 330
        d.rounded_rectangle((x - 215, y - 140, x + 215, y + 140), 34, fill=(25, 45, 90), outline=CYAN, width=4)
        if kind == "chain":
            coccus_chain(d, x, y - 40, 6, 22, BACT)
        elif kind == "pair":
            coccus_chain(d, x, y - 40, 2, 30, (150, 220, 140), pair=True)
        elif kind == "pair2":
            coccus_chain(d, x, y - 40, 2, 34, (230, 200, 110))
        else:
            spirochete(d, x, y - 40, t, (230, 150, 200))
        label(d, x, y + 45, name, F[40], WHITE)
        if L > k * 0.5 + 0.6:
            check(d, x + 165, y - 95, 0.7)


def scene_allergy(d, t, L):
    cx, cy, s = W / 2, 620, 1.3 + 0.05 * math.sin(t * 8)
    pts = [(cx, cy - 170 * s), (cx - 190 * s, cy + 150 * s), (cx + 190 * s, cy + 150 * s)]
    d.polygon(pts, fill=YEL)
    w = d.textlength("!", font=F[110])
    d.text((cx - w / 2, cy - 70 * s), "!", font=F[110], fill=(30, 30, 40))
    label(d, W / 2, 870, "ALLERGIYA", F[88], RED)
    if L > 2.0:
        pulse = 1 + 0.05 * math.sin(t * 6)
        bw, bh = 760 * pulse, 140 * pulse
        d.rounded_rectangle((W / 2 - bw / 2, 1110 - bh / 2, W / 2 + bw / 2, 1110 + bh / 2), 40, fill=RED)
        text_c(d, 1110 - 45, "OBUNA BO'LING", F[72], WHITE, 1.0, base=RED)
    msg = "Faqat ta'limiy maqsadda. Shifokor bilan maslahatlashing."
    d.text((W / 2 - d.textlength(msg, font=FR[34]) / 2, 1700), msg, font=FR[34], fill=(170, 180, 210))


SCENE_FUNCS = [scene_hook, scene_fleming2, scene_nobel, scene_lactam, scene_targets, scene_allergy]


def frame(i):
    t = i / FPS
    img = BG.copy()
    d = ImageDraw.Draw(img)
    for sx, sy, sr in STARS:
        tw = 0.5 + 0.5 * math.sin(t * 2 + sx)
        c = int(60 + 80 * tw)
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(c, c, c + 30))
    header(d, t)
    for (s, e, _), fn in zip(ab.SCENES, SCENE_FUNCS):
        if s <= t < e:
            fn(d, t, t - s)
            break
    ab.subtitles(d, t)
    if t < 0.4 or t > DUR - 0.4:
        k = min(t, DUR - t) / 0.4
        img = Image.blend(Image.new("RGB", (W, H)), img, max(0, k))
    return img


if __name__ == "__main__":
    ab.write_srt("penicillin_short.srt")
    music("music.wav")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", "music.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart", "penicillin_short.mp4"], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    print("done")
