"""Copyright-free background music styles for the How Drugs Work Shorts (all synthesised from scratch).

  python3 music_styles.py            -> writes music_samples/1_tinch_pianino.mp3 ... 5_lofi.mp3
  from music_styles import STYLES; STYLES["lofi"]("out.wav", 30)
"""
import os, subprocess, wave
import numpy as np

SR = 44100


def f(m):
    return 440.0 * 2 ** ((m - 69) / 12)


class Mix:
    def __init__(self, dur):
        self.dur = dur
        self.n = int(SR * (dur + 2.0))
        self.t = np.arange(self.n) / SR
        self.L = np.zeros(self.n)
        self.R = np.zeros(self.n)

    def add(self, start, sig, pan=0.0):
        i0 = int(start * SR)
        if i0 >= self.n:
            return
        i1 = min(self.n, i0 + len(sig))
        self.L[i0:i1] += sig[: i1 - i0] * (1 - pan)
        self.R[i0:i1] += sig[: i1 - i0] * (1 + pan)

    def tone(self, m, start, length, amp, harm, tau, pan=0.0, attack=0.006, trem=0.0):
        x = self.t[: int(length * SR)]
        env = np.minimum(x / attack, 1.0) * np.exp(-x / tau) * np.clip((x[-1] - x) / 0.2, 0, 1)
        if trem:
            env = env * (1 - trem + trem * np.sin(2 * np.pi * 5.0 * x))
        sig = sum(a * np.sin(2 * np.pi * f(m) * (h + 1) * x) for h, a in enumerate(harm) if a)
        self.add(start, sig * env * amp, pan)

    def pad(self, chord, start, length, amp, swell=1.0):
        x = self.t[: int((length + swell) * SR)]
        env = np.clip(x / swell, 0, 1) * np.clip((length + swell - x) / swell, 0, 1)
        for m in chord:
            for det, pan in ((-0.3, -0.45), (0.3, 0.45)):
                self.add(start, amp * env * np.sin(2 * np.pi * (f(m) + det) * x), pan)

    def kick(self, start, amp=0.5):
        x = self.t[: int(0.35 * SR)]
        ph = 2 * np.pi * (45 * x + 60 / 25 * (1 - np.exp(-x * 25)))
        self.add(start, amp * np.sin(ph) * np.exp(-x * 9))

    def noise_hit(self, start, amp, tau, length, bright=1, pan=0.0, seed=0):
        k = int(length * SR)
        nz = np.random.default_rng(seed).standard_normal(k + bright)
        for _ in range(bright):
            nz = np.diff(nz)
        x = self.t[:k]
        self.add(start, amp * nz[:k] * np.exp(-x / tau), pan)

    def finish(self, path, verb=0.3, lowpass=None, crackle=False, fade_in=0.3, fade_out=1.8):
        rng = np.random.default_rng(7)
        ir_len = int(1.6 * SR)
        decay = np.exp(-np.arange(ir_len) / (0.45 * SR))

        def conv(x, seed):
            ir = np.random.default_rng(seed).standard_normal(ir_len) * decay
            ir /= np.sqrt((ir ** 2).sum())
            size = 1 << (len(x) + ir_len - 1).bit_length()
            return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]

        L = (1 - verb * 0.5) * self.L + verb * conv(self.L, 1)
        R = (1 - verb * 0.5) * self.R + verb * conv(self.R, 2)
        if crackle:
            k = self.n
            c = np.zeros(k)
            idx = rng.integers(0, k, int(self.dur * 9))
            c[idx] = rng.uniform(-1, 1, len(idx))
            hiss = rng.standard_normal(k) * 0.004
            L += 0.05 * c + hiss
            R += 0.05 * np.roll(c, 37) + hiss
        if lowpass:
            def lp(x):
                X = np.fft.rfft(x)
                fr = np.fft.rfftfreq(len(x), 1 / SR)
                return np.fft.irfft(X / np.sqrt(1 + (fr / lowpass) ** 4), len(x))
            L, R = lp(L), lp(R)
        ns = int(SR * self.dur)
        L, R, t = L[:ns], R[:ns], self.t[:ns]
        fade = np.clip(np.minimum(t / fade_in, (self.dur - t) / fade_out), 0, 1)
        st = np.stack([L * fade, R * fade], axis=1)
        st = st / np.sqrt((st ** 2).mean()) * 0.14      # equal loudness across styles
        st = np.tanh(st * 1.4) / 1.4                   # gentle limiter instead of peak normalisation
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((st * 32767).astype(np.int16).tobytes())


PIANO = [1.0, 0.45, 0.22, 0.1, 0.05]
BELL = [1.0, 0.0, 0.25, 0.0, 0.08]


def tinch_pianino(path, dur=30):
    """1. Calm piano + bell (current default)."""
    from make_video import music_calm
    music_calm(path, dur=dur)


def kashfiyot(path, dur=30):
    """2. 'Discovery' — wonder/science documentary: pulsing 16th arpeggio, pad, sparkles."""
    m = Mix(dur)
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G
    seg = 3.75
    for k in range(int(np.ceil(dur / seg))):
        ch, t0 = chords[k % 4], k * seg
        m.pad([c - 12 for c in ch], t0, seg, 0.045, swell=1.2)
        m.tone(ch[0] - 24, t0, 3.6, 0.25, [1.0, 0.25], 1.8)
        if k >= 1:
            for j in range(16):
                note = ch[j % 3] + 12 + (12 if j % 8 >= 6 else 0)
                m.tone(note, t0 + j * seg / 16, 0.6, 0.07, [1, 0, 0.3, 0, 0.15], 0.16, pan=0.5 if j % 2 else -0.5)
        for s in (0, 1):
            m.tone(ch[(k + s) % 3] + 36, t0 + s * seg / 2 + 0.3, 2.5, 0.035, BELL, 1.2, pan=0.6 - 1.2 * s)
    m.finish(path, verb=0.45)


