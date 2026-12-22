"""Original background music for the ad: upbeat tropical-house, 120 BPM, F major, 32 s.
Every scene change in the video sits on a bar line (one bar = 2 s), with a whoosh on each cut.
Usage: python3 music.py out.wav"""
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 44100
BPM = 120
BEAT = 60 / BPM            # 0.5 s
S16 = BEAT / 4             # 16th note
BAR = BEAT * 4             # 2 s
TOTAL = 32.0
N = int(SR * TOTAL)
rng = np.random.default_rng(7)

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def bus(): return np.zeros((N, 2))
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x, axis=0)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)

def place(b, sig, t, pan=0.0, gain=1.0):
    i = int(round(t * SR))
    if i >= N: return
    sig = sig[: N - i] * gain
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    if sig.ndim == 1:
        b[i:i + len(sig), 0] += sig * l * 1.414
        b[i:i + len(sig), 1] += sig * r * 1.414
    else:
        b[i:i + len(sig)] += sig

def env(n, a=0.005, d=0.2, s=0.0, rel=0.05, hold=None):
    """simple ADSR; hold = seconds before release"""
    t = np.arange(n) / SR
    e = np.minimum(t / a, 1.0) if a > 0 else np.ones(n)
    dec = s + (1 - s) * np.exp(-np.maximum(t - a, 0) / d)
    e = e * dec
    if hold is not None:
        e *= np.clip(1 - (t - hold) / rel, 0, 1)
    return e

def saw(f, n, detune=0.0, phase=0.0):
    t = np.arange(n) / SR
    return 2 * ((t * f * (1 + detune) + phase) % 1.0) - 1

# ---------------- song map ----------------
CHORDS = [  # (pluck voicing, bass root) per bar, 4-bar loop: F - C - Dm - Bb
    ([57, 60, 65, 69], 41),
    ([55, 60, 64, 67], 36),
    ([57, 62, 65, 69], 38),
    ([58, 62, 65, 70], 34),
]
def bar_t(b): return b * BAR
DRUMS = [b for b in range(2, 15) if b != 11]          # kick section bars
FULL = set(DRUMS)
MELODY = [b for b in range(2, 15) if b != 11]
cuts = [4, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26]       # scene changes in the video
FINAL = 30.0                                             # final hit

# ---------------- drums ----------------
def kick():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.28)
    click = lp(rng.standard_normal(n), 4000) * np.exp(-t / 0.004) * 0.3
    return np.tanh(1.6 * (body + click)) * 0.9

def clap():
    n = int(0.35 * SR); t = np.arange(n) / SR
    noise = bp(rng.standard_normal(n), 900, 4500)
    e = np.zeros(n)
    for k, d in enumerate([0, 0.011, 0.022]):
        e += (t >= d) * np.exp(-np.maximum(t - d, 0) / (0.012 if k < 2 else 0.13))
    return noise * e * 0.55

def hat(open_=False):
    n = int((0.25 if open_ else 0.06) * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 7000) * np.exp(-t / (0.08 if open_ else 0.018)) * 0.35

def shaker():
    n = int(0.08 * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 5000, 11000) * np.minimum(t / 0.01, 1) * np.exp(-t / 0.03) * 0.18

def snare():
    n = int(0.2 * SR); t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05) * 0.4
    nz = bp(rng.standard_normal(n), 1500, 9000) * np.exp(-t / 0.07)
    return (tone + nz) * 0.45

def crash(dur=2.5):
    n = int(dur * SR); t = np.arange(n) / SR
    x = hp(rng.standard_normal((n, 2)), 5000) * np.exp(-t / 0.55)[:, None]
    return x * 0.22

drums = bus()
K, C = kick(), clap()
kick_times = []
for b in DRUMS:
    for q in range(4):
        tt = bar_t(b) + q * BEAT
        place(drums, K, tt, gain=0.95); kick_times.append(tt)
        if q in (1, 3): place(drums, C, tt, pan=0.0, gain=0.8)
        place(drums, hat(), tt + BEAT / 2, pan=0.25, gain=0.9)
        for s in (1, 3):
            place(drums, shaker(), tt + s * S16, pan=-0.35, gain=0.8)
    if b % 4 == 1:  # open hat lift at the end of each phrase
        place(drums, hat(True), bar_t(b) + 3.5 * BEAT, pan=0.2, gain=0.8)
