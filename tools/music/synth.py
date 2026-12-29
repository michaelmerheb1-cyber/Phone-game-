"""Instruments and mixing tools for the Hordehall music. Everything is made from maths: no samples.
Rerun everything with: python3 tools/music/render.py   (see that file)."""
import functools, zlib
import numpy as np
from numba import njit
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 44100
BEATS = 64
STEP = SR * 60 / 120 / 4          # one 16th at 120 BPM = 5512.5 samples
BAR = int(STEP * 16)              # 88200
N = BAR * 16                      # 32.000 s
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(s):
    n = NAMES[s[0]]; i = 1
    while s[i] in "#b": n += 1 if s[i] == "#" else -1; i += 1
    return n + 12 * (int(s[i:]) + 1)
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def db(x): return 10 ** (x / 20)
def rs(*k): return np.random.default_rng(zlib.crc32(repr(k).encode()))
def T(s, sr=SR): return np.arange(int(s * sr)) / sr


# ---------------------------------------------------------------- oscillators
@njit(fastmath=True, cache=True)
def _add(ph, A, hop, c, s):
    n = len(ph); K = A.shape[1]; out = np.empty(n)
    for i in range(n):
        f = i // hop; u = (i - f * hop) / hop
        zr = np.cos(ph[i]); zi = np.sin(ph[i]); r = 1.0; m = 0.0; acc = 0.0
        for k in range(K):
            r, m = r * zr - m * zi, r * zi + m * zr
            a = A[f, k]; a += (A[f + 1, k] - a) * u
            acc += a * (m * c[k] + r * s[k])
        out[i] = acc
    return out


def additive(f0, amp, bw=9000., hop=128, seed=0, spread=0.0, sr=SR):
    """f0: Hz per sample. amp(freqs[F,K], frame_time[F]) -> harmonic levels. No aliasing by construction."""
    n = len(f0); K = max(1, int(min(bw, sr * .45) / f0.max()))
    F = n // hop + 2
    ff = f0[np.minimum(np.arange(F) * hop, n - 1)]
    k = np.arange(1, K + 1)
    A = amp(ff[:, None] * k[None, :], (np.arange(F) * hop / sr)[:, None]) / k[None, :]
    r = rs("ph", seed); p = r.uniform(-np.pi, np.pi, K) * spread; p[0] = 0
    ph = 2 * np.pi * np.cumsum(f0) / sr + r.uniform(0, 6.28) * (spread > 0)
    return _add(ph, A.astype(np.float64), hop, np.cos(p), np.sin(p))


def lp(f, fc, order=2, res=0.0):
    x = f / fc
    y = 1 / np.sqrt(1 + x ** (2 * order))
    return y * (1 + res * np.exp(-((np.log2(np.maximum(x, 1e-6))) / .35) ** 2)) if res else y
def bump(f, fc, g, octv=.5): return 1 + (db(g) - 1) * np.exp(-(np.log2(np.maximum(f, 1.) / fc) / octv) ** 2)
def adsr(t, dur, a, d, s, r):
    e = np.minimum(t / a, 1.0) ** .8 if a > 0 else np.ones_like(t)
    e = e * (s + (1 - s) * np.exp(-np.maximum(0, t - a) / d))
    return e * np.where(t > dur, np.exp(-np.maximum(0, t - dur) / r), 1.0)
def fade(x, n=200):
    n = min(n, len(x)); x[-n:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, n)); return x
def drift(r, n, amount, rate=4.0, sr=SR):
    m = int(n / sr * rate) + 4
    return np.interp(np.arange(n) / sr * rate, np.arange(m), r.normal(0, amount, m))


# ---------------------------------------------------------------- filters (one shot)
def bp(x, lo, hi, order=2, sr=SR): return signal.sosfilt(signal.butter(order, [lo, min(hi, sr * .49)], "band", fs=sr, output="sos"), x)
def lowp(x, f, order=2, sr=SR): return signal.sosfilt(signal.butter(order, f, "low", fs=sr, output="sos"), x)
def highp(x, f, order=2, sr=SR): return signal.sosfilt(signal.butter(order, f, "high", fs=sr, output="sos"), x)
def modal(fr, am, de, dur, seed=0, sr=SR):
    t = T(dur, sr); r = rs("mod", seed); y = np.zeros(len(t))
    for f, a, d in zip(fr, am, de):
        if f < sr * .47: y += a * np.sin(2 * np.pi * f * t + r.uniform(0, .5)) * np.exp(-t / d)
    return fade(y)
def norm(x, p=1.0): return x * (p / max(1e-9, np.abs(x).max()))


# ---------------------------------------------------------------- drums
@functools.lru_cache(None)
def kick(f1=55., f0=190., dur=.36, dec=.12, drive=2.4, click=.5, v=0):
    t = T(dur); r = rs("kick", v)
    f = f1 + (f0 - f1) * np.exp(-t / .020) + 700 * np.exp(-t / .0022)
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.where(t < .045, 1, np.exp(-(t - .045) / dec))
    knock = np.sin(2 * np.pi * np.cumsum(210 + 700 * np.exp(-t / .007)) / SR) * np.exp(-t / .018)
    x = np.tanh(drive * (np.sin(ph) * e + .35 * knock))
    x = x * .85 + .15 * highp(np.tanh(6 * np.sin(ph) * e), 110)       # upper harmonics a phone can play
    x += click * bp(r.normal(0, 1, len(t)), 1800, 7500) * np.exp(-t / .0028) * .8
    x[:16] *= np.linspace(0, 1, 16)
    return norm(fade(x, 1500))