def quvnoq(path, dur=30):
    """3. Cheerful marimba — upbeat, light percussion."""
    m = Mix(dur)
    beat = 60 / 112
    bar = beat * 4
    chords = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]   # C G Am F
    patt = [0, 2, 1, 2, 0, 2, 1, 2]
    for k in range(int(np.ceil(dur / bar))):
        ch, t0 = chords[k % 4], k * bar
        for j, p in enumerate(patt):
            note = ch[p] + 12 + (12 if j == 5 else 0)
            m.tone(note, t0 + j * beat / 2, 0.8, 0.13, [1.0, 0, 0, 0.35], 0.17, pan=0.3 if j % 2 else -0.3, attack=0.002)
        for b in (0, 2):
            m.tone(ch[0] - 12, t0 + b * beat, 0.9, 0.22, [1.0, 0.2], 0.35)
            m.kick(t0 + b * beat, 0.35)
        for b in (1, 3):
            m.noise_hit(t0 + b * beat, 0.07, 0.05, 0.25, bright=1, seed=k * 4 + b)
        for j in range(8):
            m.noise_hit(t0 + j * beat / 2 + beat / 4, 0.012, 0.02, 0.08, bright=2, pan=0.4, seed=100 + k * 8 + j)
    m.finish(path, verb=0.2)


def yurak(path, dur=30):
    """4. Heartbeat — medical/tense-but-soft: lub-dub pulse, dark pad, sparse piano."""
    m = Mix(dur)
    hb = 60 / 70
    chords = [[53, 57, 60, 64], [48, 52, 55, 59], [50, 53, 57, 60], [46, 50, 53, 57]]   # Fmaj7 Cmaj7 Dm7 Bbmaj7
    seg = hb * 4
    for k in range(int(np.ceil(dur / seg))):
        ch, t0 = chords[k % 4], k * seg
        m.pad([c - 12 for c in ch], t0, seg, 0.04, swell=1.5)
        for b in range(4):
            tb = t0 + b * hb
            m.kick(tb, 0.45)
            m.kick(tb + 0.2, 0.28)
        m.tone(ch[-1] + 12, t0, 3.0, 0.12, PIANO, 1.0, pan=-0.2)
        m.tone(ch[1] + 24, t0 + 2 * hb, 3.0, 0.09, PIANO, 1.0, pan=0.2)
    m.finish(path, verb=0.4, lowpass=6000)


def lofi(path, dur=30, fade_in=0.3, fade_out=1.8):
    """5. Lo-fi study beat — mellow electric piano, swung drums, vinyl crackle."""
    m = Mix(dur)
    beat = 60 / 80
    bar = beat * 4
    chords = [[50, 53, 57, 60, 64], [43, 53, 57, 59, 64], [48, 52, 55, 59, 62], [45, 48, 52, 55, 59]]  # Dm9 G13 Cmaj9 Am9
    sw = beat / 2 * 0.62
    for k in range(int(np.ceil(dur / bar))):
        ch, t0 = chords[k % 4], k * bar
        for i, n_ in enumerate(ch[1:]):
            m.tone(n_, t0 + i * 0.02, 2.6, 0.075, [1.0, 0.25, 0.05], 0.9, pan=-0.2 + 0.1 * i, trem=0.15)
        for i, n_ in enumerate(ch[1:]):
            m.tone(n_ + 12 if i == 3 else n_, t0 + beat * 1.5 + sw - beat / 2 + i * 0.02, 1.4, 0.05, [1.0, 0.25, 0.05], 0.6, trem=0.15)
        m.tone(ch[0] - 12, t0, 1.6, 0.25, [1.0, 0.2], 0.7)
        m.tone(ch[0] - 12, t0 + beat * 2.5, 1.0, 0.18, [1.0, 0.2], 0.5)
        m.kick(t0, 0.5); m.kick(t0 + beat * 2.5, 0.4)
        for b in (1, 3):
            m.noise_hit(t0 + b * beat, 0.06, 0.09, 0.3, bright=1, seed=k * 4 + b)
        for j in range(4):
            m.noise_hit(t0 + j * beat, 0.012, 0.02, 0.06, bright=2, pan=0.3, seed=200 + k * 8 + j)
            m.noise_hit(t0 + j * beat + sw, 0.008, 0.02, 0.06, bright=2, pan=0.3, seed=300 + k * 8 + j)
    m.finish(path, verb=0.25, lowpass=3500, crackle=True, fade_in=fade_in, fade_out=fade_out)


STYLES = {
    "tinch_pianino": tinch_pianino,
    "kashfiyot": kashfiyot,
    "quvnoq": quvnoq,
    "yurak": yurak,
    "lofi": lofi,
}

if __name__ == "__main__":
    os.makedirs("music_samples", exist_ok=True)
    for k, (name, fn) in enumerate(STYLES.items(), 1):
        wav = f"music_samples/{k}_{name}.wav"
        fn(wav, 30)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-b:a", "192k", wav[:-4] + ".mp3"], check=True)
        os.remove(wav)
        print("ok", wav[:-4] + ".mp3")
