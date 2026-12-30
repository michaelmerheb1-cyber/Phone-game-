"""Sound effects, in D minor so they sit inside the music. Made at 44.1 kHz, saved as 32 kHz mono."""
import os, wave
from synth import *
S = {}
def sound(dur, name=None):
    def w(fn):
        S[name or fn.__name__] = (dur, fn); return fn
    return w
def mix(dur, *parts):
    y = np.zeros(int(dur * SR))
    for x, at, g in parts:
        i = int(at * SR); k = min(len(x), len(y) - i)
        if k > 0: y[i:i + k] += x[:k] * g
    return y
def nz(dur, *key): return rs("sfx", *key).normal(0, 1, int(dur * SR))
def ex(dur, d, a=.0008): t = T(dur); return np.minimum(1, t / a) * np.exp(-t / d)
def sweep(dur, a, b, d): return np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-T(dur) / d)) / SR)
def room(x, wet=.2, rt=.9, lo=250):
    ir = crypt(rt, 1); w = signal.fftconvolve(highp(x, lo), ir)[:len(x)]; return x + wet * w * np.abs(x).max() / max(1e-9, np.abs(w).max())
def swell(dur, peak, p=1.6, q=1.8): t = T(dur) / dur; return np.where(t < peak, (t / peak) ** p, np.maximum(0, (1 - t) / (1 - peak)) ** q)
def band(dur, f0, f1, *key, q=.6):
    """noise whose colour glides from f0 to f1"""
    return norm(sweepnoise(dur, f0, f1, key, q) / np.maximum(1e-3, (T(dur) / dur) ** 1.8 + .02))
def shards(n, dur, lo, hi, *key, d=.012, front=1.6):
    """crockery, wax or coals: many little ringing pieces, most of them early"""
    r = rs("shards", *key); y = np.zeros(int((dur + .1) * SR))
    for i in range(n):
        f = np.exp(r.uniform(np.log(lo), np.log(hi))); k = d * r.uniform(.5, 1.8); m = np.array([1, 1.63, 2.41, 3.3]) * f
        s = modal(m, [1, .7, .5, .3], k * np.array([1, .8, .6, .4]), .08, (key, i)); s += .7 * bp(r.normal(0, 1, len(s)), lo, 9000) * np.exp(-np.arange(len(s)) / SR / .0016)
        at = int(dur * SR * r.random() ** front); y[at:at + len(s)] += s * r.uniform(.3, 1) * (1 - .6 * at / (dur * SR))
    return norm(y)