@functools.lru_cache(None)
def frame(kind="dum", v=0, f=98.):
    """hand frame drum: dum = middle, tek = rim, ka = quieter rim"""
    r = rs("frame", kind, v); f = f * r.uniform(.985, 1.015)
    if kind == "dum":
        t = T(.5); g = 1 + .25 * np.exp(-t / .025); y = np.zeros(len(t))
        for m, a, d in ((1, 1, .16), (1.59, .55, .10), (2.14, .4, .07), (2.65, .3, .06), (3.6, .22, .04), (5.1, .12, .025)):
            y += a * np.sin(2 * np.pi * np.cumsum(f * m * g) / SR) * np.exp(-t / d)
        y += .5 * bp(r.normal(0, 1, len(t)), 200, 1600) * np.exp(-t / .010)
    else:
        t = T(.22); y = np.zeros(len(t)); hi = 1 if kind == "tek" else .82
        for m, a, d in ((3.2, .6, .03), (4.7, .8, .035), (6.4, .6, .03), (8.9, .5, .022), (12.3, .35, .016), (17.1, .2, .01)):
            y += a * np.sin(2 * np.pi * f * m * hi * r.uniform(.98, 1.02) * t) * np.exp(-t / d)
        y += 1.4 * bp(r.normal(0, 1, len(t)), 900 * hi, 6500 * hi) * np.exp(-t / (.007 if kind == "tek" else .011))
    return norm(fade(np.tanh(1.3 * y)))

@functools.lru_cache(None)
def stomp(v=0, feet=16, spread=.007, deep=1.0, sr=SR):
    """many boots landing on stone"""
    r = rs("stomp", v, feet); n = int(.5 * sr); y = np.zeros(n)
    off = np.sort(np.abs(r.normal(0, spread, feet))); off -= off[0]
    for o in off:
        t = T(.22, sr); f = r.uniform(62, 105); a = r.uniform(.5, 1)
        s = deep * np.sin(2 * np.pi * np.cumsum(f * (1 + 1.2 * np.exp(-t / .012))) / sr) * np.exp(-t / r.uniform(.03, .055))
        s += .9 * bp(r.normal(0, 1, len(t)), r.uniform(160, 300), r.uniform(700, 1500), sr=sr) * np.exp(-t / r.uniform(.012, .026)) * 1.6
        s += .25 * bp(r.normal(0, 1, len(t)), 1800, 5000, sr=sr) * np.exp(-t / .006)
        s += .10 * bp(r.normal(0, 1, len(t)), 2500, 7000, sr=sr) * np.exp(-t / .05)         # grit
        i = int(o * sr); y[i:i + len(t)] += a * s
    return norm(fade(np.tanh(1.2 * y / np.abs(y).max() * 1.5)))

@functools.lru_cache(None)
def clap(v=0, hands=10, spread=.008):
    r = rs("clap", v, hands); y = np.zeros(int(.35 * SR))
    off = np.abs(r.normal(0, spread, hands)); off -= off.min()
    for o in off:
        t = T(.12); fc = r.uniform(900, 1900)
        s = bp(r.normal(0, 1, len(t)), fc * .75, fc * 1.5) * np.exp(-t / r.uniform(.006, .013)) * 2.2
        s += bp(r.normal(0, 1, len(t)), 2500, 9000) * np.exp(-t / .004) * .8
        i = int(o * SR); y[i:i + len(t)] += s * r.uniform(.5, 1)
    t = T(.35); y += .25 * bp(r.normal(0, 1, len(t)), 700, 3500) * np.exp(-t / .07) * np.abs(y).max()
    return norm(fade(np.tanh(1.6 * norm(y))))

@functools.lru_cache(None)
def hat(v=0, dec=.022, open_=False):
    r = rs("hat", v, dec); t = T(.35 if open_ else .12); y = highp(r.normal(0, 1, len(t)), 6500)
    for f in (3170, 4231, 5387, 6011, 7993, 9127): y += .35 * np.sign(np.sin(2 * np.pi * f * r.uniform(.99, 1.01) * t))
    return norm(fade(highp(y, 5500) * np.exp(-t / (.09 if open_ else dec))))

@functools.lru_cache(None)
def shaker(v=0):
    r = rs("shk", v); t = T(.11); e = np.sin(np.pi * np.minimum(1, t / .075)) ** 2 + .35 * np.exp(-((t - .05) / .006) ** 2)
    return norm(fade(bp(r.normal(0, 1, len(t)), 3500, 11000) * e))

@functools.lru_cache(None)
def bone(v=0, f=1450.):
    r = rs("bone", v); q = np.array([1, 1.47, 2.09, 2.71, 3.6]) * f * r.uniform(.97, 1.03)
    y = modal(q, [1, .7, .6, .35, .2], np.array([.018, .012, .010, .007, .005]), .12, v)
    y += bp(r.normal(0, 1, len(y)), 1500, 8000) * np.exp(-np.arange(len(y)) / SR / .0018) * .8
    return norm(y)

@functools.lru_cache(None)
def chain(v=0, links=16, dur=.22, sr=SR):
    r = rs("chain", v, links); y = np.zeros(int((dur + .25) * sr))
    for i in range(links):
        f = r.uniform(2300, 5200); q = f * np.array([1, 1.41, 1.93, 2.66]); q = q[q < sr * .45]
        s = modal(q, [1, .8, .6, .4][:len(q)], np.array([.03, .025, .018, .012])[:len(q)] * r.uniform(.5, 1.6), .16, (v, i), sr)
        at = int(sr * dur * r.beta(1.3, 2.2)); y[at:at + len(s)] += s * r.uniform(.25, 1)
    return norm(fade(y))

@functools.lru_cache(None)
def anvil(v=0, f=1180., dec=.35, dur=1.1):
    r = rs("anvil", v); m = np.array([.52, 1, 1.51, 2.03, 2.74, 3.37, 4.21, 5.13, 6.4]) * f
    m = np.concatenate([m, m * 1.004]); a = np.tile([.35, 1, .8, .7, .7, .5, .45, .3, .2], 2)
    y = modal(m, a, dec * (f / m) ** .45, dur, ("anv", v))
    t = np.arange(len(y)) / SR
    y += 1.6 * bp(r.normal(0, 1, len(y)), 1500, 9000) * np.exp(-t / .003) + 1.2 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / .03)
    return norm(np.tanh(1.5 * norm(y)))

