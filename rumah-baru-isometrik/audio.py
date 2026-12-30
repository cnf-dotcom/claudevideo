"""Muzik + kesan bunyi asli (numpy), disegerakkan dengan CUT dalam scene.py.  python3 audio.py out.wav"""
import numpy as np, sys, wave
SR, D = 48000, 20.0; n = int(SR*D); rng = np.random.default_rng(3)
CUT = [2.2, 5.0, 7.8, 10.6, 13.4, 17.6]
K, K5 = .62, .5     # kelajuan animasi stesen, sama seperti scene.py
mus, fx = np.zeros((n, 2)), np.zeros((n, 2))
def put(bus, x, t, g=1, pan=0):
    i = int(t*SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, n-i)]; a = (pan+1)*np.pi/4
    bus[i:i+len(x)] += g*np.stack([x*np.cos(a), x*np.sin(a)], 1)*1.2
T = lambda d: np.arange(int(SR*d))/SR
f = lambda m: 440*2**((m-69)/12)
def lp(x, fc):       # penapis laluan rendah (FFT)
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(X/(1+(q/fc)**4), len(x))
def bp(x, a, b): return lp(x, b)-lp(x, a)
def pluck(m, d=1.1):  # marimba/piano lembut
    t = T(d); w = 2*np.pi*f(m)*t
    return (np.sin(w)*np.exp(-4.2*t)+.35*np.sin(2*w)*np.exp(-7*t)+.18*np.sin(3.99*w)*np.exp(-16*t))*np.minimum(1, t/.003)*np.minimum(1, (d-t)/.05)
def bell(m, d=2): t = T(d); w = 2*np.pi*f(m)*t; return (np.sin(w)+.5*np.sin(2.76*w)*np.exp(-3*t)+.25*np.sin(5.4*w)*np.exp(-7*t))*np.exp(-2.8*t)*np.minimum(1, t/.002)
def pad(ms, d):
    t = T(d); x = sum(np.sin(2*np.pi*f(m)*c*t+p)+.3*np.sin(4*np.pi*f(m)*c*t+p) for m in ms for c, p in ((1, 0), (1.004, 1), (.996, 2)))
    return x/len(ms)*np.minimum(1, t/.35)*np.minimum(1, (d-t)/.35)
