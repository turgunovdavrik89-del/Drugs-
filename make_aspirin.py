"""How Drugs Work — 30s Shorts: "Aspirin: daraxt po'stlog'idan topilgan dori" (Shorts-safe layout).
Usage: python3 make_aspirin.py -> aspirin_short.mp4 + aspirin_short.srt
"""
import math, random, subprocess
from PIL import Image, ImageDraw
import make_antibiotics as ab
import make_video as mv
from make_video import W, H, FPS, DUR, N, F, FR, BG, STARS, CYAN, RED, YEL, WHITE, GREEN, ease, text_c, header, cap, music
from make_antibiotics import label, cross, check

ab.SCENES = [
    (0.0, 3.5, "Tol daraxti po'stlog'idan boshlangan dori — bu ASPIRIN!"),
    (3.5, 8.5, "3500 yil oldin odamlar og'riqqa qarshi tol po'stlog'idan foydalanishgan. Unda salitsin bor."),
    (8.5, 13.5, "1897-yilda laboratoriyada atsetilsalitsil kislota — aspirin sintez qilingan."),
    (13.5, 19.0, "U og'riq, isitma va yallig'lanishga qarshi qo'llaniladi."),
    (19.0, 25.0, "Aspirin trombotsitlarning yopishib qolishining oldini oladi va qonni suyultiradi. "
                 "Bu ta'sir 7–10 kun davom etadi."),
    (25.0, 30.0, "Diqqat: 16 yoshga to'lmaganlarga faqat shifokor tavsiyasi bilan beriladi! Obuna bo'ling!"),
]
ab.GROUPS = ab.build_words()
ab.SUB_Y, ab.SUB_MAXW = 1110, W - 300

BARK = (125, 85, 55)
LEAF = (110, 190, 100)
PLT = (190, 140, 230)


def tablet(d, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE, outline=(190, 200, 225), width=5)
    d.line((x - r * 0.65, y, x + r * 0.65, y), fill=(190, 200, 225), width=6)


def willow(d, cx, base, s, t):
    d.polygon([(cx - 40 * s, base), (cx + 40 * s, base), (cx + 22 * s, base - 300 * s), (cx - 22 * s, base - 300 * s)], fill=BARK)
    top = base - 300 * s
    d.ellipse((cx - 190 * s, top - 140 * s, cx + 190 * s, top + 60 * s), fill=(80, 150, 80))
    for k in range(13):
        x = cx + (k - 6) * 30 * s
        sway = math.sin(t * 2 + k) * 10 * s
        pts = [(x + sway * j / 8, top - 40 * s + j * 30 * s) for j in range(9)]
        d.line(pts, fill=LEAF, width=int(7 * s))
    d.ellipse((cx - 230 * s, base - 15 * s, cx + 230 * s, base + 25 * s), fill=(60, 110, 70))


def pyramid(d, cx, base, s):
    d.polygon([(cx - 160 * s, base), (cx + 160 * s, base), (cx, base - 190 * s)], fill=(225, 190, 110))
    d.polygon([(cx, base - 190 * s), (cx + 160 * s, base), (cx + 40 * s, base)], fill=(195, 160, 85))


def bark_piece(d, cx, cy, s):
    d.rounded_rectangle((cx - 160 * s, cy - 55 * s, cx + 160 * s, cy + 55 * s), 30 * s, fill=BARK, outline=(90, 60, 35), width=5)
    for k in range(5):
        y = cy - 35 * s + k * 18 * s
        d.line((cx - 130 * s, y, cx + 130 * s, y + 4 * s), fill=(95, 62, 38), width=4)


def flask(d, cx, cy, t):
    d.rectangle((cx - 35, cy - 200, cx + 35, cy - 80), fill=(200, 225, 245))
    d.polygon([(cx - 35, cy - 80), (cx + 35, cy - 80), (cx + 150, cy + 120), (cx - 150, cy + 120)], fill=(200, 225, 245))
    d.polygon([(cx - 95, cy + 25), (cx + 95, cy + 25), (cx + 150, cy + 120), (cx - 150, cy + 120)], fill=(120, 200, 240))
    for k in range(5):
        p = (t * 0.7 + k / 5) % 1.0
        x = cx + math.sin(k * 2.1) * 60
        y = cy + 100 - 150 * p
        r = 10 + 4 * k % 3
        d.ellipse((x - r, y - r, x + r, y + r), outline=WHITE, width=3)
    d.rounded_rectangle((cx - 50, cy - 215, cx + 50, cy - 195), 8, fill=(170, 190, 215))


def s_hook(d, t, L):
    willow(d, W / 2 - 180, 760, 1.0, t)
    tablet(d, W / 2 + 250, 580 + math.sin(t * 3) * 15, 95)
    label(d, W / 2 + 40, 540, "→", F[88], WHITE)
    label(d, W / 2, 820, "ASPIRIN", F[110], YEL)
    label(d, W / 2, 955, "daraxt po'stlog'idan dori", F[56], WHITE)


def s_egypt(d, t, L):
    pyramid(d, W / 2 - 230, 560, 1.1)
    willow(d, W / 2 + 230, 560, 0.7, t)
    label(d, W / 2, 210, "~3500 yil oldin", F[72], YEL)
    a = ease((L - 1.0) / 0.5)
    if a > 0:
        bark_piece(d, W / 2 - 160, 780, a)
        label(d, W / 2 + 40, 745, "→", F[72], WHITE)
        d.rounded_rectangle((W / 2 + 110, 720, W / 2 + 440, 840), 30, fill=(30, 50, 100), outline=CYAN, width=4)
        label(d, W / 2 + 275, 745, "SALITSIN", F[56], CYAN)
    if L > 2.4:
        label(d, W / 2, 920, "Tol po'stlog'i og'riqni qoldirgan", F[40], WHITE)