@functools.lru_cache(None)
def giant(v=0, f=52., dur=1.6):
    """a drum as big as a door"""
    r = rs("giant", v); t = T(dur); g = 1 + .7 * np.exp(-t / .03); y = np.zeros(len(t))
    for m, a, d in ((1, 1, .42), (1.59, .6, .25), (2.14, .45, .2), (2.65, .4, .14), (3.16, .3, .11), (4.15, .25, .08), (6.1, .15, .05)):
        y += a * np.sin(2 * np.pi * np.cumsum(f * m * g) / SR) * np.exp(-t / d)
    y += 1.3 * bp(r.normal(0, 1, len(t)), 90, 900) * np.exp(-t / .03) + .5 * bp(r.normal(0, 1, len(t)), 1200, 5000) * np.exp(-t / .006)
    return norm(fade(np.tanh(1.8 * y / 1.5), 4000))

@functools.lru_cache(None)
def snare(v=0, f=185., crack=1.0, dec=.075):
    r = rs("snare", v); t = T(.35)
    y = (np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-t / .008))) / SR) + .6 * np.sin(2 * np.pi * f * 1.72 * t)) * np.exp(-t / .05)
    y += crack * bp(r.normal(0, 1, len(t)), 1200, 9500) * np.exp(-t / dec) * 1.1 + bp(r.normal(0, 1, len(t)), 2500, 6000) * np.exp(-t / .006)
    return norm(fade(np.tanh(1.7 * y)))

@functools.lru_cache(None)
def tom(f=110., v=0):
    r = rs("tom", v, f); t = T(.6); y = np.zeros(len(t)); g = 1 + .5 * np.exp(-t / .03)
    for m, a, d in ((1, 1, .16), (1.59, .5, .1), (2.3, .35, .07), (3.4, .2, .04)):
        y += a * np.sin(2 * np.pi * np.cumsum(f * m * g) / SR) * np.exp(-t / d)
    return norm(fade(np.tanh(1.5 * (y + .7 * bp(r.normal(0, 1, len(t)), 300, 3500) * np.exp(-t / .012)))))

@functools.lru_cache(None)
def crash(v=0, dur=2.6, dec=.7):
    r = rs("crash", v); t = T(dur); y = highp(r.normal(0, 1, len(t)), 3500) * np.exp(-t / dec)
    fr = r.uniform(900, 9000, 60); y += .09 * modal(fr, r.uniform(.3, 1, 60), dec * (1500 / fr) ** .4, dur, v) * 3
    return norm(fade(y * np.minimum(1, t / .002), 8000))


# ---------------------------------------------------------------- made for a phone: each hit carries its rhythm above 200 Hz
@functools.lru_cache(None)
def thump(v=0, body=225., knock=1650., sub=.55, dur=.30, dec=.055):
    """kick: a little deep sine for headphones, a body one and two octaves up, and a wooden knock at 1 to 3 kHz"""
    t = T(dur); r = rs("thump", v); sw_ = lambda a, b, d: np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-t / d)) / SR)
    x = sub * sw_(240, 57, .018) * np.exp(-t / .10) + .95 * np.tanh(1.8 * sw_(620, body, .016)) * np.exp(-t / dec)
    x += .75 * modal([knock, knock * 1.42, knock * 1.93], [1, .6, .4], [.009, .007, .005], dur, ("th", v)) + .85 * bp(r.normal(0, 1, len(t)), 1100, 3600) * np.exp(-t / .0045)
    x[:12] *= np.linspace(0, 1, 12); return norm(fade(np.tanh(1.5 * x), 1200))

@functools.lru_cache(None)
def boots(v=0, feet=14, spread=.006, sub=.3):
    """the crowd's clogs: wood on stone, so the step is heard on a small speaker"""
    r = rs("boots", v, feet); y = np.zeros(int(.34 * SR)); off = np.sort(np.abs(r.normal(0, spread, feet))); off -= off[0]
    for i, o in enumerate(off):
        t = T(.2); f = r.uniform(215, 330); k = r.uniform(950, 2300)
        s = np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t / .008))) / SR) * np.exp(-t / r.uniform(.022, .045)) + sub * np.sin(2 * np.pi * 88 * t) * np.exp(-t / .05)
        s += .8 * modal([k, k * 1.6], [1, .5], [.010, .006], .2, (v, i)) + 1.5 * bp(r.normal(0, 1, len(t)), 900, 4200) * np.exp(-t / r.uniform(.004, .010)); i = int(o * SR); y[i:i + len(t)] += s * r.uniform(.5, 1)
    return norm(fade(np.tanh(2.0 * norm(y))))

@functools.lru_cache(None)
def tamb(v=0, dec=.045):
    r = rs("tamb", v, dec); y = np.zeros(int(.22 * SR))
    for i in range(7):
        f = r.uniform(4200, 9500); s = modal([f, f * 1.31, f * 1.7], [1, .7, .5], [dec, dec * .7, dec * .5], .18, (v, i)); o = int(abs(r.normal(0, .005)) * SR); y[o:o + len(s)] += s
    t = T(.22); y += 1.2 * bp(r.normal(0, 1, len(t)), 3500, 12000) * np.exp(-t / .010); return norm(fade(y))

@functools.lru_cache(4096)
def bronze(m, dur=.9, vel=.8, v=0, crack=.30, tau=.42):
    """THE LEAD: a hand bell of cracked bronze. Minor third overtone, two halves a little apart in pitch, a rattle in the crack"""
    f = hz(m); t = T(dur); r = rs("bronze", m, v); y = np.zeros(len(t)); k = (900 / f) ** .3
    for q, a, d in ((.5, .16, 1.), (1, 1., 1.), (1.19, .24, .55), (1.5, .14, .4), (2, .85, .62), (2.52, .22, .3), (3.01, .5, .34), (4.1, .42, .2), (5.4, .30 * vel, .12), (6.8, .22 * vel, .08), (8.3, .14 * vel, .05)):
        if f * q > 15000: continue
        w = 1.1 + 1.3 * q * r.uniform(.8, 1.2); y += a * np.exp(-t / (tau * d * k)) * (np.sin(2 * np.pi * (f * q - w) * t) + .75 * np.sin(2 * np.pi * (f * q + w) * t + .5))
    g = np.maximum(0, np.sin(2 * np.pi * f * .25 * t)) ** 8; y = norm(y) + crack * vel * bp(r.normal(0, 1, len(t)), 1800, 6500) * g * np.exp(-t / .045) + .35 * vel * bp(r.normal(0, 1, len(t)), 1500, 7000) * np.exp(-t / .003)
    y[:20] *= np.linspace(0, 1, 20); return norm(fade(np.tanh(1.25 * y), 2500)) * vel