def crunch(dur, d, *key, lo=500, hi=5000):
    """coal underfoot: noise broken into grains"""
    r = rs("crunch", *key); g = np.repeat(r.random(int(dur * 900) + 2) ** 4, SR // 900 + 1)[:int(dur * SR)]
    return norm(bp(r.normal(0, 1, int(dur * SR)) * g, lo, hi) * np.exp(-T(dur) / d))
def tb(n, dur=1.2, vel=.8): return tubular(midi(n), dur, vel)
def mbx(n, dur=1.0, vel=.8): return musicbox(midi(n), dur, vel)


def tone(x, *b): return eq(np.concatenate([x, np.zeros(4096)]), *b)[:len(x)]
def edge(x, g, f=2800., q=.55, cut=5600.):
    """leans a sound into 2 to 4 kHz, where the music leaves room, and off the harsh top."""
    return lowp(tone(x, ("pk", f, g, q), ("hs", 6200, -4)), cut, 2)
def phone_body(x, drive, f=1300.):
    """for the big ones that drowned: leans on 400 Hz to 3 kHz, then squeezes, so there is more sound under the same peak"""
    return np.tanh(drive * norm(tone(x, ("ls", 260, -5), ("pk", f, 4.5, .5), ("hs", 5200, -3))))
# --- the gun. A phone hears 1.5 to 5 kHz best: each shot is a crack there, a short body, and almost no tail
def hammer(d, key, low, tail):
    # Short pressure wave, noisy muzzle and a separate mechanical return.
    body = np.tanh(2.8 * sweep(d, low * 2.3, low, .008)) * ex(d, tail)
    bark = norm(bp(nz(d, key), 320, 1850) * ex(d, tail * .74))
    crack = norm(bp(nz(d, key, 1), 1800, 5900) * ex(d, .004, .00025))
    latch = norm(bp(nz(d, key, 2), 1150, 4300) * ex(d, .005))
    return np.tanh(1.55 * mix(d, (body, 0, .54), (bark, 0, .95),
                               (crack, 0, .82), (latch, tail * 1.8, .28)))

@sound(.105)
def shot():
    return hammer(.105, "shot", 163, .018)

@sound(.137)
def ratchet():
    # The two follow-ups land two physics ticks apart, even when the
    # browser presents the entire burst in a single frame.
    d = .137
    a = hammer(.065, "ratchet-a", 260, .010)
    b = hammer(.065, "ratchet-b", 192, .013)
    stop = norm(bp(nz(d, "return"), 730, 2900) * ex(d, .006))
    return mix(d, (a, 2/60, .90), (b, 4/60, 1.0), (stop, .091, .19))

@sound(.12)
def spread():
    # Two side ports open just after the main hammer, then a brass latch
    # closes. Keep the middle clear for the weapon's own transient.
    d = .12
    parts = []
    for i, at in enumerate((.009, .024)):
        air = norm(bp(nz(d, "port", i), 440, 2700) * ex(d, .012, .002))
        pop = np.tanh(2 * sweep(d, 880 - 145*i, 245 - 35*i, .005)) * ex(d, .016)
        parts.extend([(air, at, .79), (pop, at, .54)])
    latch = norm(bp(nz(d, "bolt"), 1350, 3800) * ex(d, .004))
    parts.extend([(latch, .046, .32), (latch, .054, .19)])
    return np.tanh(1.45 * mix(d, *parts))

@sound(.35)
def heavy():
    return room(mix(.35, (hammer(.35, "cannon", 93, .045), 0, .86),
                    (anvil(0, 736., .08, .28), .005, .24),
                    (chain(2, 4, .06), .088, .13)), .19, .58, 300)

@sound(.13)
def laser():
    d = .13; t = T(d); f = 1174.7 + 2600 * np.exp(-t / .022); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph + 1.8 * np.exp(-t / .04) * np.sin(ph * .5)) * ex(d, .034, .0015); return edge(x + .30 * np.sin(ph * .5) * ex(d, .040, .002) + .40 * bp(nz(d, "laser"), 2000, 4600) * ex(d, .012), 4.5)
@sound(.40)
def flame():
    d = .4; e = swell(d, .10, .8, 2.2); fl = 1 + .6 * drift(rs("fl"), len(e), 1, 42); w = band(d, 1500, 2600, "flame", q=.8) + .55 * band(d, 380, 800, "f2", q=.8)
    return edge(np.tanh(1.8 * norm(w * e * fl)) + .70 * crunch(d, .16, "fc", lo=1800, hi=4600) * e, 4.5)
@sound(.28)
def zap():
    r = rs("zap"); t = T(.28); g = np.zeros(len(t)); at = 0.0
    while at < .25: i = int(at * SR); k = int(r.uniform(.002, .010) * SR); g[i:i + k] = r.uniform(.4, 1); at += r.uniform(.004, .022) * (1 + 3 * at)
    a = np.sign(np.sin(2 * np.pi * np.cumsum(146.8 * (1 + drift(r, len(t), .25, 60))) / SR)); y = (highp(r.normal(0, 1, len(t)), 1400) * .8 + a * .5 * (1 + r.normal(0, .5, len(t)))) * g * np.exp(-t / .10)
    return highp(y, 250) + 1.6 * bp(nz(.28, "zz"), 900, 8000) * ex(.28, .006)
S["tick"] = (.042, lambda: mix(.042, (bone(2, 1870.), 0, 1), (bp(nz(.04, "tick"), 3000, 9000) * ex(.04, .0015), 0, .35)))
S["click"] = (.055, lambda: mix(.055, (bone(0, 880.), 0, .9), (np.sin(2 * np.pi * 587.3 * T(.05)) * ex(.05, .012), 0, .45)))