def bass(m, d): t = T(d); return np.tanh(1.6*np.sin(2*np.pi*f(m)*t))*np.exp(-1.7*t)*np.minimum(1, t/.008)*np.minimum(1, (d-t)/.04)
def kick(): t = T(.32); return np.sin(2*np.pi*(50*t+(1-np.exp(-32*t))*2.6))*np.exp(-11*t)
def hat(d=.07): t = T(d); x = rng.normal(size=len(t)); return (x-lp(x, 7000))*np.exp(-55*t)
def whoosh(d=.7): t = T(d); e = np.sin(np.pi*t/d)**2.2; x = rng.normal(size=len(t)); return (bp(x, 250, 900)*(1-t/d)+bp(x, 700, 3200)*(t/d))*e
def thud(fr=95): t = T(.22); return (np.sin(2*np.pi*(fr*t+(1-np.exp(-40*t))*1.2))+.12*lp(rng.normal(size=len(t)), 1800))*np.exp(-20*t)
def pop(m): t = T(.13); return np.sin(2*np.pi*(f(m)*t+18*t*t*20))*np.exp(-30*t)*np.minimum(1, t/.002)
# --- muzik: D | A/C# | Bm | G | A(sus) | D
CH = [(38, [62, 66, 69, 74]), (37, [61, 64, 69, 73]), (35, [62, 66, 71, 74]), (31, [62, 67, 71, 74]), (33, [64, 69, 73, 76]), (38, [62, 66, 69, 74])]
# pembukaan: arpeggio naik, 2.2 s
for i, m in enumerate([50, 57, 62, 66, 69, 74, 69, 74, 78, 81, 78, 86]): put(mus, pluck(m), .1+i*.175, .10+.008*i, -.4+.08*i)
put(mus, pad([50, 57, 62], 2.5), 0, .10)
A_ = [[0, 2, 1, 3, 2, 3, 1, 2], [0, 1, 2, 3, 2, 1, 2, 3]]
def bar(t0, b, c, beats, full):
    d = beats*.7; put(mus, pad([x-12 for x in c[:3]]+[c[0]], d+.3), t0-.1, .13)
    for q in range(0, beats, 2): put(mus, bass(b, 1.35), t0+q*.7, .26); put(mus, bass(b+12, .5), t0+q*.7+1.05, .11)
    for i in range(beats*4):
        j = A_[(i//8) % 2][i % 8]; put(mus, pluck(c[j]+12*(i % 8 in (3, 5))), t0+i*.175, .2 if i % 4 == 0 else .125, .45*(-1)**i)
    for q in range(beats): put(mus, kick(), t0+q*.7, .36)
    for i in range(beats*4): put(mus, hat(), t0+i*.175, (.035 if i % 2 else .02)*full, .3)
    if full > .9:                                    # melodi loceng ringan
        for q, j in ((0, 3), (1.5, 2), (2.5, 3)): put(mus, bell(c[j]+12, 1.0), t0+q*.7, .035, .2)
for k in range(4): bar(CUT[k], *CH[k], 4, [.6, .8, 1, 1][k])
bar(CUT[4], 31, [62, 67, 71, 74], 2, 1); bar(CUT[4]+1.4, 33, [62, 69, 74, 76], 2, 1); bar(CUT[4]+2.8, 33, [61, 69, 73, 76], 2, 1)
E_ = CUT[5]; put(mus, kick(), E_, .5); put(mus, bass(38, 2.2), E_, .28); put(mus, pad([50, 57, 62, 66], 2.4), E_-.1, .15)
for i, m in enumerate([62, 69, 74, 78, 81, 86]): put(mus, pluck(m, 2.2), E_+i*.07, .19, -.4+.16*i)
for i, m in enumerate((74, 81, 86)): put(mus, bell(m, 1.9), E_+.4+i*.12, .07)
# --- kesan
for i in range(9): put(fx, pop(58+i*2), .1+i*.11, .055, -.6+.15*i)
put(fx, whoosh(1.3), CUT[0]-1.35, .11)
for c in CUT[1:5]: put(fx, whoosh(.95), c-.52, .14)
put(fx, whoosh(1.2), 17.3, .12)
t = CUT[0]-.12                                                        # semak & syiling
for i in range(3): put(fx, pop(79+i*3), t+(.24+i*.13)/K, .16, -.3)
for i in range(9): put(fx, bell(96+(i*5) % 7, .25), t+(.3+i*.045)/K, .028, .4)
t = CUT[1]-.12                                                        # rumah & pin
for i in range(3): put(fx, pop(67+i*4), t+(.05+i*.08)/K, .16, -.4+.4*i)
put(fx, thud(140), t+.62/K, .3); put(fx, bell(86, .6), t+.64/K, .06)
t = CUT[2]-.12                                                        # lulus
put(fx, bell(81, .9), t+.92/K, .1); put(fx, bell(88, 1.1), t+.92/K+.11, .11)
t = CUT[3]-.12                                                        # pen
q = T(.67/K); put(fx, bp(rng.normal(size=len(q)), 2200, 6500)*(.35+.65*np.abs(np.sin(2*np.pi*3.4*q)))*np.sin(np.pi*q/q[-1]).clip(0)**.5, t+.18/K, .045, -.2)
put(fx, thud(120), t+.86/K, .42)
t = CUT[4]-.12                                                        # bina rumah & kunci
for i, u in enumerate([-.08, .06, .3]): put(fx, thud(90+i*14), t+(u+.26)/K5, .36, -.2+.2*i)
for i, m in enumerate([86, 90, 93, 98]): put(fx, bell(m, 1.3), t+.92/K5+i*.07, .055, -.3+.2*i)
# --- gema + adunan
ir_t = T(1.3); wet = np.zeros((n, 2)); dry = mus*.95+fx
for ch in range(2):
    ir = lp(rng.normal(size=len(ir_t)), 5000)*np.exp(-5*ir_t); ir /= np.sqrt((ir**2).sum())
    N = n+len(ir); wet[:, ch] = np.fft.irfft(np.fft.rfft(dry[:, ch], N)*np.fft.rfft(ir, N), N)[:n]
x = dry+.2*wet; x = np.tanh(x*.62/np.percentile(np.abs(x), 99.8)); x *= .8/np.abs(x).max()
x[-int(.7*SR):] *= np.linspace(1, 0, int(.7*SR))[:, None]**1.3
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