# intro: shaker in bar 1, snare build into the drop
for s in range(16):
    place(drums, shaker(), bar_t(1) + s * S16, pan=-0.3, gain=0.5 + 0.5 * s / 16)
def snare_roll(start_bar_t, steps):
    for i, tt in enumerate(steps):
        place(drums, snare(), start_bar_t + tt, gain=0.25 + 0.6 * i / len(steps))
snare_roll(bar_t(1), [BEAT * 2 + k * S16 for k in range(4)] + [BEAT * 3 + k * S16 / 2 for k in range(8)])
snare_roll(bar_t(11), [k * S16 * 2 for k in range(4)] + [BEAT * 2 + k * S16 for k in range(4)] + [BEAT * 3 + k * S16 / 2 for k in range(8)])
for tt in (4.0, 24.0):
    place(drums, crash(), tt, gain=0.75)
place(drums, K, FINAL, gain=1.1); place(drums, crash(3.0), FINAL, gain=1.3); place(drums, C, FINAL, gain=0.6)

# sidechain envelope (pump on every kick)
tt = np.arange(N) / SR
duck = np.ones(N)
for kt in kick_times + [FINAL]:
    i = int(kt * SR); m = min(N - i, int(0.5 * SR))
    duck[i:i + m] = np.minimum(duck[i:i + m], 1 - 0.65 * np.exp(-np.arange(m) / SR / 0.11))

# ---------------- bass (tropical-house offbeat) ----------------
bass = np.zeros(N)
def bass_note(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = mtof(m)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.15 * saw(f, n)
    return x * env(n, 0.004, 0.18, 0.55, 0.03, hold=dur - 0.03) * 0.5
for b in range(2, 15):
    root = CHORDS[b % 4][1]
    if b == 11:   # breakdown: one long note
        place_sig = bass_note(root, BAR * 0.95)
        i = int(bar_t(b) * SR); bass[i:i + len(place_sig)] += place_sig * 0.7
        continue
    for q in range(4):
        for off, ln, oc in ((BEAT / 2, S16 * 1.6, 0), (BEAT * 0.75, S16 * 0.9, 12 if q == 3 else 0)):
            s = bass_note(root + oc, ln)
            i = int((bar_t(b) + q * BEAT + off) * SR); bass[i:i + len(s)] += s
sig = bass_note(CHORDS[3][1], 1.6); i = int(FINAL * SR); bass[i:i + len(sig)] += sig * 0.9
bass = lp(bass, 900) * (0.55 + 0.45 * duck)

# ---------------- plucks + pad ----------------
def pluck_chord(notes, dur, bright):
    n = int(dur * SR); x = np.zeros(n)
    for m in notes:
        f = mtof(m)
        for dt in (-0.006, 0.0, 0.007):
            x += saw(f, n, dt, rng.random())
    x = lp(x, bright, 2)
    return x * env(n, 0.003, 0.13, 0.0) * 0.09

PL_STEPS = [0, 3, 6, 8, 11, 14]
plk_dark, plk_bright = bus(), bus()
for b in range(0, 15):
    notes = CHORDS[b % 4][0]
    for s in PL_STEPS:
        st = bar_t(b) + s * S16
        place(plk_dark, pluck_chord(notes, 0.35, 900), st, pan=0.0)
        place(plk_bright, pluck_chord(notes, 0.35, 3800), st, pan=0.0)
# intro filter sweep: crossfade dark -> bright over bars 0-1, breakdown bar 11 dark again
w = np.clip(tt / 4.0, 0, 1) ** 2
w = np.where((tt > 22) & (tt < 24), 0.25 + 0.75 * ((tt - 22) / 2) ** 2, w)
plucks = (plk_dark * (1 - w)[:, None] + plk_bright * w[:, None])
# final stab
place(plucks, pluck_chord(CHORDS[3][0] + [77], 2.2, 3500) * 1.4, FINAL)
plucks *= duck[:, None]

pad = bus()
for b in range(0, 15):
    notes = [n - 12 for n in CHORDS[b % 4][0]]
    n = int(BAR * SR * 1.05); x = np.zeros((n, 2))
    for m in notes:
        f = mtof(m)
        x[:, 0] += saw(f, n, -0.004, rng.random()) + saw(f, n, 0.003, rng.random())
        x[:, 1] += saw(f, n, 0.005, rng.random()) + saw(f, n, -0.002, rng.random())
    x = lp(x, 1400) * env(n, 0.25, 10, 1.0, 0.12, hold=BAR * 0.98)[:, None] * 0.035
    place(pad, x, bar_t(b))
pad *= (0.35 + 0.65 * duck)[:, None]

# ---------------- marimba-style hook ----------------
HOOK = [(0, 72, 2), (3, 69, 2), (6, 72, 2), (8, 74, 2), (10, 72, 2), (12, 69, 3),
        (16, 67, 2), (19, 64, 2), (22, 67, 2), (24, 69, 2), (26, 67, 4),
        (32, 69, 2), (35, 65, 2), (38, 69, 2), (40, 72, 2), (42, 74, 2), (44, 72, 3),
        (48, 70, 2), (51, 69, 2), (54, 67, 2), (56, 65, 4), (60, 67, 2), (62, 69, 2)]
def mallet(m, dur):
    n = int(max(dur, 0.35) * SR); t = np.arange(n) / SR; f = mtof(m)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.32) + 0.35 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t / 0.05)
    x += 0.12 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.15)
    return x * np.minimum(t / 0.002, 1) * 0.22