# --- imps breaking
@sound(.048)
def hit(): return edge(np.tanh(1.9 * mix(.048, (shards(3, .006, 1900, 3900, "hit", d=.006), 0, .8), (norm(bp(nz(.045, "hit"), 1900, 5200) * ex(.045, .005, .0004)), 0, .6), (sweep(.045, 1500, 420, .006) * ex(.045, .009), 0, .55))), 4.5)
def pop(note, v):
    """a crunch with a bell note in it: the streak of kills plays a tune, so the note has to win"""
    f = hz(midi(note)); tone_ = modal(np.array([1, 2.0, 2.01, 3.0, 4.1, 5.4]) * f, [.75, 1., .5, .6, .45, .25], [.060, .050, .048, .034, .024, .014], .17, v)
    return np.tanh(1.7 * mix(.17, (norm(tone_), .001, .95), (shards(6, .035, 1800, 4600, "k", v, d=.008), 0, .55), (crunch(.13, .022, "k", v, lo=1500, hi=5000), 0, .55), (np.tanh(2 * sweep(.12, 700, 210, .011)) * ex(.12, .016), 0, .40)))
for i, n in enumerate(("D5", "F5", "G5", "A5", "C6")): S[f"kill{i + 1}"] = (.17, lambda n=n, i=i: pop(n, i))
S["die"] = (.11, lambda: np.tanh(1.5 * mix(.11, (shards(6, .025, 1500, 4000, "die", d=.009), 0, .8), (crunch(.11, .022, "die", lo=1300), 0, .8), (np.tanh(2 * sweep(.11, 640, 190, .012)) * ex(.11, .018), 0, .6))))
@sound(.50)
def die_big():
    th = np.tanh(2.5 * sweep(.5, 230, 52, .035)) * ex(.5, .08); bd = np.tanh(2.4 * sweep(.5, 1500, 390, .020)) * ex(.5, .045, .0004)
    return room(phone_body(mix(.5, (th, 0, .55), (bd, 0, .8), (shards(26, .20, 520, 2600, "big", d=.024), .004, .9), (crunch(.45, .10, "big", lo=450, hi=3600), 0, 1.0)), 1.8), .2, .7)
@sound(.36)
def masskill(): return room(mix(.36, (np.tanh(2 * sweep(.36, 260, 60, .025)) * ex(.36, .06), 0, .8), (shards(46, .26, 700, 4600, "mass", d=.014, front=1.3), 0, 1), (crunch(.36, .13, "mass", lo=300), 0, .75), (modal(hz(midi("D5")) * np.array([1, 1.498, 2.0]), [1, .7, .5], [.08, .07, .05], .3), 0, .28)), .22, .6)
@sound(.85)
def boom():
    b = np.tanh(3.5 * sweep(.85, 190, 40, .06)) * ex(.85, .20); n = lowp(nz(.85, "boom"), 900, 1) * ex(.85, .13) * 2.6
    return room(np.tanh(1.6 * mix(.85, (b, 0, 1), (n, 0, .9), (bp(nz(.85, "b2"), 900, 6000) * ex(.85, .018), 0, .8), (shards(16, .5, 600, 3000, "bm"), .08, .28))), .35, 1.0)

# --- the bell
D3 = hz(midi("D3"))
@sound(1.45, "bell")
def bell_(): return room(mix(1.45, (bell(D3 * 2, 1.45, 1.3, 2.8, .45, 1.06, v=21), 0, 1), (bell(D3, 1.45, 1.1, 2.0, .15, .9, v=20, strike=.3), 0, .35), (np.tanh(2 * sweep(.4, 170, 73.4, .02)) * ex(.4, .06), 0, .35)), .18, 1.2)
@sound(.50)
def bell_weak():
    x = lowp(bell(D3 * 2 * .944, .5, .17, 6.0, .75, .85, v=22, strike=.7), 2600, 1)
    return mix(.5, (x, 0, 1), (bone(1, 620.), 0, .35), (chain(1, 5, .10), .05, .10))
