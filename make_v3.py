"""v3 re-cuts of the four Shorts, following the channel analytics (43% average view percentage):
  * strong first frame: hook text + subtitle from t=0, channel badge only after 2 s
  * shorter: 22-24 s
  * seamless loop: the last scene returns to the opening visual and its line leads back into the hook

  python3 make_v3.py ibuprofen|antibiotics|caffeine|aspirin   -> <name>_v3.mp4 + .srt
"""
import math, sys, subprocess
from PIL import Image, ImageDraw
import make_video as mv
import make_antibiotics as ab
import make_caffeine as mc
import make_aspirin as ma
from make_video import W, H, FPS, F, FR, BG, STARS, CYAN, WHITE, text_c, ease
from music_styles import lofi

CLEAR = Image.new("RGBA", (W, H), (0, 0, 0, 0))
STARS0, BG0 = list(STARS), BG


# ---------- helpers ----------
def base(t):
    img = BG0.copy()
    d = ImageDraw.Draw(img)
    for sx, sy, sr in STARS0:
        tw = 0.5 + 0.5 * math.sin(t * 2 + sx)
        c = int(60 + 80 * tw)
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(c, c, c + 30))
    return img


def badge(d, t):
    if t < 2.0:
        return
    a = ease((t - 2.0) / 0.4)
    y = 70 - (1 - a) * 40
    d.rounded_rectangle((60, y, W - 60, y + 100), 30, fill=(18, 30, 62), outline=CYAN, width=3)
    text_c(d, y + 22, "HOW DRUGS WORK", F[56], CYAN, a, base=(18, 30, 62))


