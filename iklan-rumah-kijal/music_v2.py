"""Version 2 music: warm, premium corporate-inspiring piano piece, 120 BPM (half-time feel), F major, 32 s.
Scene changes in the video sit on bar lines (1 bar = 2 s). Original, synthesized here: no samples.
Usage: python3 music_v2.py out.wav"""
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 44100
BEAT = 0.5; S16 = BEAT / 4; BAR = 2.0
TOTAL = 32.0
N = int(SR * TOTAL)
rng = np.random.default_rng(11)
tt = np.arange(N) / SR

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def bus(): return np.zeros((N, 2))
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x, axis=0)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)

def place(b, sig, t, pan=0.0, gain=1.0):
    i = int(round(t * SR))
    if i >= N or i < 0: return
    sig = sig[: N - i] * gain
    if sig.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        b[i:i + len(sig), 0] += sig * l * 1.414
        b[i:i + len(sig), 1] += sig * r * 1.414
    else:
        b[i:i + len(sig)] += sig

# ---------------- harmony ----------------
# F(add9) - C/E - Dm7 - Bb(add9): (left-hand bass, right-hand arpeggio notes)
PROG = [
    (29, [53, 60, 65, 67, 69, 72]),   # F
    (28, [52, 60, 64, 67, 72, 74]),   # C/E
    (26, [50, 57, 62, 65, 69, 72]),   # Dm7
    (22, [46, 58, 62, 65, 70, 72]),   # Bb add9
]
ARP = [0, 2, 3, 4, 5, 4, 3, 2]          # 8th-note pattern through the voicing

# ---------------- instruments ----------------
def piano(m, dur, vel=1.0):
    f = mtof(m); n = int((dur + 1.2) * SR); t = np.arange(n) / SR
    x = np.zeros(n); B = 0.0004
    bright = 0.6 + 0.4 * vel
    for k in range(1, 14):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > 16000: break
        amp = (1 / k ** 1.25) * (bright ** (k - 1))
        x += amp * np.sin(2 * np.pi * fk * t + rng.random() * 6.28) * np.exp(-t * (0.9 + 0.45 * k) * (1 + (m - 60) / 60))
    x += lp(rng.standard_normal(n), 2500) * np.exp(-t / 0.006) * 0.15       # hammer
    rel = np.clip(1 - (t - dur) / 0.35, 0, 1)                                # damper
    x *= np.minimum(t / 0.002, 1) * rel
    return x * 0.16 * vel

def bell(m, dur):
    f = mtof(m); n = int((dur + 1.5) * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.9) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.25) \
        + 0.15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.08)
    return x * np.minimum(t / 0.003, 1) * 0.09

def strings(notes, dur):
    n = int((dur + 0.8) * SR); t = np.arange(n) / SR; x = np.zeros((n, 2))
    for m in notes:
        f = mtof(m)
        for c, dt in ((0, -0.003), (1, 0.004), (0, 0.006), (1, -0.005)):
            vib = 1 + 0.0025 * np.sin(2 * np.pi * 5.2 * t + rng.random() * 6)
            ph = np.cumsum(f * (1 + dt) * vib) / SR
            x[:, c] += 2 * (ph % 1) - 1
    x = lp(x, 1600, 2)
    e = np.minimum(t / 0.6, 1) * np.clip(1 - (t - dur) / 0.8, 0, 1)
    return x * e[:, None] * 0.018

def sub(m, dur):
    f = mtof(m); n = int((dur + 0.1) * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)
    return x * np.minimum(t / 0.02, 1) * np.clip(1 - (t - dur) / 0.1, 0, 1) * 0.32

def kick():
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 42 + 80 * np.exp(-t / 0.04)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.35)
    return np.tanh(1.3 * x) * 0.7

def boom():  # cinematic low impact
    n = int(3.0 * SR); t = np.arange(n) / SR
    f = 34 + 60 * np.exp(-t / 0.12)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 1.1)
    x += lp(rng.standard_normal(n), 400) * np.exp(-t / 0.25) * 0.5
    return np.tanh(1.2 * x) * 0.75

def snap():  # soft clap / rim
    n = int(0.3 * SR); t = np.arange(n) / SR
    nz = bp(rng.standard_normal(n), 1200, 6000)
    e = sum((t >= d) * np.exp(-np.maximum(t - d, 0) / w) for d, w in ((0, .01), (.012, .012), (.024, .1)))
    return nz * e * 0.28

def shaker():
    n = int(0.09 * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 5500, 12000) * np.minimum(t / 0.012, 1) * np.exp(-t / 0.03) * 0.12

def swell(dur):  # reverse cymbal
    n = int(dur * SR); t = np.arange(n) / SR
    x = hp(rng.standard_normal((n, 2)), 3500) * ((t / dur) ** 3)[:, None]
    return x * 0.10

def air(dur=0.6):  # soft transition swish
    n = int(dur * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n); out = np.zeros(n); blk = 1024
    for k in range(0, n, blk):
        p = k / n; fc = 600 + 2600 * np.sin(np.pi * p)
        out[k:k + blk] = bp(nz[k:k + blk], fc * 0.6, fc * 1.5, 1)
    return out * np.sin(np.pi * t / dur) ** 2 * 0.12

