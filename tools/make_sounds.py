"""Makes simple stand-in sounds and music layers. Every file here is meant to be replaced.
Keep a file's name and it is picked up without code changes. Music layers must all have the same length."""
import json, os, wave
import numpy as np
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/")
R = 22050
rng = np.random.default_rng(3)


def T(s): return np.arange(int(R * s)) / R
def env(t, a, d): return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def noise(t): return rng.uniform(-1, 1, len(t))
def low(x, k):
    y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s += (v - s) * k; y[i] = s
    return y
def sweep(t, a, b, d): return np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-t / d)) / R)
def sq(t, f): return np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * t) * .5
def save(name, x, peak=.9):
    x = x / max(1e-6, np.abs(x).max()) * peak
    with wave.open(G + f"sounds/{name}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes())
def bell(t, f, d): return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (d / m ** .6)) for m, a in ((.5, .5), (1, 1), (1.19, .6), (1.5, .4), (2, .6), (2.52, .35), (3.01, .25), (4.1, .15)))
def notes(fs, step, d, f=sq):
    n = int(R * (step * len(fs) + d * 4)); x = np.zeros(n)
    for i, q in enumerate(fs):
        t = T(d * 4); a = int(R * step * i); x[a:a + len(t)] += (f(t, q) * env(t, .003, d))[:n - a]
    return x


t = T(.09); save("shot", low(noise(t), .5) * env(t, .001, .018) + sweep(t, 420, 90, .012) * env(t, .001, .03))
t = T(.12); save("die", noise(t) * env(t, .001, .015) * .6 + sweep(t, 700, 180, .02) * env(t, .001, .03))
t = T(.4); save("die_big", low(noise(t), .25) * env(t, .002, .08) + sweep(t, 300, 60, .06) * env(t, .002, .1))
t = T(.9); save("boom", low(noise(t), .12) * env(t, .002, .2) * 2 + sweep(t, 160, 34, .1) * env(t, .002, .25))
t = T(2.6); save("bell", bell(t, 196, .9) + noise(t) * env(t, .001, .01) * .5)
t = T(.6); save("flare", low(noise(t), .4) * env(t, .08, .16) + sweep(t, 200, 700, .2) * env(t, .05, .15) * .5)
t = T(.3); save("hurt", low(noise(t), .2) * env(t, .001, .05) + bell(t, 130, .1) * .7)
t = T(.3); save("shield", noise(t) * env(t, .001, .03) + low(noise(t), .15) * env(t, .01, .08) * 2)
t = T(.7); save("slam", low(noise(t), .3) * env(t, .002, .18) + sweep(t, 140, 50, .08) * env(t, .002, .12))
save("windup", notes([311, 311], .14, .07))
t = T(.4); save("snort", low(noise(t), .1) * env(t, .06, .1) * 3 + sweep(t, 90, 140, .2) * env(t, .05, .12))
t = T(.6); save("raise", sweep(t, 240, 620, .25) * env(t, .08, .2))
t = T(.7); save("gate", low(noise(t), .06) * np.minimum(1, t / .3) * np.exp(-t / .3))
save("rune", notes([392, 523, 659, 784], .06, .12)); save("gem", notes([880, 1175], .05, .06)); save("seal", notes([587, 440], .07, .07))
save("ember", notes([523, 659, 784, 1047], .08, .14)); save("gold", notes([1568, 2093], .035, .04)); save("click", notes([660], .02, .02))
x = np.zeros(int(R * .35))
for a in (0, .07, .12, .2): t = T(.05); i = int(a * R); x[i:i + len(t)] += noise(t) * env(t, .001, .006) + sweep(t, 1500, 900, .01) * env(t, .001, .01)
save("dice", x); save("buy", notes([784, 988, 1319], .05, .09))
t = T(1.1); save("surge", sweep(t, 90, 900, .5) * env(t, .3, .4) + low(noise(t), .5) * env(t, .3, .2) * .5)
t = T(1.5); save("rush", (sq(t, 98) + sq(t, 147) * .7) * np.minimum(1, t / .1) * np.exp(-t / .6))
t = T(2.0); save("boss", (sq(t, 55) + sq(t, 58.3) * .8) * np.minimum(1, t / .05) * np.exp(-t / .7) + low(noise(t), .05) * env(t, .01, .5) * 3)
save("won", notes([392, 494, 587, 784, 988], .11, .3)); save("dead", notes([330, 294, 247, 165], .22, .35))

# music: 8 bars at 128 beats a minute. Plain stand-ins with a beat, so the crowd has something to dance to.
bpm, beats = 128, 32; B = 60 / bpm; N = int(round(R * B * beats))
def lay(events):
    x = np.zeros(N)
    for at, s in events:
        i = int(at * B * R); k = min(len(s), N - i)
        if k > 0: x[i:i + k] += s[:k]
        if len(s) > k: x[:len(s) - k] += s[k:][:N]
    return x
t = T(.3); kick = sweep(t, 190, 46, .03) * env(t, .001, .09)
t = T(.22); snare = noise(t) * env(t, .001, .05) * .7 + sweep(t, 260, 170, .02) * env(t, .001, .05)
t = T(.06); hat = np.diff(noise(t), prepend=0) * env(t, .001, .012)
t = T(.2); clang = bell(t, 660, .1)
save("music_drums", lay([(b, kick) for b in range(32)] + [(b + .0, snare) for b in range(1, 32, 2)] + [(31.5, snare), (31.75, snare)]), .8)
root = [55, 55, 65.4, 49]
def pluck(f, d): t = T(d * 3); return low(sq(t, f), .18) * env(t, .004, d)
save("music_bass", lay([(b * .5, pluck(root[int(b * .5) // 8] * (2 if b % 4 == 3 else 1), .1)) for b in range(64) if b % 2 == 1 or b % 8 == 0]), .8)
save("music_hats", lay([(b * .25, hat * (1 if b % 4 == 2 else .45)) for b in range(128)] + [(b, clang * .4) for b in range(3, 32, 8)]), .6)
sc = [0, 3, 7, 10, 12, 10, 7, 3]
save("music_lead", lay([(b * .5, pluck(root[int(b * .5) // 8] * 4 * 2 ** (sc[b % 8] / 12), .09)) for b in range(64) if b % 8 not in (2, 5)]), .6)
save("music_rush", lay([(b * .25, pluck(root[int(b * .25) // 8] * 8 * 2 ** (sc[(b * 3) % 8] / 12), .045)) for b in range(128)] + [(b + .5, kick * .6) for b in range(32)]), .6)
need = json.load(open(G + "data/sounds.json"))
assert all(os.path.exists(G + f"sounds/{k}.wav") for k in need), "missing sounds"
print(len(os.listdir(G + "sounds")), "files")