def s_synth(d, t, L):
    label(d, W / 2, 200, "1897", F[110], YEL)
    flask(d, W / 2 - 230, 600, t)
    a = ease((L - 1.0) / 0.5)
    if a > 0:
        tablet(d, W / 2 + 220, 560, 110 * a)
    if L > 1.6:
        label(d, W / 2 + 220, 700, "C₉H₈O₄", F[56], WHITE)
        label(d, W / 2, 860, "Atsetilsalitsil kislota", F[56], CYAN)


def s_cox(d, t, L):
    b = ease(L / 1.5)
    mv.enzyme(d, W / 2 - 60, 520, 190, 0.2 * (1 - b))
    tablet(d, W / 2 + 120 + (1 - b) * 500, 520, 55)
    mv.cox_label(d, W / 2 - 60, 520)
    if L > 1.6:
        a = ease((L - 1.6) / 0.4)
        d.line((W / 2 - 290, 290, W / 2 + 170, 760), fill=RED, width=int(18 * a))
        label(d, W / 2, 230, "BUTUNLAY O'CHIRILDI", F[56], RED)
    names = ["Og'riq ↓", "Isitma ↓", "Yallig'lanish ↓"]
    widths = [d.textlength(n, font=F[40]) + 50 for n in names]
    gap = 30
    xcur = W / 2 - (sum(widths) + gap * 2) / 2
    for k, n in enumerate(names):
        w = widths[k]
        x = xcur + w / 2
        xcur += w + gap
        c = ease((L - 2.4 - k * 0.4) / 0.3)
        if c > 0:
            d.rounded_rectangle((x - w / 2, 820, x + w / 2, 900), 40, fill=(25, 60, 50), outline=GREEN, width=4)
            label(d, x, 838, n, F[40], GREEN)


def s_blood(d, t, L):
    top, bot = 380, 760
    d.rounded_rectangle((40, top - 30, W - 40, bot + 30), 60, fill=(150, 50, 70))
    d.rectangle((40, top, W - 40, bot), fill=(90, 20, 35))
    rnd = random.Random(3)
    for k in range(16):  # red cells flowing
        x = (rnd.uniform(0, W) + t * 220) % (W - 120) + 60
        y = rnd.uniform(top + 40, bot - 40)
        d.ellipse((x - 38, y - 22, x + 38, y + 22), fill=(220, 60, 70), outline=(160, 30, 45), width=3)
    clump = 1 - ease((L - 2.4) / 1.2)
    gather = ease(L / 1.6) * clump
    for k in range(12):
        fx = (rnd.uniform(0, W) + t * 220) % (W - 120) + 60
        fy = rnd.uniform(top + 40, bot - 40)
        cx = W / 2 + math.cos(k) * 45
        cy = (top + bot) / 2 + math.sin(k * 1.7) * 45
        x = fx + (cx - fx) * gather
        y = fy + (cy - fy) * gather
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=PLT, outline=WHITE, width=2)
    if L < 2.4:
        label(d, W / 2, 230, "Trombotsitlar yopishadi", F[56], PLT)
    else:
        tablet(d, W / 2 + 330, 230, 45)
        label(d, W / 2 - 60, 200, "Qon suyuladi", F[72], GREEN)
    if L > 3.6:
        d.rounded_rectangle((W / 2 - 220, 850, W / 2 + 220, 960), 30, fill=(30, 50, 100), outline=YEL, width=4)
        label(d, W / 2, 868, "7–10 kun", F[72], YEL)


def s_outro(d, t, L):
    cx, cy, s = W / 2, 380, 0.85 + 0.04 * math.sin(t * 8)
    d.polygon([(cx, cy - 170 * s), (cx - 190 * s, cy + 150 * s), (cx + 190 * s, cy + 150 * s)], fill=YEL)
    ww = d.textlength("!", font=F[110])
    d.text((cx - ww / 2, cy - 70 * s), "!", font=F[110], fill=(30, 30, 40))
    label(d, W / 2, 540, "16 yoshga to'lmaganlarga", F[56], RED)
    label(d, W / 2, 615, "faqat shifokor", F[56], WHITE)
    label(d, W / 2, 690, "tavsiyasi bilan!", F[56], WHITE)
    if L > 1.8:
        pulse = 1 + 0.05 * math.sin(t * 6)
        bw, bh = 700 * pulse, 125 * pulse
        d.rounded_rectangle((W / 2 - bw / 2, 900 - bh / 2, W / 2 + bw / 2, 900 + bh / 2), 40, fill=RED)
        text_c(d, 900 - 42, "OBUNA BO'LING", F[72], WHITE, 1.0, base=RED)


FUNCS = [s_hook, s_egypt, s_synth, s_cox, s_blood, s_outro]


def frame(i):
    t = i / FPS
    img = BG.copy()
    d = ImageDraw.Draw(img)
    for sx, sy, sr in STARS:
        tw = 0.5 + 0.5 * math.sin(t * 2 + sx)
        c = int(60 + 80 * tw)
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(c, c, c + 30))
    idx = next(k for k, (s, e, _) in enumerate(ab.SCENES) if s <= t < e or k == len(ab.SCENES) - 1)
    FUNCS[idx](d, t, t - ab.SCENES[idx][0])
    header(d, t)
    ab.subtitles(d, t)
    if idx == 5:
        msg = "Faqat ta'limiy maqsadda. Shifokor bilan maslahatlashing."
        d.text((W / 2 - d.textlength(msg, font=FR[34]) / 2, 1240), msg, font=FR[34], fill=(200, 210, 235))
    return img


if __name__ == "__main__":
    ab.write_srt("aspirin_short.srt")
    music("music.wav")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", "music.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart", "aspirin_short.mp4"], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    print("done")
