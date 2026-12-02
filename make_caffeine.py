"""How Drugs Work — 30s Shorts: "Kofein miyaga nima qiladi?" (Shorts-safe layout, karaoke subtitles).
Visuals stay in y 190-1040, subtitles at y~1110, no fade from black.
Usage: python3 make_caffeine.py -> caffeine_short.mp4 + caffeine_short.srt
"""
import math, subprocess
from PIL import Image, ImageDraw
import make_antibiotics as ab
from make_video import W, H, FPS, DUR, N, F, FR, BG, STARS, CYAN, RED, YEL, WHITE, GREEN, ease, text_c, header, music
from make_antibiotics import label, cross, check
from make_paracetamol import brain

ab.SCENES = [
    (0.0, 3.5, "Kofein sizni uyg'otmaydi — u charchoqni yashiradi!"),
    (3.5, 8.5, "Kofein — alkaloid. U qahva donida, choy bargida va kola yong'og'ida bor."),
    (8.5, 14.0, "Kun bo'yi miyada adenozin yig'iladi va uyqu keltiradi. "
                "Kofein uning \"qulf\"ini egallab, charchoq signalini to'sadi."),
    (14.0, 19.0, "Natijada asab tizimi va yurak faollashadi: diqqat oshadi, yurak tezroq uradi."),
    (19.0, 25.0, "Ta'siri 15–45 daqiqada boshlanadi, 5 soatdan keyin ham yarmi qonda qoladi. "
                 "Kechki qahva uyquni buzadi."),
    (25.0, 30.0, "Kunlik me'yor — 400 mg gacha. Homilador ayollar va bolalar ehtiyot bo'lsin! Obuna bo'ling!"),
]
ab.GROUPS = ab.build_words()
ab.SUB_Y, ab.SUB_MAXW = 1110, W - 300

BROWN, DARK, CREAM = (150, 95, 55), (90, 55, 30), (245, 235, 215)
ADEN = (90, 170, 255)
MOL = None


def load_molecule():
    global MOL
    im = Image.open("assets/kofein_molekula.png").convert("RGBA")
    card = Image.new("RGBA", (im.width + 60, im.height + 60), (255, 255, 255, 255))
    card.paste(im, (30, 30), im)
    MOL = card.resize((440, int(card.height * 440 / card.width)), Image.LANCZOS)


def cup(d, cx, cy, s, t):
    # steam
    for k in (-1, 0, 1):
        pts = [(cx + k * 70 * s + math.sin(t * 3 + i * 0.5 + k) * 18 * s, cy - 170 * s - i * 14 * s) for i in range(14)]
        d.line(pts, fill=(200, 210, 230), width=int(9 * s))
    d.ellipse((cx - 250 * s, cy + 150 * s, cx + 250 * s, cy + 220 * s), fill=(220, 225, 240))
    d.arc((cx + 120 * s, cy - 60 * s, cx + 260 * s, cy + 100 * s), -90, 90, fill=WHITE, width=int(26 * s))
    d.polygon([(cx - 180 * s, cy - 130 * s), (cx + 180 * s, cy - 130 * s), (cx + 140 * s, cy + 170 * s), (cx - 140 * s, cy + 170 * s)], fill=WHITE)
    d.ellipse((cx - 180 * s, cy - 160 * s, cx + 180 * s, cy - 100 * s), fill=WHITE)
    d.ellipse((cx - 160 * s, cy - 150 * s, cx + 160 * s, cy - 110 * s), fill=DARK)
    d.ellipse((cx - 90 * s, cy - 140 * s, cx + 30 * s, cy - 122 * s), fill=BROWN)


def bean(d, cx, cy, s):
    d.ellipse((cx - 55 * s, cy - 75 * s, cx + 55 * s, cy + 75 * s), fill=(120, 70, 35))
    d.arc((cx - 30 * s, cy - 70 * s, cx + 30 * s, cy + 70 * s), 100, 260, fill=(60, 30, 10), width=int(8 * s))


def leaf(d, cx, cy, s):
    d.polygon([(cx + 60 * s * math.sin(a) * abs(math.sin(a)) ** 0.2, cy - 85 * s * math.cos(a)) for a in [i / 30 * 2 * math.pi for i in range(31)]], fill=(80, 170, 90))
    d.line((cx, cy - 85 * s, cx, cy + 95 * s), fill=(40, 110, 50), width=int(6 * s))


def kola(d, cx, cy, s):
    for dx, dy in ((-28, -10), (28, -10), (0, 30)):
        d.ellipse((cx + (dx - 45) * s, cy + (dy - 45) * s, cx + (dx + 45) * s, cy + (dy + 45) * s), fill=(185, 95, 80), outline=(120, 50, 40), width=3)


