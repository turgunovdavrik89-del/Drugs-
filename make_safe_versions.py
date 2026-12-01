"""Shorts-safe re-renders of the ibuprofen and antibiotics videos.

YouTube Shorts covers the lower ~30% of the screen (channel name, caption) and the right edge
(like/comment buttons). These versions keep all visuals above y~1040 and text/subtitles between
y~1010 and ~1290, and start on a real frame instead of fading in from black.

  python3 make_safe_versions.py ibuprofen    -> ibuprofen_safe.mp4
  python3 make_safe_versions.py antibiotics  -> antibiotics_safe.mp4 (+ .srt)
"""
import math, sys, subprocess
from PIL import Image, ImageDraw
import make_video as mv
import make_antibiotics as ab
from make_video import W, H, FPS, DUR, N, F, FR, BG, STARS, WHITE, ease, wrap_lines, header, music

CLEAR = Image.new("RGBA", (W, H), (0, 0, 0, 0))


def base_frame(t):
    img = BG.copy()
    d = ImageDraw.Draw(img)
    for sx, sy, sr in STARS:
        tw = 0.5 + 0.5 * math.sin(t * 2 + sx)
        c = int(60 + 80 * tw)
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(c, c, c + 30))
    return img


def paste_band(img, ov, src_top, src_bot, dst_top, s=1.0):
    band = ov.crop((0, src_top, W, src_bot))
    if s != 1.0:
        band = band.resize((int(W * s), int(band.height * s)), Image.LANCZOS)
    img.paste(band, ((W - band.width) // 2, dst_top), band)


# ---------------- ibuprofen ----------------
def ibuprofen_frame(i):
    t = i / FPS
    rec = []
    mv.caption = lambda d, lines, local, color=WHITE: rec.append((lines, local, color))
    mv.header = lambda d, t: None
    mv.BG, mv.STARS = CLEAR, []
    j = min(max(i, int(0.7 * FPS)), int((DUR - 0.4) * FPS) - 1)   # skip the black fade in/out
    ov = mv.frame(j)
    img = base_frame(t)
    if t < 3.5:            # hook: no caption, may use more height
        paste_band(img, ov, 560, 1540, 250)
    elif t >= 27.0:        # outro
        paste_band(img, ov, 670, 1540, 230)
    else:                  # explainer scenes: visuals up, caption box in the safe middle band
        paste_band(img, ov, 350, 1170, 180)
    d = ImageDraw.Draw(img)
    header(d, t)
    for lines, local, color in rec:
        a = ease(local / 0.5)
        d.rounded_rectangle((50, 1010, W - 50, 1010 + 50 + len(lines) * 80), 36, fill=(18, 34, 70))
        wrap_lines(d, 1030 + (1 - a) * 30, lines, F[64], color, a)
    return img


# ---------------- antibiotics ----------------
ANTI_DISCLAIMER = "Faqat ta'limiy maqsadda. Shifokor bilan maslahatlashing."


def antibiotics_frame(i):
    t = i / FPS
    img = base_frame(t)
    idx = next(k for k, (s, e, _) in enumerate(ab.SCENES) if s <= t < e or k == len(ab.SCENES) - 1)
    s0 = ab.SCENES[idx][0]
    ov = CLEAR.copy()
    od = ImageDraw.Draw(ov)
    ab.SCENE_FUNCS[idx](od, t, t - s0)
    if idx == len(ab.SCENES) - 1:
        od.rectangle((0, 1650, W, 1760), fill=(0, 0, 0, 0))   # drop the low disclaimer, re-drawn higher below
    paste_band(img, ov, 170, 1295, 230, s=0.72)
    d = ImageDraw.Draw(img)
    header(d, t)
    ab.subtitles(d, t)
    if idx == len(ab.SCENES) - 1:
        d.text((W / 2 - d.textlength(ANTI_DISCLAIMER, font=FR[34]) / 2, 1240), ANTI_DISCLAIMER,
               font=FR[34], fill=(200, 210, 235))
    return img


if __name__ == "__main__":
    which = sys.argv[1]
    if which == "ibuprofen":
        fn, name = ibuprofen_frame, "ibuprofen_safe"
    else:
        ab.SUB_Y, ab.SUB_MAXW = 1110, W - 300
        ab.write_srt("antibiotics_safe.srt")
        fn, name = antibiotics_frame, "antibiotics_safe"
    music("music.wav")
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", "music.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart", name + ".mp4"], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(fn(i).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print("done", name)