lead = bus()
for b in MELODY:
    loop0 = (b // 4) * 4
    for st, m, ln in HOOK:
        if loop0 * 16 + st < b * 16 or loop0 * 16 + st >= (b + 1) * 16: continue
        when = loop0 * BAR + st * S16
        place(lead, mallet(m, ln * S16), when, pan=0.15)
        if b >= 6:  # octave double from bar 6 for lift
            place(lead, mallet(m + 12, ln * S16) * 0.45, when + 0.002, pan=-0.3)
place(lead, mallet(77, 1.5), FINAL, pan=0.1); place(lead, mallet(65, 1.5), FINAL, pan=-0.1)

# ---------------- fx: risers + whooshes ----------------
fx = bus()
def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n); out = np.zeros(n); blk = 2048
    for k in range(0, n, blk):
        p = k / n; f = 400 + 7000 * p ** 2
        out[k:k + blk] = bp(nz[k:k + blk + 0], f * 0.7, min(f * 1.4, 18000), 1)
    return out * (t / dur) ** 2 * 0.35
place(fx, riser(3.9), 0.1, pan=0.0, gain=0.9)
place(fx, riser(1.95), 22.0, pan=0.0, gain=1.0)
def whoosh(dur=0.45):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n); out = np.zeros(n); blk = 1024
    for k in range(0, n, blk):
        p = k / n; f = 800 + 5000 * np.sin(np.pi * p)
        out[k:k + blk] = bp(nz[k:k + blk], f * 0.6, f * 1.6, 1)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return out * e * 0.3
for i, c in enumerate(cuts):
    if c in (4, 24): continue  # those get crash + drop
    w_ = whoosh(); pan = -0.5 + (i % 2)
    place(fx, w_, c - 0.32, pan=pan, gain=0.65)
# reverse swell before final hit
sw = riser(1.0)[::-1][::-1]
place(fx, sw, FINAL - 1.0, gain=0.6)

# ---------------- reverb + mix ----------------
def ir(dur=1.6, seed=1):
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    x = r.standard_normal((n, 2)) * np.exp(-t / 0.45)[:, None]
    return lp(x, 6000)
IR = ir()
send = plucks * 0.35 + lead * 0.45 + pad * 0.3 + drums * 0.06
wet = np.stack([fftconvolve(send[:, c], IR[:, c])[:N] for c in range(2)], axis=1) * 0.25

mix = drums * 0.95 + bass[:, None] * 0.85 + plucks * 1.0 + pad * 1.0 + lead * 0.9 + fx * 0.8 + wet
mix = hp(mix, 30)
# gentle master: glue + soft clip, fade the tail
mix *= 0.9 / np.max(np.abs(mix)) * 1.6
mix = np.tanh(mix) / np.tanh(1.6)
fade = np.clip((TOTAL - tt) / 1.6, 0, 1)
mix *= fade[:, None]
mix *= 10 ** (-1.0 / 20) / np.max(np.abs(mix))
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else "music.wav", SR, (mix * 32767).astype(np.int16))
print("ok", TOTAL, "s")