@sound(2.5)
def bell_perfect():
    big = bell(D3, 2.5, 2.0, 2.2, .30, 1.18, v=23); top = bell(D3 * 2, 2.5, 2.1, 3.0, .35, 1.2, v=24)
    sub = np.tanh(2.6 * sweep(.9, 210, 48, .035)) * ex(.9, .20); r = rs("crowdtail"); crowd = np.zeros(int(2.4 * SR))
    for i in range(26):      # the whole hall rattles: feet, wax and chains shaken by the toll
        a = r.uniform(.04, 1.5); s = stomp(i % 5, 5, .012) if i % 2 else chain(i % 5, 6, .12); k = int(a * SR); q = min(len(s), len(crowd) - k); crowd[k:k + q] += s[:q] * np.exp(-a / .55) * r.uniform(.3, 1)
    shake = np.maximum(0, np.sin(2 * np.pi * (15 * T(2.5) - 2.0 * T(2.5) ** 2))) ** 2 * np.exp(-T(2.5) / .6) * bp(nz(2.5, "shake"), 250, 2200)
    x = mix(2.5, (big, 0, .6), (top, .002, 1), (sub, 0, .75), (crowd, .05, .24), (shake, .03, .30), (tb("D5", 2.2), .004, .28), (tb("A5", 2.0), .004, .22), (tb("D6", 1.8), .004, .14), (crash(1, 1.4, .3), 0, .10))
    return room(np.tanh(1.7 * tone(norm(x), ("pk", 1150, 3, .8), ("pk", 2900, 6, .6), ("hs", 5500, 3))), .24, 1.8)
@sound(.36)
def bell_ready():
    """clack-clack, ding: the two clacks as before, the note under them longer and thicker, so it sings through the music"""
    ding = modal(hz(midi("D6")) * np.array([.5, .503, 1, 1.004, 1.5, 2.01, 2.74]), [.9, .6, 1., .7, .5, .45, .25], [.16, .15, .12, .11, .08, .05, .03], .30, 5)
    return phone_body(mix(.36, (bone(1, 980.), 0, .50), (bone(2, 1310.), .055, .65), (anvil(1, 1174.7, .08, .3), .055, .22), (norm(ding), .057, .85), (tb("D5", .30, .7), .06, .35), (mbx("A5", .24), .115, .40)), 1.6, 1900)

# --- light
@sound(.42)
def lamp():
    w = band(.3, 260, 1100, "lamp", q=.8) * swell(.3, .18, 1, 2); return mix(.42, (w, 0, .42), (sweep(.12, 160, 330, .05) * ex(.12, .035, .01), 0, .35), (mbx("D5", .42, .7), .028, .62), (tb("D5", .42, .6), .028, .30), (mbx("A5", .38, .5), .05, .16))
@sound(.55)
def flare(): return room(mix(.55, (band(.55, 240, 2400, "flare", q=.9) * swell(.55, .22, 1, 2), 0, .7), (lowp(nz(.4, "fr"), 220) * ex(.4, .1, .03), 0, 1.0), *[(mbx(n, .5, .7), .05 + .035 * i, .24) for i, n in enumerate(("D5", "F5", "A5", "D6"))]), .2, .9)
@sound(1.4)
def evolve():
    up = np.zeros(int(1.0 * SR)); t = T(1.0)
    for i, n in enumerate(("D4", "A4", "D5", "F5")):
        f = hz(midi(n)) * 2 ** ((t ** 2 - 1) * 12 / 12); up += additive(f, lambda fr, tt: lp(fr, 700 + 3800 * tt ** 2, 1.5), 7000, seed=("ev", i), spread=1.) * t ** 1.5 * (1 + .4 * np.sin(2 * np.pi * np.cumsum(6 + 14 * t) / SR))
    ch = np.zeros(int(.45 * SR))
    for n, g in (("D5", 1), ("F#5", .7), ("A5", .8), ("D6", .7)): ch += tb(n, .45, .9) * g
    st = np.tanh(3 * sweep(.4, 240, 55, .025)) * ex(.4, .09)
    return room(mix(1.4, (norm(up) * np.where(t > .97, (1 - t) / .03, 1), 0, .85), (band(1.0, 400, 5000, "ev", q=.5) * t ** 2, 0, .45), (st, 1.0, .95), (stomp(3, 8, .003), 1.0, .5), (norm(ch), 1.0, .55), (shards(10, .2, 1500, 5000, "ev"), 1.0, .2)), .2, 1.0)
@sound(.62)
def raise_():
    n = int(.62 * SR); y = np.zeros(n)
    for i, m in enumerate(("D4", "F4", "A4", "Eb4")):
        r = rs("raise", i); f = _tr(m, n, r, lambda t: -500 * (1 - np.minimum(1, t / .45)) ** 1.5)
        s = additive(f, lambda fr, t: swell(.62, .72, 1.3, 1)[np.minimum(n - 1, (t * SR).astype(int))] * (vowel(fr, "u", 1.2, 1.6) * (1 - t / .7) + vowel(fr, "a", 1.2, 1.6) * t / .7), 6000, seed=i, spread=1.); y += norm(s)
    return room(norm(y) + .35 * band(.62, 700, 3000, "ra", q=.5) * swell(.62, .75, 2, 1.2), .3, 1.2)