@functools.lru_cache(4096)
def growl(m, dur, vel=.8, v=0, sub=.35, open_=1.0):
    """bass you can follow on a phone: the ear builds the low note from overtones at 250 to 900 Hz, and each note opens with a "wow" """
    n = int((dur + .08) * SR); t = np.arange(n) / SR; f = np.full(n, hz(m)) * 2 ** (-.5 / 12 * np.exp(-t / .012)); y = np.zeros(n)
    def amp(fr, tt):
        c = 380 + 620 * open_ * vel * np.exp(-tt / .09); return adsr(tt, dur, .003, .12, .55, .025) * lp(fr, 500 + 1500 * open_ * vel * np.exp(-tt / .06), 1.6) * bump(fr, c, 13, .45) * (1 / (1 + (170 / fr) ** 2) + .15)
    for c in (-6, 6): y += additive(f * 2 ** (c / 1200), amp, 6000, seed=(m, c, v), spread=.15)
    y = np.tanh(2.0 * norm(y)) + sub * np.sin(2 * np.pi * np.cumsum(f) / SR) * adsr(t, dur, .004, .15, .6, .03)
    y += .30 * bp(rs("gr", m, v).normal(0, 1, n), 900, 3500) * np.exp(-t / .004); return norm(fade(y, 250)) * vel


@functools.lru_cache(4096)
def snarl(m, dur, vel=.8, v=0, rasp=.30):
    """the gritty lead of part B: a squeezed reed horn, overdriven, with a rattle an octave down. Loud from 400 to 2000 Hz and tame above, where the shots live"""
    n = int((dur + .10) * SR); t = np.arange(n) / SR; r = rs("snarl", m, dur, v); y = np.zeros(n)
    for c, o, g in ((-9, 0, 1), (8, 0, 1), (0, -12, .45)):
        f = _track(m + o, n, r, scoop=90, scoop_t=.014, vib=18, vib_hz=5.8, vib_at=.12, wob=2, cents=c)
        y += g * norm(additive(f, lambda fr, tt: adsr(tt, dur, .006, .10, .75, .022) * lp(fr, 900 + 2600 * vel * np.exp(-tt / .10), 1.5, .4) * (fr / (fr + 120.)), 7000, seed=(m, c, o, v), spread=.2))
    y = norm(y) * (1 - rasp * (.5 + .5 * np.sign(np.sin(np.pi * np.cumsum(_track(m, n, r, wob=0)) / SR))) * np.minimum(1, t / .03))
    y = np.tanh(3.2 * y + .25) - np.tanh(.25); y = highp(y, 180) + .9 * bp(y, 800, 1500) + .5 * bp(y, 1700, 2300); y = lowp(y, 3600, 2)
    y += .25 * np.abs(y).max() * bp(r.normal(0, 1, n), 900, 3000) * np.exp(-t / .005); return norm(fade(y, 300)) * vel


# ---------------------------------------------------------------- plucks and bells
@njit(fastmath=True, cache=True)
def _ks(exc, n, delay, g, bright):
    L = int(delay - .5); fr = delay - .5 - L; a = (1 - fr) / (1 + fr)
    buf = np.zeros(L); out = np.empty(n); p = 0; l1 = 0.0; ax = 0.0; ay = 0.0; m = len(exc)
    for i in range(n):
        x = buf[p]; out[i] = x
        l = (1 + bright) * .5 * x + (1 - bright) * .5 * l1; l1 = x       # loss: 2-tap average
        y = a * l + ax - a * ay; ax = l; ay = y                           # fractional tuning
        buf[p] = g * y + (exc[i] if i < m else 0.0)
        p += 1
        if p == L: p = 0
    return out

@functools.lru_cache(None)
def dulcimer(m, dur=1.6, vel=.8, v=0, t60=1.7, strings=3, soft=0.0):
    """hammered strings: three strings per note, a hair out of tune, struck near one end"""
    f = hz(m); y = np.zeros(int(dur * SR)); r = rs("dul", m, v)
    for s in range(strings):
        c = (s - (strings - 1) / 2) * 3.2 + r.normal(0, .5); q = f * 2 ** (c / 1200); D = SR / q
        E = int(D) + 1; ex = lowp(r.uniform(-1, 1, E * 2)[E:], (2600 + 5200 * vel) * (1 - .6 * soft), 1)
        k = max(1, int(D * .13)); ex = np.concatenate([ex, np.zeros(k)]) - np.concatenate([np.zeros(k), ex]) * .85
        y += _ks(ex, len(y), D + .31, 10 ** (-3 / (t60 * (330 / f) ** .35 * q)), .62)
    t = np.arange(len(y)) / SR
    y = norm(y) + .22 * vel * bp(r.normal(0, 1, len(y)), 900, 4500) * np.exp(-t / .004) + .07 * np.sin(2 * np.pi * 146.8 * t) * np.exp(-t / .02)
    y += .35 * bp(y, 280, 620) + .10 * bp(y, 1500, 3200)
    return norm(fade(highp(y, 90), 4000)) * vel

@functools.lru_cache(None)
def musicbox(m, dur=1.8, vel=.8, v=0):
    f = hz(m); r = rs("mb", m, v); d = .42 * (700 / f) ** .4
    fr = np.array([1, 1.0023, 2.0, 3.01, 5.42, 6.27, 9.1]) * f * 2 ** (r.normal(0, 3) / 1200)
    y = modal(fr, [1, .55, .16, .10, .22 * vel, .3 * vel, .1 * vel], np.array([d, d * .8, d * .4, .2, .05, .06, .02]), dur, (m, v))
    t = np.arange(len(y)) / SR
    y += .12 * vel * bp(r.normal(0, 1, len(y)), 2500, 8000) * np.exp(-t / .002)
    y[:40] *= np.linspace(0, 1, 40)
    return norm(fade(y, 3000)) * vel