def receptor(d, cx, cy, filled_by):
    d.rounded_rectangle((cx - 85, cy - 10, cx + 85, cy + 90), 18, fill=(70, 90, 140))
    d.rectangle((cx - 40, cy - 10, cx + 40, cy + 35), fill=(18, 30, 62))
    if filled_by == "kofein":
        hexagon(d, cx, cy + 5, 40, BROWN)


def hexagon(d, cx, cy, r, col):
    d.polygon([(cx + r * math.cos(a), cy + r * math.sin(a)) for a in [k * math.pi / 3 for k in range(6)]], fill=col, outline=CREAM, width=3)


def heart(d, cx, cy, s, col=RED):
    r = 95 * s
    d.ellipse((cx - 2 * r, cy - r, cx, cy + r), fill=col)
    d.ellipse((cx, cy - r, cx + 2 * r, cy + r), fill=col)
    d.polygon([(cx - 1.93 * r, cy + 0.35 * r), (cx + 1.93 * r, cy + 0.35 * r), (cx, cy + 2.3 * r)], fill=col)


# ---------------- scenes ----------------
def s_hook(d, t, L):
    cup(d, W / 2 - 40, 560, 1.15, t)
    label(d, W / 2, 830, "KOFEIN", F[110], YEL)
    label(d, W / 2, 965, "miyaga nima qiladi?", F[56], WHITE)


def s_sources(d, t, L, img):
    a = ease(L / 0.4)
    label(d, W / 2, 200, "ALKALOID", F[72], YEL)
    x = (W - MOL.width) // 2
    img.paste(MOL, (x, 300 + int((1 - a) * 30)))
    items = [(bean, "Qahva"), (leaf, "Choy"), (kola, "Kola")]
    for k, (fn, name) in enumerate(items):
        b = ease((L - 0.8 - k * 0.5) / 0.4)
        if b <= 0:
            continue
        cx = W / 2 + (k - 1) * 300
        fn(d, cx, 880, 0.8 * b)
        label(d, cx, 970, name, F[40], WHITE)


def s_block(d, t, L):
    brain(d, W / 2, 360, 0.55, glow=0.3)
    xs = [W / 2 - 260, W / 2, W / 2 + 260]
    block = ease((L - 2.2) / 0.8)
    for k, x in enumerate(xs):
        # caffeine drops into receptor
        if block > 0:
            y = 520 + (745 - 520) * block
            if block < 1:
                hexagon(d, x, y, 40, BROWN)
            receptor(d, x, 740, "kofein" if block >= 1 else None)
        else:
            receptor(d, x, 740, None)
            # adenosine trying to bind
            yy = 600 + 120 * ease(((L * 0.9 + k * 0.2) % 1.0))
            d.ellipse((x - 34, yy - 34, x + 34, yy + 34), fill=ADEN, outline=WHITE, width=3)
    if block >= 1:
        for k, x in enumerate(xs):
            bx = x + math.sin(t * 6 + k) * 12
            d.ellipse((bx - 30, 600 - 30, bx + 30, 600 + 30), fill=ADEN, outline=WHITE, width=3)
            cross(d, bx + 60, 570, 0.5)
    d.ellipse((W / 2 - 390, 893, W / 2 - 350, 933), fill=ADEN)
    label(d, W / 2 - 230, 890, "adenozin", F[40], ADEN)
    hexagon(d, W / 2 + 110, 913, 22, BROWN)
    label(d, W / 2 + 250, 890, "kofein", F[40], (220, 160, 110))
    # tiredness meter
    lvl = 0.85 if block < 0.5 else 0.85 - 0.65 * ease((L - 3.0) / 1.2)
    d.rounded_rectangle((240, 965, 840, 1015), 25, fill=(30, 40, 70), outline=WHITE, width=3)
    d.rounded_rectangle((246, 971, 246 + 588 * lvl, 1009), 20, fill=ADEN)
    d.text((70, 960), "Charchoq", font=FR[34], fill=WHITE)


def s_heart(d, t, L):
    rate = 1.2 + 1.3 * ease(L / 2.5)          # beats per second speeding up
    ph = (t * rate) % 1.0
    beat = 1 + 0.12 * math.exp(-ph * 8)
    heart(d, W / 2, 380, beat)
    # ECG line
    pts = []
    for i in range(0, 900, 6):
        x = 90 + i
        u = ((i / 900) * 4 * rate + t * rate) % 1.0
        y = 0
        if 0.40 < u < 0.45: y = -25
        elif 0.45 < u < 0.48: y = 110
        elif 0.48 < u < 0.52: y = -150
        elif 0.52 < u < 0.56: y = 40
        pts.append((x, 860 - y * 0.6))
    d.line(pts, fill=GREEN, width=6)
    if L > 1.0:
        label(d, W / 2 - 230, 690, "Diqqat ↑", F[56], YEL)
    if L > 1.8:
        label(d, W / 2 + 230, 690, "Puls ↑", F[56], RED)
    bpm = int(65 + 30 * ease(L / 2.5))
    label(d, W / 2, 960, f"{bpm} zarba/daqiqa", F[40], WHITE)