def _tr(m, n, r, g):
    t = np.arange(n) / SR; return hz(midi(m)) * 2 ** ((g(t) + drift(r, n, 12, 7)) / 1200)
S["raise"] = S.pop("raise_")

# --- the hero gets hurt, shields
@sound(.32)
def hurt(): return mix(.32, (np.tanh(2.5 * sweep(.32, 200, 70, .02)) * ex(.32, .05), 0, .9), (modal(np.array([1, 1.42, 2.31, 3.17, 4.6]) * 207.6, [1, .8, .7, .5, .3], [.09, .07, .05, .035, .02], .32, 3), 0, .7), (bp(nz(.32, "hurt"), 400, 3500) * ex(.32, .012), 0, .6), (chain(4, 6, .08), .02, .18))
@sound(.40)
def wax():
    r = rs("wax"); t = T(.3); g = np.zeros(len(t)); a = 0.0
    while a < .28: i = int(a * SR); k = int(.004 * SR); g[i:i + k] += np.hanning(k)[:len(g[i:i + k])] * r.uniform(.4, 1); a += .012 * (1 - 2.6 * a) + .0015
    tear = bp(r.normal(0, 1, len(t)), 900, 5200) * g * np.exp(-t / .16); return mix(.4, (np.tanh(2.4 * sweep(.4, 150, 58, .03)) * ex(.4, .08), 0, 1.0), (norm(tear), .008, .75), (lowp(nz(.3, "wx"), 700) * ex(.3, .03), 0, 1.2))
@sound(.45)
def shield():
    r = rs("shield"); y = [(np.tanh(2 * sweep(.4, 170, 75, .02)) * ex(.4, .07), 0, .8)]
    for i, a in enumerate((0, .022, .06, .11, .19)): y.append((modal(np.array([1, 1.7, 2.6, 3.9]) * r.uniform(280, 520), [1, .8, .6, .4], [.03, .022, .015, .01], .15, i) + .8 * bp(r.normal(0, 1, int(.15 * SR)), 700, 4500) * ex(.15, .006), a, .8 * .78 ** i))
    return room(mix(.45, *[(x[:int(.4 * SR)], a, g) for x, a, g in y]), .2, .7)
@sound(.26)
def block():
    t = T(.26); r = rs("block"); s = bp(r.normal(0, 1, len(t)), 1200, 7500) * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(95 - 160 * t) / SR)) * np.exp(-t / .07) * np.minimum(1, t / .004); y = np.zeros(len(t))
    for f, q in ((880, 1.), (1397, .8), (2093, .8), (3136, .6), (4400, .4)): y += q * bp(s, f * .985, f * 1.015, 1) * 7
    return norm(y) * .9 + .35 * norm(s) + anvil(2, 880., .07, .3)[:len(t)] * .30
@sound(.45)
def slam():
    grit = bp(nz(.45, "grit"), 330, 3700) * ex(.45, .084)
    return room(mix(.45, (hammer(.45, "slam", 70, .071), 0, .76),
                    (norm(grit), .02, .63), (shards(12, .19, 850, 3900, "stone"), .013, .18)), .26, .7)

@sound(.48)
def windup():
    # A chain locking under strain. Two short teeth and one long scrape.
    d = .48
    scrape = norm(bp(nz(d, "strain"), 620, 4400) * swell(d, .78, 2, 2))
    body = norm(bp(nz(d, "iron"), 250, 900) * swell(d, .6))
    clang = modal(np.array([435., 718., 1210., 1784., 2771., 4020.]),
                  [1, .75, .69, .5, .32, .12], np.array([.17, .12, .15, .09, .055, .03]), .34, "warning")
    tooth = mix(.34, (norm(clang), 0, .86), (crunch(.1, .013, "catch"), 0, .68),
                (hammer(.09, "bolt", 192, .018), 0, .58))
    y = mix(d, (tooth, 0, .85), (tooth, .145, 1), (scrape, 0, .27), (body, 0, .39))
    return room(np.tanh(1.25 * y), .26, .68)