BELL = ((.5, .55, 1.0), (1, .9, .62), (1.183, .85, .55), (1.506, .4, .36), (2, 1., .42), (2.514, .45, .25), (2.662, .4, .24),
        (3.011, .5, .2), (4.166, .4, .13), (5.433, .3, .085), (6.796, .22, .06), (8.215, .15, .04), (10.1, .1, .025))
@functools.lru_cache(None)
def bell(f, dur=5., tau=1.6, split=1.6, crack=.25, bright=1.0, vel=1.0, v=0, strike=1.0, sr=SR):
    """church bell partials, each one doubled a little off (the split beats), plus the buzz of the crack"""
    t = T(dur, sr); r = rs("bell", v); y = np.zeros(len(t))
    for i, (q, a, d) in enumerate(BELL):
        fq = f * q
        if fq > sr * .46: continue
        a = a * bright ** max(0, i - 2) ; e = np.exp(-t / (tau * d)); w = split * (1 + .35 * r.normal()) * (.6 + .2 * q)
        y += a * e * (np.sin(2 * np.pi * (fq - w / 2) * t) + .8 * np.sin(2 * np.pi * (fq + w / 2) * t + .7)) / 1.8
    if crack:
        b = np.maximum(0, np.sin(2 * np.pi * f * .5 * t)) ** 12 * np.exp(-t / (tau * .16))
        y += crack * 3.0 * bp(r.normal(0, 1, len(t)), 1300, 6000, sr=sr) * b
    y += strike * (.7 * bp(r.normal(0, 1, len(t)), 700, 7000, sr=sr) * np.exp(-t / .0035) + .5 * np.sin(2 * np.pi * f * 1.31 * t) * np.exp(-t / .03))
    y[:24] *= np.linspace(0, 1, 24)
    return norm(fade(y, int(.15 * len(t)))) * vel

@functools.lru_cache(None)
def tubular(m, dur=3.0, vel=.8, v=0):
    f = hz(m); q = np.array([.5, .5015, 1, 1.0012, 1.50, 2.0, 2.74, 3.41, 4.4, 5.9]) * f
    y = modal(q, [.2, .15, 1, .7, .6, .7, .45, .3, .2, .12], np.array([1.2, 1.2, 1.1, 1., .7, .6, .4, .28, .18, .1]), dur, (m, v))
    r = rs("tub", m, v); t = np.arange(len(y)) / SR
    y += .5 * bp(r.normal(0, 1, len(y)), 1800, 7000) * np.exp(-t / .003); y[:24] *= np.linspace(0, 1, 24)
    return norm(fade(y, 9000)) * vel

@functools.lru_cache(None)
def felt(m, dur=3.0, vel=.6, v=0):
    """upright piano with felt on the hammers"""
    f = hz(m); r = rs("felt", m, v); y = np.zeros(int(dur * SR)); B = 3.5e-4 * (f / 260) ** 1.2; tau = 1.5 * (260 / f) ** .55
    for c in (-1.1, .9):
        fr = []; am = []; de = []
        for k in range(1, 22):
            q = f * 2 ** (c / 1200) * k * np.sqrt(1 + B * k * k)
            if q > 7000: break
            fr.append(q); am.append(np.abs(np.sin(np.pi * k * .12)) / k ** .7 * np.exp(-q / (900 + 1400 * vel))); de.append(tau / (1 + .32 * k))
        y += modal(fr, am, de, dur, (m, c, v))
    t = np.arange(len(y)) / SR; y = norm(y)
    y += .10 * lowp(r.normal(0, 1, len(y)), 500) * np.exp(-t / .03) * 3 + .02 * bp(r.normal(0, 1, len(y)), 1200, 4000) * np.exp(-t / .012)
    y *= np.minimum(1, t / .004)
    return norm(fade(y, 6000)) * vel


# ---------------------------------------------------------------- held notes
def _track(m, n, r, scoop=0., scoop_t=.03, vib=0., vib_hz=5.4, vib_at=.18, wob=3.0, cents=0., glide=None, sr=SR):
    t = np.arange(n) / sr; c = cents + drift(r, n, wob, 5., sr) - scoop * np.exp(-t / scoop_t)
    if vib: c = c + vib * np.sin(2 * np.pi * vib_hz * t + r.uniform(0, 6)) * np.clip((t - vib_at) / .15, 0, 1)
    if glide is not None: c = c + glide(t)
    return hz(m) * 2 ** (c / 1200)

@functools.lru_cache(4096)
def brass(m, dur, vel=.8, mute=False, players=2, bright=1.0, v=0, growl=0.0, rel=.05, vib=14.):
    n = int((dur + .28) * SR); y = np.zeros(n + 900)
    for p in range(players):
        r = rs("brass", m, dur, v, p); f = _track(m, n, r, scoop=r.uniform(35, 80), scoop_t=.022, vib=vib, vib_hz=r.uniform(5., 5.8), cents=(p - (players - 1) / 2) * 9)
        fc0 = 500 + 1.3 * hz(m); top = (1500 + 3800 * vel) * bright
        def amp(fr, t):
            e = adsr(t, dur, .018, .09, .72, rel)
            fc = fc0 + (top - fc0) * np.clip(e, 0, 1) ** 1.6
            a = e * lp(fr, fc, 1.6, .5) * (fr / (fr + 60.))
            if mute: a = a * bump(fr, 1500, 11, .45) * bump(fr, 3100, 8, .35) * (1 / (1 + (420 / fr) ** 2) + .12)
            else: a = a * bump(fr, 1200, 4, .6) * bump(fr, 420, 2, .6)
            return a
        s = additive(f, amp, 9000, seed=(m, p), spread=.35)
        if growl: s = s * (1 - growl * .5 * (1 + np.sin(2 * np.pi * hz(m) / 2 * np.arange(n) / SR)))
        t = np.arange(n) / SR; s = s + .10 * np.abs(s).max() * bp(r.normal(0, 1, n), 1000, 5000) * np.exp(-t / .012)
        o = int(r.uniform(0, 1) * 500) if p else 0; y[o:o + n] += s
    y = norm(fade(y, 600)); y = np.tanh(1.4 * y) / np.tanh(1.4)
    return y * vel

