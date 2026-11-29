"""How Drugs Work — 30s Shorts: "Paratsetamol qanday ishlaydi?"
Reuses the drawing helpers/style from make_video.py.
Usage: python3 make_paracetamol.py  -> paracetamol_short.mp4
"""
import math, subprocess
from PIL import Image, ImageDraw
from make_video import (W, H, FPS, DUR, N, F, FR, BG, BG2, STARS, CYAN, RED, YEL, WHITE, GREEN,
                        ease, text_c, wrap_lines, header, caption, bolt, music)

ORANGE = (255, 150, 60)


def tablet(d, x, y, s):
    r = 110 * s
    d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE, outline=(190, 200, 225), width=int(6 * s) + 1)
    d.line((x - r * 0.7, y, x + r * 0.7, y), fill=(190, 200, 225), width=int(8 * s) + 1)
    if s > 0.8:
        text_c_at(d, x, y + r + 20 * s, "500 mg", FR[44], WHITE)


def text_c_at(d, x, y, s, font, fill):
    w = d.textlength(s, font=font)
    d.text((x - w / 2, y), s, font=font, fill=fill)


def brain(d, cx, cy, s, glow=0.0):
    col = (255, 150, 190)
    if glow > 0:
        for k in range(5, 0, -1):
            rr = k * 14 * glow
            d.ellipse((cx - 260 * s - rr, cy - 190 * s - rr, cx + 260 * s + rr, cy + 170 * s + rr),
                      outline=(90, 60 + 25 * k, 120), width=3)
    blobs = [(-150, -40, 130), (-40, -100, 140), (90, -80, 135), (160, 10, 115), (-110, 70, 120), (40, 50, 130)]
    for bx, by, br in blobs:
        d.ellipse((cx + (bx - br) * s, cy + (by - br) * s, cx + (bx + br) * s, cy + (by + br) * s), fill=col)
    # folds
    for k, (bx, by, br) in enumerate(blobs):
        d.arc((cx + (bx - br * 0.6) * s, cy + (by - br * 0.6) * s, cx + (bx + br * 0.6) * s, cy + (by + br * 0.6) * s),
              200 + k * 40, 320 + k * 40, fill=(210, 100, 150), width=int(8 * s))
    d.line((cx, cy - 210 * s, cx + 10 * s, cy + 170 * s), fill=(210, 100, 150), width=int(8 * s))
    # brain stem
    d.rounded_rectangle((cx - 30 * s, cy + 140 * s, cx + 30 * s, cy + 260 * s), 20, fill=(230, 120, 165))


def thermometer(d, cx, cy, temp):
    lvl = (temp - 35.5) / 4.0
    col = tuple(int(GREEN[i] + (RED[i] - GREEN[i]) * max(0, min(1, (temp - 36.8) / 2.2))) for i in range(3))
    d.rounded_rectangle((cx - 45, cy - 330, cx + 45, cy + 150), 45, fill=(230, 235, 250))
    d.ellipse((cx - 90, cy + 90, cx + 90, cy + 270), fill=(230, 235, 250))
    d.ellipse((cx - 70, cy + 110, cx + 70, cy + 250), fill=col)
    top = cy + 140 - 440 * lvl
    d.rounded_rectangle((cx - 22, top, cx + 22, cy + 150), 22, fill=col)
    for k in range(8):
        yy = cy + 120 - k * 55
        d.line((cx + 55, yy, cx + 85, yy), fill=WHITE, width=4)
    return col


def liver(d, cx, cy, s):
    pts = [(-260, -60), (-180, -140), (0, -150), (180, -120), (270, -60), (230, 0), (80, 60), (-60, 130), (-200, 110), (-270, 30)]
    d.polygon([(cx + x * s, cy + y * s) for x, y in pts], fill=(170, 70, 60), outline=(230, 120, 100))
    d.line((cx - 10 * s, cy - 150 * s, cx + 40 * s, cy + 70 * s), fill=(120, 40, 40), width=int(6 * s))


