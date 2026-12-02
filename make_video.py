"""How Drugs Work — 30s Shorts: "Ibuprofen og'riqni qanday to'xtatadi?"
Renders 1080x1920 @30fps frames with PIL, generates music with numpy, muxes with ffmpeg.
Usage: python3 make_video.py  -> ibuprofen_short.mp4
"""
import math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 30
N = FPS * DUR
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F = {s: ImageFont.truetype(BOLD, s) for s in (40, 56, 64, 72, 88, 110)}
FR = {s: ImageFont.truetype(REG, s) for s in (34, 44, 52)}

BG1, BG2 = (10, 18, 40), (24, 46, 92)
CYAN, RED, YEL, WHITE, GREEN = (64, 220, 255), (255, 72, 88), (255, 206, 70), (240, 245, 255), (90, 230, 140)

random.seed(7)
STARS = [(random.randint(0, W), random.randint(0, H), random.uniform(1, 3)) for _ in range(90)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def background():
    g = np.linspace(0, 1, H)[:, None]
    arr = (np.array(BG1) * (1 - g[..., None]) + np.array(BG2) * g[..., None])
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


BG = background()


def text_c(d, y, s, font, fill, alpha=1.0, base=None):
    if alpha <= 0:
        return
    col = tuple(int(c * alpha + b * (1 - alpha)) for c, b in zip(fill, base or BG2))
    w = d.textlength(s, font=font)
    d.text(((W - w) / 2, y), s, font=font, fill=col)


def wrap_lines(d, y, lines, font, fill, alpha, gap=1.25):
    for i, ln in enumerate(lines):
        text_c(d, y + i * font.size * gap, ln, font, fill, alpha, base=(18, 34, 70))


def header(d, t):
    d.rounded_rectangle((60, 70, W - 60, 170), 30, fill=(18, 30, 62), outline=CYAN, width=3)
    text_c(d, 92, "HOW DRUGS WORK", F[56], CYAN, base=(18, 30, 62))
    # progress bar
    d.rectangle((60, H - 40, 60 + (W - 120) * t / DUR, H - 30), fill=CYAN)


def caption(d, lines, local, color=WHITE):
    a = ease(local / 0.5)
    y0 = 1380 + (1 - a) * 40
    d.rounded_rectangle((50, 1340, W - 50, 1340 + 70 + len(lines) * 84), 36, fill=(18, 34, 70))
    wrap_lines(d, y0, lines, F[64], color, a)


def cell(d, cx, cy, r, glow):
    for k in range(6, 0, -1):
        rr = r + k * 10 * glow
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(80, 40 + 20 * k, 90), width=2)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(120, 60, 140), outline=(220, 140, 255), width=6)
    d.ellipse((cx - r * .35, cy - r * .35, cx + r * .35, cy + r * .35), fill=(170, 100, 200))


def enzyme(d, cx, cy, r, mouth, blocked=0.0):
    # Pac-man shaped COX enzyme
    m = 15 + 25 * mouth
    d.pieslice((cx - r, cy - r, cx + r, cy + r), m, 360 - m, fill=(40, 170, 120), outline=GREEN, width=6)
    if blocked > 0:
        # ibuprofen capsule jammed into the active site
        px = cx + r * 0.55 + (1 - blocked) * 500
        cap(d, px, cy, 1.0)


def cox_label(d, cx, cy):
    d.text((cx - 175, cy - 34), "COX", font=F[72], fill=WHITE, stroke_width=4, stroke_fill=(20, 90, 60))


def cap(d, x, y, s):
    w, h = 190 * s, 80 * s
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), h / 2, fill=WHITE, outline=(200, 210, 230), width=4)
    d.pieslice((x - w / 2, y - h / 2, x - w / 2 + h, y + h / 2), 90, 270, fill=RED)
    d.rectangle((x - w / 2 + h / 2, y - h / 2 + 2, x, y + h / 2 - 2), fill=RED)


def bolt(d, x, y, s, col):
    pts = [(0, -60), (-25, 5), (0, 5), (-15, 60), (30, -10), (5, -10), (20, -60)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=col)


def particles(d, t, cx, cy, rate, color, spread=420, life=2.0, seed=1):
    rnd = random.Random(seed)
    for i in range(60):
        ang = rnd.uniform(0, 2 * math.pi)
        spd = rnd.uniform(0.6, 1.0)
        born = i / 60 * life
        age = (t - born) % life
        if rnd.random() > rate:
            continue
        p = age / life
        x = cx + math.cos(ang) * spread * p * spd
        y = cy + math.sin(ang) * spread * p * spd
        r = 14 * (1 - p) + 4
        d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def pain_meter(d, level, t):
    x0, y0, x1, y1 = 240, 620, 840, 700
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=(30, 40, 70), outline=WHITE, width=4)
    fillx = x0 + 8 + (x1 - x0 - 16) * level
    col = tuple(int(GREEN[i] + (RED[i] - GREEN[i]) * level) for i in range(3))
    d.rounded_rectangle((x0 + 8, y0 + 8, max(x0 + 70, fillx), y1 - 8), 32, fill=col)
    text_c(d, 530, "OG'RIQ DARAJASI", F[56], WHITE, base=(18, 34, 70))
    text_c(d, 730, f"{int(level * 100)}%", F[88], col, base=(18, 34, 70))