@functools.lru_cache(4096)
def tuba(m, dur, vel=.8, v=0, bright=1.0):
    n = int((dur + .25) * SR); r = rs("tuba", m, dur, v); f = _track(m, n, r, scoop=60, scoop_t=.018, wob=2)
    def amp(fr, t):
        e = adsr(t, dur, .012, .12, .62, .045); fc = 170 + (420 + 1100 * vel) * bright * np.clip(e, 0, 1) ** 1.4
        return e * lp(fr, fc, 1.3, .6) * bump(fr, 330, 4, .7) * bump(fr, 750, 5, .5)
    y = additive(f, amp, 5000, seed=m, spread=.2); t = np.arange(n) / SR
    y = norm(y) + .12 * bp(r.normal(0, 1, n), 300, 2200) * np.exp(-t / .012)
    return norm(fade(np.tanh(1.7 * y), 500)) * vel

@functools.lru_cache(4096)
def synbass(m, dur, vel=.8, v=0, drive=1.0, top=1400., sub=.6):
    n = int((dur + .10) * SR); t = np.arange(n) / SR; f = np.full(n, hz(m)); y = np.zeros(n)
    amp = lambda fr, t: adsr(t, dur, .003, .10, .55, .03) * lp(fr, 130 + top * vel * np.exp(-t / .07), 1.8, .8)
    for c in (-7, 6): y += additive(f * 2 ** (c / 1200), amp, 7000, seed=(m, c), spread=.1)
    y = norm(y) + sub * np.sin(2 * np.pi * f * t) * adsr(t, dur, .003, .15, .6, .03)
    y = np.tanh(2.0 * drive * norm(y))
    return norm(fade(y, 300)) * vel

@functools.lru_cache(4096)
def reeds(chord, dur=.09, vel=.8, v=0, top=3600.):
    """accordion push: three reeds per note, musette tuned"""
    n = int((dur + .08) * SR); y = np.zeros(n)
    for m in chord:
        for i, c in enumerate((-9, 0, 11)):
            r = rs("reed", m, i, v); f = _track(m, n, r, wob=1.5, cents=c, scoop=20, scoop_t=.012)
            amp = lambda fr, t: adsr(t, dur, .010, .2, .8, .018) * lp(fr, top, 1.5) * (1 - .45 * np.cos(np.pi * np.round(fr / fr[:, :1])))
            y += additive(f, amp, 7500, seed=(m, i, v), spread=1.0)
    t = np.arange(n) / SR
    return norm(fade(y + .03 * np.abs(y).max() * bp(rs("rk", v).normal(0, 1, n), 1500, 5000) * np.exp(-t / .006), 200)) * vel

@functools.lru_cache(4096)
def strings(m, dur, vel=.8, v=0, players=4, short=False, dark=1.0, vib=16., att=None):
    a = att or (.012 if short else .07); rel = .05 if short else .16; n = int((dur + rel * 4) * SR); y = np.zeros(n + 1400)
    for p in range(players):
        r = rs("str", m, dur, v, p); f = _track(m, n, r, scoop=0 if short else 25, scoop_t=.05, vib=vib, vib_hz=r.uniform(5, 6.2), vib_at=.05 if not short else .2, wob=4, cents=r.normal(0, 7))
        amp = lambda fr, t: adsr(t, dur, a, .06 if short else .5, .35 if short else .85, rel) * lp(fr, (2600 + 2800 * vel) * dark, 1.2) * bump(fr, 480, 3, .4) * bump(fr, 2700, 5, .5) * (1 / (1 + (200 / fr) ** 2) + .1)
        s = additive(f, amp, 9500, seed=(m, p, v), spread=1.0); t = np.arange(n) / SR
        s = s + np.abs(s).max() * bp(r.normal(0, 1, n), 2200, 7000) * (.10 * np.exp(-t / .02) + .015 * (t < dur))
        o = int(r.uniform(0, 300 if short else 1200)); y[o:o + n] += s
    return norm(fade(y, 400)) * vel

VOW = {"a": ((600, 0, 90), (1040, -5, 110), (2250, -11, 180), (2650, -11, 200), (3200, -20, 220)),
       "o": ((410, 0, 80), (760, -7, 110), (2350, -19, 180), (2650, -18, 200), (3000, -28, 220)),
       "u": ((340, 0, 80), (620, -14, 110), (2300, -28, 200), (2700, -26, 200), (3000, -32, 220)),
       "e": ((480, 0, 90), (1750, -7, 140), (2450, -9, 170), (2900, -13, 200), (3400, -18, 220)),
       "i": ((290, 0, 80), (2050, -11, 150), (2700, -12, 170), (3200, -16, 200), (3600, -22, 220))}
def vowel(fr, name, scale=1.0, wide=1.0):
    g = np.zeros_like(fr)
    for f, d, b in VOW[name]: g = g + db(d) / np.sqrt(1 + ((fr - f * scale) / (b * wide * scale * .5)) ** 2)
    return g + .012