def paste_band(img, ov, src_top, src_bot, dst_top, s=1.0):
    band = ov.crop((0, src_top, W, src_bot))
    if s != 1.0:
        band = band.resize((int(W * s), int(band.height * s)), Image.LANCZOS)
    img.paste(band, ((W - band.width) // 2, dst_top), band)


def overlay_scaled(img, fn, t, L):
    """Full-height scene function -> shrink into the Shorts-safe zone (y 230-1040)."""
    ov = CLEAR.copy()
    fn(ImageDraw.Draw(ov), t, L)
    ov = ov.crop((0, 0, W, 1660))     # drop old low disclaimer lines
    paste_band(img, ov, 170, 1295, 230, s=0.72)


def direct(fn, needs_img=False):
    def r(img, t, L):
        d = ImageDraw.Draw(img)
        fn(d, t, L, img) if needs_img else fn(d, t, L)
    return r


# ---------- ibuprofen (monolithic old frame -> time-mapped bands) ----------
_rec = []
def _ibu_patch():
    mv.caption = lambda *a, **k: None
    mv.header = lambda d, t: None
    mv.BG, mv.STARS = CLEAR, []


def ibu(old_t):
    def r(img, t, L):
        tt = min(max(old_t(L), 0.45), 29.5)
        ov = mv.frame(int(tt * FPS))
        if tt < 3.5:
            paste_band(img, ov, 560, 1420, 230)
        else:
            paste_band(img, ov, 350, 1170, 190)
    return r


# ---------- video definitions: (start, end, subtitle, renderer, old_len) ----------
def defs(name):
    if name == "ibuprofen":
        _ibu_patch()
        S = [
            (0.0, 2.5, "Ibuprofen og'riqni qanday to'xtatadi?", lambda L: 0.6 + L * 1.1),
            (2.5, 7.0, "Jarohatlangan hujayra prostaglandin — og'riq signalini chiqaradi.", lambda L: 3.5 + L * 6 / 4.5),
            (7.0, 11.0, "Uni COX fermenti ishlab chiqaradi.", lambda L: 9.5 + L * 6 / 4.0),
            (11.0, 16.0, "Ibuprofen COX ni to'sib qo'yadi — signal to'xtaydi.", lambda L: 15.5 + L * 7 / 5.0),
            (16.0, 20.5, "Og'riq va yallig'lanish kamayadi.", lambda L: 22.5 + L * 4.5 / 4.5),
            (20.5, 22.5, "Shifokor tavsiyasi bilan qabul qiling!", lambda L: 3.3),
        ]
        return [(a, b, txt, ibu(fn)) for a, b, txt, fn in S]
    if name == "antibiotics":
        f = ab.SCENE_FUNCS_ORIG
        S = [
            (0.0, 2.5, "Antibiotik shamollashni davolamaydi!", f[0], 3.5),
            (2.5, 7.0, "U faqat bakteriyani o'ldiradi. Shamollash esa — virus.", f[1], 5.5),
            (7.0, 11.5, "Penitsillin bakteriya devorini buzadi va u yorilib ketadi.", f[2], 5.0),
            (11.5, 15.5, "Uni 1928-yilda Fleming oddiy mog'ordan topgan.", f[3], 5.0),
            (15.5, 21.0, "Keraksiz ichilsa, bakteriyalar chidamli bo'ladi — har yili 1 milliondan ortiq o'lim.", f[4], 6.5),
            (21.0, 23.5, "Shuning uchun esda tuting:", f[0], None),
        ]
        return [(a, b, txt, _scaled(fn, a, b, ol)) for a, b, txt, fn, ol in S]
    if name == "caffeine":
        S = [
            (0.0, 2.5, "Kofein sizni uyg'otmaydi!", direct(mc.s_hook), 3.5),
            (2.5, 8.0, "U charchoqni yashiradi: miyadagi adenozin \"qulf\"larini egallab oladi.", direct(mc.s_block), 5.5),
            (8.0, 12.0, "Natijada diqqat oshadi, yurak tezroq uradi.", direct(mc.s_heart), 5.0),
            (12.0, 17.0, "5 soatdan keyin ham yarmi qonda qoladi — kechki qahva uyquni buzadi.", direct(mc.s_graph), 6.0),
            (17.0, 21.0, "Me'yor — kuniga 400 mg gacha. Homilador ayollar ehtiyot bo'lsin!", direct(mc.s_outro), 5.0),
            (21.0, 23.5, "Esda tuting:", direct(mc.s_hook), None),
        ]
        return [(a, b, txt, _timed(r, a, b, ol)) for a, b, txt, r, ol in S]
    if name == "aspirin":
        S = [
            (0.0, 2.5, "Bu dori daraxt po'stlog'idan boshlangan!", direct(ma.s_hook), 3.5),
            (2.5, 6.5, "3500 yil oldin og'riqqa tol po'stlog'i ishlatilgan.", direct(ma.s_egypt), 5.0),
            (6.5, 10.0, "1897-yilda undan aspirin sintez qilindi.", direct(ma.s_synth), 5.0),
            (10.0, 14.5, "U og'riq, isitma va yallig'lanishni kamaytiradi.", direct(ma.s_cox), 5.5),
            (14.5, 19.5, "Qonni suyultiradi — ta'siri 7–10 kun saqlanadi.", direct(ma.s_blood), 6.0),
            (19.5, 22.5, "16 yoshga to'lmaganlarga faqat shifokor tavsiyasi bilan!", direct(ma.s_outro), 5.0),
            (22.5, 24.0, "Ishonasizmi?", direct(ma.s_hook), None),
        ]
        return [(a, b, txt, _timed(r, a, b, ol)) for a, b, txt, r, ol in S]
    raise SystemExit("unknown video")


def _timed(r, a, b, old_len):
    def g(img, t, L):
        Lo = 3.0 if old_len is None else L * old_len / (b - a)
        r(img, t, Lo)
    return g


def _scaled(fn, a, b, old_len):
    def g(img, t, L):
        Lo = 0.3 if old_len is None else L * old_len / (b - a)   # loop scene = exact opening state
        overlay_scaled(img, fn, t, Lo)
    return g


ab.SCENE_FUNCS_ORIG = list(ab.SCENE_FUNCS)
DISCLAIMER = "Faqat ta'limiy maqsadda. Shifokor bilan maslahatlashing."


def render(name):
    scenes = defs(name)
    dur = scenes[-1][1]
    ab.SCENES = [(a, b, txt) for a, b, txt, _ in scenes]
    ab.GROUPS = ab.build_words()
    s, e, g = ab.GROUPS[0]                       # first subtitle visible on the very first frame
    g = [(g[0][0], 0.0, g[0][2])] + g[1:]
    ab.GROUPS[0] = (0.0, e, g)
    ab.SUB_Y, ab.SUB_MAXW = 1110, W - 300
    out = f"{name}_v3"
    ab.write_srt(out + ".srt")
    lofi("music.wav", dur, fade_in=0.05, fade_out=0.4)
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", "music.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", out + ".mp4"], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        t = i / FPS
        k = next(j for j, sc in enumerate(scenes) if sc[0] <= t < sc[1] or j == len(scenes) - 1)
        a, b, _, r = scenes[k]
        img = base(t)
        r(img, t, t - a)
        d = ImageDraw.Draw(img)
        badge(d, t)
        ab.subtitles(d, t)
        if k >= len(scenes) - 2 and name != "ibuprofen":
            d.text((W / 2 - d.textlength(DISCLAIMER, font=FR[34]) / 2, 1240), DISCLAIMER, font=FR[34], fill=(200, 210, 235))
        p.stdin.write(img.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print("done", out, dur)


if __name__ == "__main__":
    mc.load_molecule()
    render(sys.argv[1])