def frame(i):
    t = i / FPS
    img = BG.copy()
    d = ImageDraw.Draw(img)
    for sx, sy, sr in STARS:
        tw = 0.5 + 0.5 * math.sin(t * 2 + sx)
        c = int(60 + 80 * tw)
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(c, c, c + 30))
    header(d, t)

    if t < 3.5:  # HOOK
        a = ease(t / 0.6)
        s = 0.8 + 0.2 * ease(t / 0.8)
        cap(d, W / 2, 760 + math.sin(t * 3) * 20, 2.2 * s)
        wrap_lines(d, 1050, ["IBUPROFEN", "og'riqni qanday", "to'xtatadi?"], F[88], YEL, a)
        text_c(d, 1480, "30 soniyada tushuntiramiz", FR[44], WHITE, a)
    elif t < 9.5:  # injury -> prostaglandins
        L = t - 3.5
        cell(d, W / 2, 800, 170, 0.6 + 0.4 * math.sin(t * 6))
        particles(d, t, W / 2, 800, 1.0, RED, seed=2)
        bolt(d, W / 2 + 260, 520, 1.6, YEL)
        if L > 1.2:
            text_c(d, 1080, "PROSTAGLANDIN", F[72], RED, ease((L - 1.2) / 0.5), base=BG2)
        caption(d, ["Jarohatlangan hujayra", "og'riq signalini chiqaradi"], L)
    elif t < 15.5:  # COX enzyme makes them
        L = t - 9.5
        mouth = 0.5 + 0.5 * math.sin(t * 8)
        enzyme(d, W / 2 - 60, 800, 200, mouth)
        particles(d, t, W / 2 + 80, 800, 1.0, RED, spread=480, seed=3)
        cox_label(d, W / 2 - 60, 800)
        text_c(d, 1080, "COX fermenti = 'zavod'", F[56], GREEN, ease(L / 0.6), base=BG2)
        caption(d, ["COX fermenti", "prostaglandin ishlab", "chiqaradi"], L)
    elif t < 22.5:  # ibuprofen blocks COX
        L = t - 15.5
        b = ease(L / 1.5)
        enzyme(d, W / 2 - 60, 800, 200, 0.2 * (1 - b), blocked=max(b, 0.001))
        particles(d, t, W / 2 + 80, 800, max(0.0, 1 - b * 1.1), RED, spread=480, seed=3)
        cox_label(d, W / 2 - 60, 800)
        if L > 1.6:
            a = ease((L - 1.6) / 0.4)
            d.line((W / 2 - 300, 540, W / 2 + 180, 1060), fill=RED, width=int(18 * a))
            text_c(d, 1080, "BLOKLANDI!", F[88], RED, a, base=BG2)
        caption(d, ["Ibuprofen COX ni", "to'sib qo'yadi"], L, YEL)
    elif t < 27.0:  # less pain
        L = t - 22.5
        lvl = 0.9 - 0.75 * ease(L / 2.5)
        pain_meter(d, lvl, t)
        caption(d, ["Prostaglandin kam =", "og'riq va yallig'lanish", "kam"], L, GREEN)
    else:  # outro
        L = t - 27.0
        a = ease(L / 0.5)
        pulse = 1 + 0.05 * math.sin(t * 6)
        bw, bh = 760 * pulse, 150 * pulse
        d.rounded_rectangle((W / 2 - bw / 2, 760 - bh / 2, W / 2 + bw / 2, 760 + bh / 2), 40, fill=RED)
        text_c(d, 760 - 50, "OBUNA BO'LING", F[72], WHITE, a, base=RED)
        wrap_lines(d, 960, ["Keyingi videoda:", "Paratsetamol qanday ishlaydi?"], F[56], CYAN, a)
        wrap_lines(d, 1380, ["Bu video faqat ta'limiy maqsadda.", "Dori ichishdan oldin", "shifokor bilan maslahatlashing."], FR[44], WHITE, a)

    # fade in/out
    if t < 0.4 or t > DUR - 0.4:
        k = min(t, DUR - t) / 0.4
        img = Image.blend(Image.new("RGB", (W, H)), img, max(0, k))
    return img