def s_graph(d, t, L):
    x0, y0, gw, gh = 150, 900, 780, 520
    d.line((x0, y0 - gh, x0, y0), fill=WHITE, width=4)
    d.line((x0, y0, x0 + gw, y0), fill=WHITE, width=4)
    hours = 12
    def conc(h):
        return h / 0.75 if h < 0.75 else 0.5 ** ((h - 0.75) / 5)
    prog = ease(L / 2.8)
    pts = []
    for i in range(0, 241):
        h = hours * i / 240
        if h / hours > prog:
            break
        pts.append((x0 + gw * h / hours, y0 - gh * 0.9 * conc(h)))
    if len(pts) > 1:
        d.line(pts, fill=(220, 160, 110), width=8)
    for h in (0, 3, 6, 9, 12):
        d.text((x0 + gw * h / hours - 10, y0 + 12), str(h), font=FR[34], fill=(190, 200, 225))
    d.text((x0 + gw - 70, y0 + 52), "soat", font=FR[34], fill=(190, 200, 225))
    d.text((x0 + 15, y0 - gh - 50), "Qondagi kofein", font=FR[34], fill=(190, 200, 225))
    if prog > 0.5:
        hx = x0 + gw * 5.75 / hours
        hy = y0 - gh * 0.9 * 0.5
        for xx in range(int(x0), int(hx), 24):
            d.line((xx, hy, xx + 12, hy), fill=YEL, width=3)
        d.ellipse((hx - 14, hy - 14, hx + 14, hy + 14), fill=YEL)
        label(d, hx + 150, hy - 75, "5 soat → 50%", F[40], YEL)
    if L > 3.4:
        a = ease((L - 3.4) / 0.4)
        mx, my = W - 190, 330
        d.ellipse((mx - 70, my - 70, mx + 70, my + 70), fill=(250, 230, 140))
        d.ellipse((mx - 35, my - 85, mx + 95, my + 45), fill=(18, 32, 66))
        cross(d, mx, my, 1.0 * a)


def s_outro(d, t, L):
    for k in range(4):
        cup(d, W / 2 + (k - 1.5) * 220, 360, 0.42, t + k)
    label(d, W / 2, 480, "400 mg / kun", F[88], YEL)
    tri = [(W / 2 - 330, 690), (W / 2 - 420, 840), (W / 2 - 240, 840)]
    d.polygon(tri, fill=YEL)
    d.text((W / 2 - 345, 715), "!", font=F[88], fill=(30, 30, 40))
    d.text((W / 2 - 200, 715), "Homilador ayollar", font=F[40], fill=WHITE)
    d.text((W / 2 - 200, 775), "va bolalar — ehtiyot!", font=F[40], fill=WHITE)
    if L > 1.8:
        pulse = 1 + 0.05 * math.sin(t * 6)
        bw, bh = 700 * pulse, 125 * pulse
        d.rounded_rectangle((W / 2 - bw / 2, 960 - bh / 2, W / 2 + bw / 2, 960 + bh / 2), 40, fill=RED)
        text_c(d, 960 - 42, "OBUNA BO'LING", F[72], WHITE, 1.0, base=RED)


def frame(i):
    t = i / FPS
    img = BG.copy()
    d = ImageDraw.Draw(img)
    for sx, sy, sr in STARS:
        tw = 0.5 + 0.5 * math.sin(t * 2 + sx)
        c = int(60 + 80 * tw)
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(c, c, c + 30))
    idx = next(k for k, (s, e, _) in enumerate(ab.SCENES) if s <= t < e or k == len(ab.SCENES) - 1)
    L = t - ab.SCENES[idx][0]
    if idx == 1:
        s_sources(d, t, L, img)
    else:
        [s_hook, None, s_block, s_heart, s_graph, s_outro][idx](d, t, L)
    header(d, t)
    ab.subtitles(d, t)
    if idx == 5:
        msg = "Faqat ta'limiy maqsadda. Shifokor bilan maslahatlashing."
        d.text((W / 2 - d.textlength(msg, font=FR[34]) / 2, 1240), msg, font=FR[34], fill=(200, 210, 235))
    return img


if __name__ == "__main__":
    load_molecule()
    ab.write_srt("caffeine_short.srt")
    music("music.wav")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", "music.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart", "caffeine_short.mp4"], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    print("done")