@sound(.45)
def snort():
    def puff(d, k): return bp(nz(d, "sn", k), 350, 1500) * swell(d, .18, 1, 1.8) + .5 * bp(nz(d, "sm", k), 2200, 4200) * swell(d, .15, 1, 2.2)
    t = T(.3); g = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(82 + 50 * t / .3 + 14 * np.sin(2 * np.pi * 27 * t)) / SR)) * swell(.3, .35, 1, 1.5)
    return mix(.45, (norm(puff(.16, 0)), 0, .7), (norm(puff(.26, 1)), .17, 1), (g, .15, .55), (crunch(.12, .04, "hoof", lo=400), .33, .4))
@sound(.62)
def gate():
    iron = np.zeros(int(.62 * SR))          # the ratchet: iron teeth, closer and closer, then the bars hit the floor
    for i, a in enumerate((0, .10, .19, .27, .335, .39, .43)): k = anvil(i % 3, 620. + 45 * i, .05, .16); j = int(a * SR); iron[j:j + len(k)] += k * (.55 + .06 * i)
    clang = modal(np.array([1, 1.47, 2.09, 2.76, 3.9, 5.3]) * 440, [1, .9, .8, .6, .4, .25], [.10, .08, .06, .05, .035, .025], .15, 4); grind = bp(nz(.62, "grind"), 600, 2400) * swell(.62, .6, .7, 1.4) * (.55 + .45 * np.sin(2 * np.pi * 31 * T(.62)))
    r = rs("gate"); rum = lowp(nz(.62, "gate"), 260) * 3 * (1 + .5 * drift(r, int(.62 * SR), 1, 24)) * swell(.62, .55, 1, 1.4); return phone_body(mix(.62, (rum, 0, .16), (norm(grind), 0, .50), (iron, 0, .75), (chain(3, 30, .42), 0, .45), (chain(4, 18, .3), .12, .30), (np.tanh(2 * sweep(.15, 190, 80, .015)) * ex(.15, .04), .46, .6), (np.tanh(2.4 * sweep(.15, 1200, 420, .015)) * ex(.15, .035), .46, .7), (norm(clang), .46, .9)), 1.7, 1500)
@sound(.95)
def surge():
    t = T(.62); up = np.zeros(len(t))
    for i, c in enumerate((0, 7, 12)): up += additive(73.4 * 2 ** ((c + 24 * (t / .62) ** 1.6) / 12), lambda fr, tt: lp(fr, 400 + 5000 * (tt / .62) ** 2, 1.5, .5), 8000, seed=("su", i), spread=1.) * (t / .62) ** 1.2
    hitc = sum(brass(midi(n), .16, 1., False, 2, 1.2, 7) for n in ("D4", "A4", "D5")); return room(np.tanh(1.3 * mix(.95, (norm(up), 0, .5), (band(.62, 300, 7000, "surge", q=.6) * (t / .62) ** 2, 0, .3), (np.tanh(3 * sweep(.33, 260, 55, .03)) * ex(.33, .09), .60, 1.), (norm(hitc), .60, .75), (crash(2, .4, .14), .60, .25))), .2, .9)
@sound(1.2)
def rush():        # the horn: da-da-daaa
    p = []
    for a, n, l in ((0, "D4", .09), (.125, "D4", .09), (.25, "A4", .62)):
        for o, g in ((0, 1), (-12, .7)): p.append((brass(midi(n) + o, l, 1., False, 4, 1.15, 9, growl=.3, vib=20), a, .6 * g))
        p.append((stomp(int(a * 8), 14, .005), a, .45))
    return room(np.tanh(1.3 * mix(1.2, *p)), .32, 1.6)
@sound(1.4)
def boss():
    c = sum(brass(midi(n), .95, 1., False, 3, .95, 11, growl=.45, vib=6) * g for n, g in (("D2", .9), ("A2", .7), ("D3", 1), ("Eb3", .8), ("G#3", .5))); return room(np.tanh(1.5 * mix(1.4, (giant(2, 50., 1.4), 0, 1), (norm(c), .03, .75), (bell(D3, 1.4, 1.2, 2.6, .5, 1., v=7), 0, .40), (bell(D3 * 1.066, 1.4, 1., 3.4, .3, .9, v=8), .01, .28), (crash(1, 1.2, .4), 0, .2))), .3, 1.8)