def choir_note(m, dur, vel=.8, v=0, singers=5, v1="o", v2="o", scale=1.0, att=.09, rel=.14, breath=.02, pan=(-.8, .8), sr=SR, bw=6000):
    """returns stereo [2,n]: each singer has their own pitch wander, timing and place"""
    n = int((dur + rel * 4.5) * sr); y = np.zeros((2, n + int(.05 * sr)))
    for p in range(singers):
        r = rs("cho", m, dur, v, p); f = _track(m, n, r, scoop=r.uniform(20, 60), scoop_t=.06, vib=r.uniform(8, 20), vib_hz=r.uniform(4.6, 5.8), vib_at=.25, wob=7, cents=r.normal(0, 8), sr=sr)
        sc = scale * r.uniform(.95, 1.06)
        def amp(fr, t):
            u = np.clip(t / max(dur, .05), 0, 1)
            return adsr(t, dur, att * r0, .6, .88, rel) * (vowel(fr, v1, sc, 1.5) * (1 - u) + vowel(fr, v2, sc, 1.5) * u) * lp(fr, 4200, 1)
        r0 = r.uniform(.8, 1.4); s = additive(f, amp, bw, seed=(m, p, v), spread=1.0, sr=sr)
        if breath:
            b = r.normal(0, 1, n); t = np.arange(n) / sr
            s = s + breath * np.abs(s).max() * (bp(b, 500 * sc, 1200 * sc, sr=sr) * 1.5 + bp(b, 2200, 5000, sr=sr)) * adsr(t, dur, .06, .5, .7, rel)
        q = pan[0] + (pan[1] - pan[0]) * (p + .5) / singers; o = int(r.uniform(0, .02) * sr)
        y[0, o:o + n] += s * np.cos((q + 1) * np.pi / 4); y[1, o:o + n] += s * np.sin((q + 1) * np.pi / 4)
    k = min(300, y.shape[1]); y[:, -k:] *= np.linspace(1, 0, k)
    return y / np.abs(y).max() * vel

@functools.lru_cache(None)
def hey(v=0, voices=14, base=57, spread=7., scale=1.0, dur=.26, grit=.35, sr=SR):
    """a crowd shouting 'hey!'. h = breath, then e gliding to i while the pitch drops"""
    n = int((dur + .22) * sr); y = np.zeros(n + int(.04 * sr)); R = rs("hey", v, base, voices)
    for p in range(voices):
        r = rs("hey", v, base, p); sc = scale * r.uniform(.9, 1.12); m = base + R.choice([0, 0, 0, 3, 5, 7, -5]) + r.normal(0, spread / 10)
        D = dur * r.uniform(.8, 1.15); on = .028
        gl = lambda t: 260 * np.exp(-((t - .09) / .06) ** 2) - 900 * np.clip(t - .12, 0, 1)
        f = _track(m, n, r, wob=18, glide=gl, sr=sr)
        def amp(fr, t):
            u = np.clip((t - .09) / (D * .8), 0, 1)
            return np.clip((t - on) / .03, 0, 1) * np.where(t > D, np.exp(-(t - D) / .035), 1) * (vowel(fr, "e", sc, 1.7) * (1 - u) + vowel(fr, "i", sc, 1.7) * u) * (.6 + fr / 2600)
        s = additive(f, amp, 7500, hop=64, seed=(p, v), spread=.5, sr=sr); t = np.arange(n) / sr
        s = norm(s); s = s * (1 - grit * (.5 + .5 * np.sin(np.pi * np.cumsum(f) / sr))) * (1 + grit * drift(r, n, .6, 90, sr)); s = np.tanh(1.5 * s)
        s += bp(r.normal(0, 1, n), 700 * sc, 3800 * sc, sr=sr) * (.32 * np.exp(-((t - .02) / .018) ** 2) + .05 * np.exp(-t / .12))
        o = int(abs(r.normal(0, .009)) * sr); y[o:o + n] += s * r.uniform(.5, 1)
    return norm(fade(y, int(.03 * sr)))

def organ(m, dur, vel=.8, v=0, draw=(.6, 1, .7, .5, .35, .3, .2, .16), click=.2):
    n = int((dur + .06) * SR); t = np.arange(n) / SR; f = hz(m); y = np.zeros(n)
    for k, a in zip((.5, 1, 2, 3, 4, 5, 6, 8), draw):
        for c in (-3, 3): y += a * np.sin(2 * np.pi * f * k * 2 ** (c * (1 + .1 * k) / 1200) * t + k + c)
    y = norm(y) * adsr(t, dur, .004, 1, 1, .015) + click * highp(rs("org", m, v).normal(0, 1, n), 2000) * np.exp(-t / .003)
    return norm(fade(y, 200)) * vel


@functools.lru_cache(None)
def bowed(m, dur, vel=.7, v=0, att=.7, rel=.9):
    """a bell stroked with a violin bow: glassy, swelling, slowly beating"""
    f = hz(m); r = rs("bow", m, v); n = int((dur + rel * 3) * SR); t = np.arange(n) / SR; y = np.zeros((2, n))
    for q, a in ((.5, .30), (1, 1), (1.5, .16), (2, .5), (2.76, .13), (4.07, .10), (5.4, .05)):
        for c in range(2):
            w = r.uniform(.15, .5) * (1 + q * .3); s = a * np.sin(2 * np.pi * (f * q + (-w, w)[c]) * t + r.uniform(0, 6)) * (1 + .15 * drift(r, n, 1, 6))
            y[c] += s; y[1 - c] += .35 * s
    y += .02 * bp(r.normal(0, 1, (2, n)), 2000, 6500) * (1 + .5 * drift(r, n, .5, 12))
    e = np.minimum(1, t / att) ** 1.5 * np.where(t > dur, np.exp(-(t - dur) / (rel * .45)), 1)
    y = y * e; y[:, -2000:] *= np.linspace(1, 0, 2000)
    return y / np.abs(y).max() * vel

def sweepnoise(dur, f0, f1, seed=0, q=.5, up=True):
    """riser or faller: noise through a moving gate, built in 60 ms slices"""
    n = int(dur * SR); r = rs("swn", seed); w = r.normal(0, 1, n + 8192); y = np.zeros(n); W = 4096; h = W // 4; win = np.hanning(W); fr = np.fft.rfftfreq(W, 1 / SR)
    for i in range(0, n, h):
        fc = f0 * (f1 / f0) ** (i / n); g = np.exp(-(np.log2(np.maximum(fr, 1) / fc) / q) ** 2)
        s = np.fft.irfft(np.fft.rfft(w[i:i + W] * win) * g) * win; k = min(W, n - i); y[i:i + k] += s[:k]
    t = np.arange(n) / n; e = t ** 1.8 if up else (1 - t) ** 2.2
    return norm(fade(y * e, 900))