def warn_tri(d, cx, cy, s, a):
    pts = [(cx, cy - 130 * s), (cx - 150 * s, cy + 120 * s), (cx + 150 * s, cy + 120 * s)]
    d.polygon(pts, fill=YEL)
    w = d.textlength("!", font=F[110])
    d.text((cx - w / 2, cy - 70 * s), "!", font=F[110], fill=(30, 30, 40))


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
        tablet(d, W / 2, 720 + math.sin(t * 3) * 20, 1.6 * s)
        wrap_lines(d, 1080, ["PARATSETAMOL", "qanday ishlaydi?"], F[88], YEL, a)
        text_c(d, 1440, "30 soniyada tushuntiramiz", FR[44], WHITE, a)
    elif t < 9.5:  # goes to the brain
        L = t - 3.5
        brain(d, W / 2, 680, 1.0, glow=ease((L - 2.2) / 0.8))
        k = ease(L / 2.2)
        tablet(d, W / 2, 1250 - 600 * k, 0.45 * (1 - 0.6 * k) + 0.05)
        caption(d, ["Paratsetamol asosan", "MIYADA ishlaydi"], L)
    elif t < 15.5:  # dims pain signals
        L = t - 9.5
        brain(d, W / 2, 680, 1.0, glow=0.6 + 0.2 * math.sin(t * 4))
        dim = ease((L - 1.0) / 2.5)
        col = tuple(int(YEL[c] * (1 - dim) + 70 * dim) for c in range(3))
        for k, (bx, by) in enumerate([(-330, 520), (330, 520), (-360, 860), (360, 860)]):
            jit = math.sin(t * 12 + k) * 10 * (1 - dim)
            bolt(d, W / 2 + bx + jit, by, 1.3 * (1 - 0.4 * dim), col)
        if L > 3.2:
            text_c(d, 1060, "Og'riq sezgisi susaydi", F[56], GREEN, ease((L - 3.2) / 0.5), base=BG2)
        caption(d, ["Miyaga boradigan", "og'riq signallarini", "susaytiradi"], L)
    elif t < 21.5:  # fever
        L = t - 15.5
        temp = 39.2 - 2.4 * ease((L - 1.0) / 3.0)
        col = thermometer(d, W / 2 - 160, 760, temp)
        d.text((W / 2 + 10, 640), f"{temp:.1f}°C", font=F[88], fill=col)
        d.text((W / 2 + 10, 770), "Gipotalamus =", font=FR[44], fill=WHITE)
        d.text((W / 2 + 10, 830), "tana 'termostati'", font=FR[44], fill=WHITE)
        caption(d, ["Miyadagi 'termostat'ga", "ta'sir qilib,", "ISITMANI tushiradi"], L, YEL)
    elif t < 27.0:  # liver warning
        L = t - 21.5
        a = ease(L / 0.5)
        liver(d, W / 2, 820, 1.2)
        warn_tri(d, W / 2 + 240, 600, 0.75 + 0.05 * math.sin(t * 8), a)
        text_c(d, 1030, "JIGAR", F[72], (255, 140, 120), a, base=BG2)
        caption(d, ["DIQQAT! Me'yordan", "oshirilsa jigarga", "jiddiy zarar qiladi"], L, RED)
    else:  # outro
        L = t - 27.0
        a = ease(L / 0.5)
        pulse = 1 + 0.05 * math.sin(t * 6)
        bw, bh = 760 * pulse, 150 * pulse
        d.rounded_rectangle((W / 2 - bw / 2, 760 - bh / 2, W / 2 + bw / 2, 760 + bh / 2), 40, fill=RED)
        text_c(d, 760 - 50, "OBUNA BO'LING", F[72], WHITE, a, base=RED)
        wrap_lines(d, 960, ["Keyingi videoda:", "Antibiotiklar qanday ishlaydi?"], F[56], CYAN, a)
        wrap_lines(d, 1380, ["Bu video faqat ta'limiy maqsadda.", "Dori ichishdan oldin", "shifokor bilan maslahatlashing."], FR[44], WHITE, a)

    if t < 0.4 or t > DUR - 0.4:
        k = min(t, DUR - t) / 0.4
        img = Image.blend(Image.new("RGB", (W, H)), img, max(0, k))
    return img


if __name__ == "__main__":
    music("music.wav")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", "music.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart", "paracetamol_short.mp4"], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    print("done")