def music_old(path):
    """Original synth-pad + kick track (kept for reference)."""
    sr = 44100
    tt = np.arange(int(sr * DUR)) / sr
    chords = [[220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7], [164.8, 207.7, 246.9]]
    out = np.zeros_like(tt)
    for k, ch in enumerate(chords * 2):
        s, e = k * 3.75, (k + 1) * 3.75
        m = (tt >= s) & (tt < e)
        env = np.clip(np.minimum((tt[m] - s) / 0.4, (e - tt[m]) / 0.4), 0, 1)
        for f in ch:
            out[m] += env * (np.sin(2 * np.pi * f * tt[m]) + 0.3 * np.sin(2 * np.pi * f * 2 * tt[m]))
    beat = 0.6
    ph = tt % beat
    out += 1.6 * np.sin(2 * np.pi * (60 + 80 * np.exp(-ph * 30)) * ph) * np.exp(-ph * 12)
    ph2 = (tt + beat / 2) % beat
    out += 0.15 * np.random.default_rng(0).standard_normal(len(tt)) * np.exp(-ph2 * 60)
    fade = np.clip(np.minimum(tt / 1.0, (DUR - tt) / 1.5), 0, 1)
    out = out * fade
    out = (out / np.abs(out).max() * 0.6 * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.tobytes())


def music_calm(path, dur=DUR):
    """Calm, warm 'medical documentary' track: soft piano arpeggios, bell melody, pad, bass, reverb.
    Progression Cmaj7 - Am7 - Fmaj7 - G6, generated from scratch (no samples, copyright-free). Stereo WAV."""
    sr = 44100
    n = int(sr * (dur + 2.0))
    tt = np.arange(n) / sr
    f = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    chords = [[48, 52, 55, 59], [45, 48, 52, 55], [41, 45, 48, 52], [43, 47, 50, 52]]
    seg = 3.75
    L = np.zeros(n); R = np.zeros(n)

    def tone(m, start, length, amp, harm, tau, pan=0.0, attack=0.006):
        i0 = int(start * sr); i1 = min(n, i0 + int(length * sr))
        if i0 >= n:
            return
        x = tt[: i1 - i0]
        env = np.minimum(x / attack, 1.0) * np.exp(-x / tau) * np.clip((x[-1] - x) / 0.25, 0, 1)
        sig = sum(a * np.sin(2 * np.pi * f(m) * (h + 1) * x) for h, a in enumerate(harm)) * env * amp
        L[i0:i1] += sig * (1 - pan) ; R[i0:i1] += sig * (1 + pan)

    piano = [1.0, 0.45, 0.22, 0.1, 0.05]
    bell = [1.0, 0.0, 0.25, 0.0, 0.08]
    pattern = [0, 1, 2, 3, 2, 1, 2, 3]
    melody = [79, 76, 77, 74, 76, 72, 74, 71]          # gentle top line in bars 5-8
    nseg = int(np.ceil(dur / seg))
    for k in range(nseg):
        ch = chords[k % 4]
        t0 = k * seg
        # pad: slow swell, slightly detuned pair for warmth
        i0 = int(t0 * sr); i1 = min(n, int((t0 + seg + 1.2) * sr))
        x = tt[: i1 - i0]
        env = np.clip(x / 1.0, 0, 1) * np.clip((seg + 1.2 - x) / 1.2, 0, 1)
        for m in ch:
            for det, pan in ((-0.25, -0.4), (0.25, 0.4)):
                sig = 0.035 * env * np.sin(2 * np.pi * (f(m) + det) * x)
                L[i0:i1] += sig * (1 - pan); R[i0:i1] += sig * (1 + pan)
        # bass
        tone(ch[0] - 12, t0, 3.6, 0.22, [1.0, 0.3], 1.6)
        # piano arpeggio (8ths)
        for j, p_ in enumerate(pattern):
            m = ch[p_] + 24
            tone(m, t0 + j * seg / 8, 1.8, 0.11, piano, 0.55, pan=0.35 if j % 2 else -0.35)
        # bell melody in the second half
        if k >= 4:
            tone(melody[(k - 4) * 2 % 8], t0, 2.2, 0.09, bell, 1.1, pan=0.1)
            tone(melody[((k - 4) * 2 + 1) % 8], t0 + seg / 2, 2.2, 0.08, bell, 1.1, pan=-0.1)

    # simple stereo reverb: convolve with decaying noise
    rng = np.random.default_rng(7)
    ir_len = int(1.6 * sr)
    decay = np.exp(-np.arange(ir_len) / (0.45 * sr))
    def verb(x, seed):
        ir = np.random.default_rng(seed).standard_normal(ir_len) * decay
        ir /= np.sqrt((ir ** 2).sum())
        m = len(x) + ir_len
        size = 1 << (m - 1).bit_length()
        y = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]
        return y
    L = 0.75 * L + 0.35 * verb(L, 1)
    R = 0.75 * R + 0.35 * verb(R, 2)
    ns = int(sr * dur)
    L, R = L[:ns], R[:ns]
    t2 = tt[:ns]
    fade = np.clip(np.minimum(t2 / 0.3, (dur - t2) / 1.8), 0, 1)
    L *= fade; R *= fade
    peak = max(np.abs(L).max(), np.abs(R).max())
    st = np.stack([L, R], axis=1) / peak * 0.7
    out = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.tobytes())


def music(path, dur=DUR):
    """Default background track for all videos: lo-fi style (see music_styles.py)."""
    from music_styles import lofi
    lofi(path, dur)


if __name__ == "__main__":
    music("music.wav")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", "music.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart", "ibuprofen_short.mp4"], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    print("done")