# ---------------------------------------------------------------- mixing on a loop (all circular, so nothing clicks at the seam)
def buf(ch=1): return np.zeros((ch, N)) if ch > 1 else np.zeros(N)
def put(b, x, step, gain=1.0, ms=0.0, pan=None):
    """step counts 16ths from the loop start; tails wrap"""
    i = int(round(step * STEP + ms * SR / 1000)) % N
    if b.ndim == 2 and x.ndim == 1:
        q = ((pan or 0) + 1) * np.pi / 4; x = np.stack([x * np.cos(q), x * np.sin(q)]) * 1.0
    n = x.shape[-1]
    while n > 0:
        k = min(n, N - i); b[..., i:i + k] += x[..., :k] * gain; x = x[..., k:]; n -= k; i = 0

def _resp(eq, w):
    H = np.ones(len(w), complex)
    for e in eq:
        kind = e[0]; f = e[1]
        if kind == "hp": b, a = signal.butter(e[2] if len(e) > 2 else 2, f, "high", fs=SR)
        elif kind == "lp": b, a = signal.butter(e[2] if len(e) > 2 else 2, f, "low", fs=SR)
        else:
            g = e[2]; q = e[3] if len(e) > 3 else .7; A = 10 ** (g / 40); w0 = 2 * np.pi * f / SR; al = np.sin(w0) / (2 * q); c = np.cos(w0)
            if kind == "pk": b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
            else:
                s = 2 * np.sqrt(A) * al; k = 1 if kind == "ls" else -1
                b = [A * ((A + 1) - k * (A - 1) * c + s), k * 2 * A * ((A - 1) - k * (A + 1) * c), A * ((A + 1) - k * (A - 1) * c - s)]
                a = [(A + 1) + k * (A - 1) * c + s, -k * 2 * ((A - 1) + k * (A + 1) * c), (A + 1) + k * (A - 1) * c - s]
        H *= signal.freqz(b, a, w)[1]
    return H
def eq(x, *bands):
    n = x.shape[-1]; H = _resp(bands, np.linspace(0, np.pi, n // 2 + 1))
    return np.fft.irfft(np.fft.rfft(x) * H, n)

@functools.lru_cache(None)
def crypt(rt=2.3, ch=1, pre=.016, hf=.55, seed=0):
    """impulse response of a stone vault: first bounces from its walls, then bands of noise that die at their own speed"""
    n = int(SR * min(3.2, rt * 1.25)); t = np.arange(n) / SR; out = []
    for c in range(ch):
        r = rs("ir", seed, c); y = np.zeros(n); w = r.normal(0, 1, n)
        for lo, hi, k in ((90, 250, 1.0), (250, 700, 1.0), (700, 1800, .85), (1800, 4500, hf), (4500, 11000, hf * .5)):
            y += bp(w, lo, hi) * 10 ** (-3 * t / (rt * k)) * (1 if lo < 4000 else .7)
        y *= 1 - np.exp(-t / .03); y = y / np.sqrt((y ** 2).sum())
        e = np.zeros(n)
        for i in range(26): d = .006 + .075 * r.random() ** .8; e[int(d * SR)] += r.choice([-1, 1]) * np.exp(-d / .035)
        e = lowp(e, 6500, 1); y = y + .55 * e / np.sqrt((e ** 2).sum()); p = int(pre * SR)
        out.append(np.concatenate([np.zeros(p), y[:-p]]))
    return np.array(out) if ch > 1 else out[0]
def rev(x, wet, rt=2.3, ch=None, lo=200, hi=7000, **k):
    """adds the room. mono in, stereo out when ch=2"""
    st = ch == 2 or x.ndim == 2; ir = crypt(rt, 2 if st else 1, **k); H = np.fft.rfft(ir, N)
    s = np.stack([x, x]) if st and x.ndim == 1 else x
    w = np.fft.irfft(np.fft.rfft(eq(s, ("hp", lo), ("lp", hi, 1))) * H, N)
    return s + wet * w

def sat(x, drive=1.0, bias=0.0):
    """tape-like warmth, 4x oversampled"""
    u = signal.resample(x, x.shape[-1] * 4, axis=-1); u = (np.tanh(drive * u + bias) - np.tanh(bias)) / drive
    return signal.resample(u, x.shape[-1], axis=-1)

@njit(cache=True)
def _comp(e, th, ratio, a, r):
    n = len(e); g = np.empty(n); s = 0.0
    for k in range(2):
        for i in range(n):
            o = max(0.0, e[i] - th) * (1 - 1 / ratio); s += (o - s) * (a if o > s else r); g[i] = s
    return g
def comp(x, th=-18., ratio=3., att=.008, rel=.12, makeup=0.0):
    m = np.abs(x).max(0) if x.ndim == 2 else np.abs(x)
    g = _comp(20 * np.log10(np.maximum(m, 1e-6)), th, ratio, 1 - np.exp(-1 / (att * SR)), 1 - np.exp(-1 / (rel * SR)))
    return x * 10 ** ((makeup - g) / 20)
def limit(x, ceil=.9, look=.003, rel=.05):
    m = np.abs(x).max(0) if x.ndim == 2 else np.abs(x); w = int(look * SR) * 2 + 1
    g = np.minimum(1, ceil / np.maximum(m, 1e-9)); g = minimum_filter1d(g, w * 2 - 1, mode="wrap")
    g = uniform_filter1d(uniform_filter1d(g, w, mode="wrap"), w, mode="wrap")
    return x * g
def ride(x, *g):
    """fader moves: one dB value per 4 bars, eased over a beat before each change"""
    k = N // len(g); w = int(STEP * 4); c = np.repeat(np.array(g, float), k); c = uniform_filter1d(np.roll(c, -w // 2), w, mode="wrap"); return x * db(c)
def duck(x, steps, depth=.5, hold=.02, rel=.13):
    """sidechain: makes room for each kick, then swells back"""
    g = np.ones(N); t = np.arange(int(.45 * SR)) / SR; d = 1 - depth * np.where(t < .004, t / .004, np.where(t < hold, 1, np.exp(-(t - hold) / rel)))
    for s in steps:
        i = (int(round(s * STEP)) + np.arange(len(t))) % N; g[i] = np.minimum(g[i], d)
    return x * g