@sound(1.55)
def won():         # the end of the hook, turned to the major
    p = []; q = ((0, "Bb4", .10), (.125, "A4", .10), (.25, "C#5", .10), (.375, "D5", .85))
    for a, n, l in q: p += [(brass(midi(n), l, 1., False, 3, 1.1, 13), a, .55), (tb(n, 1.2), a, .3), (mbx(n[:-1] + str(int(n[-1]) + 1), 1.), a, .22), (stomp(int(a * 8), 12, .005), a, .4)]
    for n in ("D4", "F#4", "A4"): p.append((brass(midi(n), .85, .8, False, 2, .9, 14), .375, .34))
    p += [(bell(D3, 1.17, 1.2, 1.8, .15, 1.1, v=25), .375, .45), (hey(2, 16, 60, 8., 1.15, .3, .4), .375, .45)]; return room(np.tanh(1.2 * mix(1.55, *p)), .28, 1.5)
@sound(1.5)
def dead():
    p = [(brass(midi(n), l, .75, True, 2, .8, 15, vib=26), a, .6) for a, n, l in ((0, "A4", .17), (.22, "G4", .17), (.44, "F4", .17), (.66, "D4", .55))]
    p += [(felt(midi(n), 1., .7), a, .5) for a, n in ((0, "D3"), (.44, "Bb2"), (.66, "D2"))] + [(bell(D3 * .5, 1.4, 1.0, 2.0, .3, .8, v=26), 0, .5), (np.tanh(2 * sweep(.5, 130, 45, .05)) * ex(.5, .12), .66, .6)]
    p.append((highp(nz(.4, "snuff"), 1800) * swell(.4, .1, 1, 3), 1.05, .10)); return room(mix(1.5, *p), .3, 1.6)

# --- rewards
@sound(.52)
def rune(): return room(mix(.52, *[(tb(n, .5, .8), .045 * i, .4) for i, n in enumerate(("D5", "A5", "D6"))], *[(mbx(n, .4, .8), .045 * i, .4) for i, n in enumerate(("D6", "A6", "D7"))], (np.tanh(2 * sweep(.2, 260, 90, .02)) * ex(.2, .04), 0, .55), (bone(1, 1100.), 0, .3)), .2, .8)
S["gem"] = (.32, lambda: mix(.32, (mbx("A6", .3), 0, .7), (mbx("D7", .3), .055, .9), (shards(4, .05, 3500, 7000, "gem", d=.02), 0, .15)))
S["seal"] = (.28, lambda: mix(.28, (np.tanh(1.6 * sweep(.2, 220, 95, .015)) * ex(.2, .035), 0, .8), (lowp(nz(.1, "seal"), 1800) * ex(.1, .012), 0, .8), (mbx("F5", .26), .015, .45), (mbx("A5", .22), .07, .5)))
@sound(.62)
def ember(): return room(mix(.62, *[(mbx(n, .5, .8), .07 * i, .5) for i, n in enumerate(("D5", "F5", "A5", "D6"))], *[(tb(n, .5, .6), .07 * i, .25) for i, n in enumerate(("D5", "F5", "A5", "D6"))], (band(.5, 300, 1500, "emb", q=.8) * swell(.5, .3, 1, 2), 0, .25)), .22, 1.0)
def coin(v, f): r = rs("coin", v); return modal(f * np.array([1, 1.58, 2.24, 2.92, 3.7]), [1, .8, .6, .4, .3], np.array([.07, .05, .035, .025, .02]), .2, v) + .5 * highp(r.normal(0, 1, int(.2 * SR)), 4000) * ex(.2, .0015)
S["gold"] = (.17, lambda: mix(.17, (coin(1, 2349.), 0, .8), (coin(2, 2960.), .032, .6), (coin(3, 3520.), .06, .45)))
S["dice"] = (.36, lambda: mix(.36, *[(bone(i % 5, 1050. + 170 * ((i * 3) % 4)), a, .85 ** i) for i, a in enumerate((0, .055, .10, .137, .17, .195, .215, .25))], *[(np.sin(2 * np.pi * 190 * T(.05)) * ex(.05, .012), a, .4 * .8 ** i) for i, a in enumerate((0, .10, .17, .25))]))
S["buy"] = (.45, lambda: mix(.45, (coin(4, 1975.), 0, .5), (coin(5, 2489.), .04, .5), (bone(2, 700.), .085, .6), (tb("A5", .4, .9), .10, .5), (tb("D6", .36, .9), .10, .5), (coin(6, 3136.), .13, .3), (mbx("D7", .3), .10, .25)))
@sound(.55)
def tower(): return room(mix(.55, (crunch(.2, .5, "tw", lo=180, hi=2200) * swell(.2, .8, 1, .5), 0, .5), (np.tanh(3 * sweep(.35, 210, 62, .02)) * ex(.35, .07), .19, 1.), (bp(nz(.2, "tw"), 300, 2600) * ex(.2, .014), .19, .7), (tb("A5", .35, .8), .20, .30), (mbx("D6", .35, .8), .23, .38)), .2, .8)
@sound(.60)
def unlock(): return room(mix(.6, (bone(1, 900.), 0, .6), (anvil(1, 1320., .04, .2), .0, .15), (bone(3, 1250.), .07, .8), (chain(2, 12, .15), .07, .3), *[(tb(n, .45, .8), .13 + .04 * i, .3) for i, n in enumerate(("D5", "F#5", "A5", "D6"))], *[(mbx(n, .4, .8), .13 + .04 * i, .28) for i, n in enumerate(("D6", "F#6", "A6", "D7"))]), .2, 1.0)