# ---------------- arrangement ----------------
pn, bl, st, bs, dr, fx = bus(), bus(), bus(), np.zeros(N), bus(), bus()
FINAL = 30.0
for b in range(15):
    lh, rh = PROG[b % 4]
    t0 = b * BAR
    intro = b < 2
    # left hand: bass octave on 1, fifth/octave on 3
    place(pn, piano(lh + 12, 1.9, 0.75), t0, pan=-0.25)
    if not intro: place(pn, piano(lh + 24, 0.9, 0.55), t0 + 2 * BEAT, pan=-0.2)
    # right hand arpeggio in 8ths
    for i, idx in enumerate(ARP):
        vel = 0.62 + (0.18 if i % 2 == 0 else 0) + (0.1 if not intro else 0)
        m = rh[idx] + (12 if (b >= 12 and i in (3, 4)) else 0)
        place(pn, piano(m, BEAT * 0.9, vel), t0 + i * BEAT / 2 + rng.normal(0, 0.004), pan=0.15 + 0.1 * (idx / 5))
    # strings from the drop, held chords
    if b >= 2 and b != 11:
        place(st, strings([n - 12 for n in rh[:4]], BAR), t0)
    if b == 11:
        place(st, strings([n - 12 for n in rh[:4]], BAR * 1.1), t0, gain=0.7)
    # sub bass
    if b >= 2: s = sub(lh + 12, BAR - 0.05); bs[int(t0 * SR):int(t0 * SR) + len(s)] += s[: N - int(t0 * SR)] * (0.6 if b == 11 else 1)
    # drums: half-time from bar 2, claps on 2&4 from bar 8, out in bar 11
    if b >= 2 and b != 11:
        place(dr, kick(), t0); place(dr, kick(), t0 + 2.5 * BEAT if b % 2 else t0 + 2 * BEAT, gain=0.75)
        place(dr, snap(), t0 + 2 * BEAT, pan=0.05)
        if b >= 8:
            place(dr, snap(), t0 + 1 * BEAT, gain=0.55, pan=-0.1); place(dr, snap(), t0 + 3 * BEAT, gain=0.55, pan=0.1)
        for s16 in range(16):
            if b >= 4 or s16 % 2 == 1:
                place(dr, shaker(), t0 + s16 * S16, pan=0.35, gain=1.0 if s16 % 4 == 2 else 0.6)

# bell melody (gentle hook) from bar 6, answered higher from bar 12
MEL = [(0, 72, 3), (3, 74, 1), (4, 72, 2), (6, 69, 2), (8, 67, 4), (12, 69, 2), (14, 72, 2),
       (16, 69, 4), (20, 65, 2), (22, 67, 2), (24, 69, 6), (32, 65, 3), (35, 67, 1), (36, 69, 2), (38, 72, 2), (40, 74, 4)]
for b0 in (6, 12):
    for st8, m, ln in MEL:
        when = b0 * BAR + st8 * BEAT / 2
        if when >= 22 and when < 24: continue
        if when >= FINAL: continue
        place(bl, bell(m + (12 if b0 == 12 else 0), ln * BEAT / 2), when, pan=0.25 if b0 == 6 else -0.2)

# final chord, impacts, swells, transitions
place(pn, piano(41, 2.0, 0.9), FINAL, pan=-0.2)
for m in (53, 60, 65, 69, 72, 77): place(pn, piano(m, 2.0, 0.85), FINAL + rng.normal(0.01, 0.006), pan=0.15)
place(bl, bell(77, 2.0), FINAL, gain=1.2)
place(st, strings([53, 57, 60, 65], 1.6), FINAL)
for t0 in (4.0, 24.0, FINAL): place(dr, boom(), t0, gain=0.9 if t0 != FINAL else 1.0)
for t0 in (4.0, 24.0, FINAL): place(fx, swell(1.6), t0 - 1.6)
for c in (8, 10, 12, 14, 16, 18, 20, 22, 26):
    place(fx, air(), c - 0.35, pan=(-0.4 if c % 4 else 0.4))

# sidechain-ish gentle pump on strings from the kicks
duck = np.ones(N)
for b in range(2, 15):
    if b == 11: continue
    for kt in (b * BAR, b * BAR + 2 * BEAT):
        i = int(kt * SR); m = min(N - i, int(0.4 * SR))
        duck[i:i + m] = np.minimum(duck[i:i + m], 1 - 0.3 * np.exp(-np.arange(m) / SR / 0.15))
st *= duck[:, None]

# ---------------- mix ----------------
def ir(dur=2.4, seed=3):
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    x = r.standard_normal((n, 2)) * np.exp(-t / 0.7)[:, None]
    x[: int(0.012 * SR)] = 0  # pre-delay
    return lp(x, 5000)
IR = ir()
send = pn * 0.5 + bl * 0.7 + st * 0.5 + dr * 0.08
wet = np.stack([fftconvolve(send[:, c], IR[:, c])[:N] for c in range(2)], axis=1) * 0.16

pn = hp(pn, 70)
mix = pn * 1.0 + bl * 1.0 + st * 1.0 + lp(bs, 180)[:, None] * 0.7 + dr * 0.85 + fx * 0.9 + wet
mix = hp(mix, 28)
mix *= 0.9 / np.max(np.abs(mix)) * 1.3
mix = np.tanh(mix) / np.tanh(1.3)
mix *= np.clip((TOTAL - tt) / 1.5, 0, 1)[:, None]
mix *= 10 ** (-1.0 / 20) / np.max(np.abs(mix))
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else "music_v2.wav", SR, (mix * 32767).astype(np.int16))
print("ok")