# --- the crowd
@sound(.42, "stomp")
def stomp_(): return room(mix(.42, (stomp(9, 44, .010, .55), 0, 1), (bp(nz(.3, "st"), 350, 1700) * ex(.3, .028, .004), 0, .45), (np.tanh(2 * sweep(.3, 150, 58, .02)) * ex(.3, .06), .004, .5), (chain(3, 8, .1), .015, .12)), .3, .9)
@sound(.40, "hey")
def hey_(): return room(mix(.4, (hey(31, 26, 69, 14., 1.42, .20, .75), 0, 1), (hey(32, 10, 76, 14., 1.6, .16, .6), .006, .45)), .16, .7)

# final lengths in seconds, trimmed so everything together stays under 1.6 MB
for k, v in dict(bell=1.25, boss=1.2, dead=1.33, won=1.4, surge=.88, boom=.74, rush=1.08, gate=.58, ember=.54, unlock=.53, shield=.38, raise_=.55, die_big=.44, slam=.39, stomp=.37,
                 flare=.48, windup=.48, snort=.42, hurt=.28, buy=.40, heavy=.35, flame=.45, bell_weak=.45, rune=.46, dice=.32, tower=.50, hey=.36, wax=.36, seal=.25).items():
    k = k.rstrip("_"); S[k] = (v, S[k][1])


def _shelf(f, g):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; c = np.cos(w); q = 2 * np.sqrt(A) * np.sin(w) / 1.4
    b = A * np.array([(A + 1) - (A - 1) * c + q, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - q]); a = np.array([(A + 1) + (A - 1) * c + q, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - q])
    return b / a[0], a / a[0]
def finish(name):
    dur, fn = S[name]; x = np.asarray(fn(), float)[:int(dur * SR)]; x = highp(np.concatenate([x, np.zeros(max(0, int(dur * SR) - len(x)))]), 35)
    k = min(len(x) // 4, int(.03 * SR + .12 * len(x))); x[-k:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, k))
    for i in range(12):           # a phone plays nothing under ~300 Hz: lean the sound upwards until enough of it survives
        P = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR)
        if P[f > 300].sum() > .34 * P.sum(): break
        x = signal.lfilter(*_shelf(230, -2.0), x)
    y = signal.resample_poly(x, 320, 441); y[-1] = 0; pk = np.abs(signal.resample(y, len(y) * 4)).max(); return y * db(-1) / max(pk, np.abs(y).max())
def write(name, folder):
    y = finish(name); d = rs("dither", name).triangular(-1, 0, 1, len(y))
    with wave.open(os.path.join(folder, name + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(32000); w.writeframes(np.clip(np.round(y * 32767 + d * .5), -32768, 32767).astype("<i2").tobytes())
    return name, len(y) / 32000
if __name__ == "__main__":
    import sys; os.makedirs(sys.argv[1], exist_ok=True); tot = 0
    for n in S: a, b = write(n, sys.argv[1]); tot += b
    print(len(S), "effects", round(tot, 1), "s", round(tot * 64000 / 1e6, 2), "MB")
