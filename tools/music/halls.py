"""RERUN: python3 tools/music/halls.py     (needs numpy, scipy, numba, ffmpeg; about 40 seconds)
Every hall after the first has a tune of its own over the same bass, drums and chords, played by its own band. Makes game/sounds/m_tune_*.mp3 and adds one cue for each to game/data/music.json."""
import json, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from score import *

# the drowned choir: long slow waves, sung under water
CHOIR_ = """^A5:6 F5:2 D5:8 | ^G5:6 E5:2 C#5:8 | ^F5:4 A5:4 D6:6 C6:2 | ^Bb5:8 A5:4 G5:4 | ^A5:6 F5:2 D5:4 F5:4 | ^G5:6 E5:2 C#5:4 E5:4 | ^Bb5:4 G5:4 Eb5:4 G5:4 | ^A5:4 C#5:3 D5:2 -:7
| ^D6:8 Bb5:4 F5:4 | ^C6:8 A5:4 F5:4 | ^Bb5:6 D6:2 G6:8 | ^E6:6 C#6:2 A5:8 | ^D6:4 F6:4 D6:4 Bb5:4 | ^E6:4 G6:4 E6:4 C6:4 | ^Eb6:8 ^C#6:4 E6:4 | ^D6:6 -:10"""
# the orangery: a squeeze box and fiddles, light on its feet, three and three and two
THORN = """^D5:2 F5:1 A5:1 ^D6:2 .A5:2 ^F5:2 .A5:2 D5:4 | ^C#5:2 E5:1 G5:1 ^A5:2 .G5:2 ^E5:2 .G5:2 C#5:4 | ^D5:2 F5:1 A5:1 ^D6:2 .E6:2 ^F6:2 .E6:2 D6:4 | ^Bb5:2 A5:1 G5:1 ^D6:2 .Bb5:2 ^A5:2 .G5:2 E5:4
| ^D5:2 F5:1 A5:1 ^D6:2 .A5:2 ^F5:2 .A5:2 D5:4 | ^C#5:2 E5:1 G5:1 ^A5:2 .Bb5:2 ^C#6:2 .Bb5:2 A5:4 | ^Eb5:2 G5:1 Bb5:1 ^Eb6:2 .D6:2 ^Bb5:2 .G5:2 Eb5:4 | ^A5:2 G5:1 E5:1 ^C#5:2 .E5:2 ^D5:2 -:6
| ^F6:3 D6:3 Bb5:2 ^F6:3 D6:3 .Bb5:2 | ^A5:3 C6:3 F6:2 ^C6:3 A5:3 .F5:2 | ^G5:3 Bb5:3 D6:2 ^G6:3 F6:3 .D6:2 | ^E6:3 C#6:3 A5:2 ^G5:3 A5:3 .C#6:2
| ^F6:3 D6:3 Bb5:2 ^F6:3 G6:3 .F6:2 | ^E6:3 C6:3 G5:2 ^E6:3 G6:3 .E6:2 | ^Eb6:3 D6:3 Bb5:2 ^C#6:3 E6:3 .A5:2 | ^D6:3 ^A5:3 ^D6:2 -:8"""
# the vault: it never comes in on the beat, and rings like ice
FROST = """-:2 ^A5:2 D6:2 F6:6 E6:4 | -:2 ^G5:2 C#6:2 E6:10 | -:2 ^A5:2 D6:2 F6:4 A6:6 | -:2 ^G6:3 F6:3 ^E6:4 C#6:4 | -:2 ^A5:2 D6:2 F6:6 E6:4 | -:2 ^G5:2 A5:2 C#6:6 E6:4 | -:2 ^G5:2 Bb5:2 Eb6:6 G6:4 | ^E6:4 C#6:4 ^D6:1 -:7
| ^D6:4 F6:4 Bb6:8 | ^A6:4 F6:4 C6:8 | ^D6:4 G6:4 Bb6:8 | ^A6:6 G6:2 E6:8 | ^F6:4 D6:4 F6:4 Bb6:4 | ^G6:4 E6:4 G6:4 C7:4 | ^Bb6:4 G6:4 ^E6:4 C#6:4 | ^D6:6 -:10"""
# the treasury: a fat man walks past his gold. Open horns and tuba
GOLD = """^D5:3 .D5:1 ^F5:3 .D5:1 ^A5:4 .A5:2 .F5:2 | ^E5:3 .E5:1 ^G5:3 .E5:1 ^C#5:4 .A4:2 .C#5:2 | ^D5:3 .D5:1 ^F5:3 .A5:1 ^D6:4 .C6:2 .A5:2 | ^Bb5:3 .A5:1 ^G5:4 ^A5:3 .G5:1 ^E5:4
| ^D5:3 .D5:1 ^F5:3 .D5:1 ^A5:4 .A5:2 .F5:2 | ^E5:3 .E5:1 ^G5:3 .A5:1 ^C#6:4 .A5:2 .G5:2 | ^Bb5:3 .G5:1 ^Eb5:3 .G5:1 ^Bb5:4 .Eb6:2 .Bb5:2 | ^A5:2 .A5:2 ^C#5:2 .E5:2 ^D5:2 -:6
| ^Bb5:6 .D6:2 ^F6:6 .D6:2 | ^C6:6 .A5:2 ^F5:6 .A5:2 | ^Bb5:6 .D6:2 ^G6:6 .F6:2 | ^E6:4 ^C#6:4 ^A5:4 ^G5:4 | ^F6:3 .F6:1 ^F6:2 .D6:2 ^Bb5:4 .D6:4 | ^E6:3 .E6:1 ^E6:2 .C6:2 ^G5:4 .C6:4 | ^Eb6:4 ^Bb5:4 ^C#6:4 ^E6:4 | ^D6:3 ^D6:3 ^D6:2 -:8"""
# the belfry: every bell in the tower, falling over each other
PEAL = """^D6:2 C6:2 A5:2 G5:2 F5:2 E5:2 D5:2 A4:2 | ^C#6:2 A5:2 G5:2 E5:2 ^C#6:2 A5:2 G5:2 C#5:2 | ^D6:2 A5:2 C6:2 F5:2 ^A5:2 E5:2 F5:2 D5:2 | ^Bb5:2 D6:2 G5:2 Bb5:2 ^E6:2 C#6:2 A5:2 G5:2
| ^F6:2 D6:2 A5:2 F5:2 ^E6:2 D6:2 A5:2 F5:2 | ^E6:2 C#6:2 A5:2 G5:2 ^G6:2 E6:2 C#6:2 A5:2 | ^G6:2 Eb6:2 Bb5:2 G5:2 ^F6:2 Eb6:2 Bb5:2 G5:2 | ^E6:2 C#6:2 A5:2 C#6:2 ^D6:2 -:6
| ^F6:2 D6:2 Bb5:2 F5:2 ^D6:2 Bb5:2 F5:2 D5:2 | ^F6:2 C6:2 A5:2 F5:2 ^C6:2 A5:2 F5:2 C5:2 | ^G6:2 D6:2 Bb5:2 G5:2 ^D6:2 Bb5:2 G5:2 D5:2 | ^A6:2 E6:2 C#6:2 A5:2 ^G6:2 E6:2 C#6:2 A5:2
| ^Bb6:2 F6:2 D6:2 Bb5:2 ^F6:2 D6:2 Bb5:2 F5:2 | ^C7:2 G6:2 E6:2 C6:2 ^G6:2 E6:2 C6:2 G5:2 | ^Bb6:2 G6:2 Eb6:2 Bb5:2 ^A6:2 G6:2 E6:2 C#6:2 | ^D6:3 ^D6:3 ^D6:2 -:8"""
dul = lambda m, L, v: damp(dulcimer(m, 1.5, v, 0), L * 1.1 + .03, .06)
ice = lambda m, L, v: damp(musicbox(m + (12 if m < 84 else 0), 2.2, v, 1), L * 1.6 + .2, .15)
tub = lambda m, L, v: damp(tubular(m, 2.4, v), L * 1.3 + .1, .10)
low = lambda b, r, fn, g: [put(b, fn(voice(chord_at(HALL, k * 16 + s), 38, 50)[0], .10, .8), k * 16 + s, g, sw(s)) for k in range(16) for s in (0, 6, 8, 14) if not quiet_bar(k * 16 + s)]

def finish(x, lift=3):
    x = duck(x, [s for s in hall_kicks() if s % 4 == 0], .10, .01, .06)
    return limit(hush(sat(comp(eq(x, ("hp", 200), ("pk", 420, -2.5, .8), ("pk", 2700, lift, .7), ("hs", 6000, 4)), -14, 2.2, .008, .11), 1.2)), .9)
def choir():
    r = rs("t_choir"); a = buf(); b = buf(); c = buf(); t = parse(CHOIR_)
    sing = lambda m, L, v: choir_note(m, round(L, 3), v, 1, 5, "o", "a", 1.10, att=.05, rel=.16, breath=.06).sum(0) * .7
    play_tune(a, t, sing, 1.0, r, 1.0, late=-10, grace=0); play_tune(b, t, ice, .42, r, jit=6)
    for s, m, l, f in t:                                      # each long note drips away in echoes
        if l >= 4:
            for k in (3, 6): put(b, ice(m if k == 3 else m - 12, .2, .6), s + k, .20 / (k / 3), sw(k))
    for k in range(16):                                       # rolling water under it
        for s in range(0, 16, 2):
            if quiet_bar(k * 16 + s): continue
            v = voice(chord_at(HALL, k * 16 + s), 62, 78); put(c, dul(v[(0, 2, 1, 3, 2, 4, 3, 1)[s // 2] % len(v)], .2, .55), k * 16 + s, .26, sw(s) + r.uniform(-4, 4))
    return finish(rev(a, .42, 2.8, lo=300) + rev(b, .45, 3.0, lo=400) + rev(c, .30, 2.2, lo=350))
def orangery():
    r = rs("t_thorn"); a = buf(); b = buf(); c = buf(); t = parse(THORN)
    box = lambda m, L, v: reeds((m, m + 12), max(.05, L), v, 1, 4200); fid = lambda m, L, v: strings(m, L, v, 1, 5, vib=20, att=.012)
    play_tune(a, t, box, .8, r, .85); play_tune(b, t, fid, .62, r, .9, late=-3); play_tune(c, t, dul, .35, r)
    for k in range(16):                                       # plucked chords off the beat
        for s in (2, 6, 10, 14):
            if quiet_bar(k * 16 + s): continue
            for i, m in enumerate(voice(chord_at(HALL, k * 16 + s), 55, 68)[:3]): put(b, strings(m, .07, .9, i, 4, short=True), k * 16 + s, .24, sw(s) + i * 3)
    return finish(rev(a, .14, 1.4, lo=350) + rev(b, .18, 1.7, lo=350) + rev(c, .16, 1.7, lo=350), 2)
def vault():
    r = rs("t_frost"); a = buf(); b = buf(); c = buf(); t = parse(FROST)
    play_tune(a, t, ice, .9, r, jit=2, grace=0); play_tune(b, t, tub, .55, r, jit=2, grace=0); play_tune(c, [(s, m - 12, l, f) for s, m, l, f in t], dul, .6, r, grace=0)
    for k in range(16):                                       # a cold sixteenth pulse that never warms up
        for s in range(16):
            if quiet_bar(k * 16 + s): continue
            v = voice(chord_at(HALL, k * 16 + s), 86, 98); put(c, damp(musicbox(v[(s * 3 + k) % len(v)], .6, .5, 2), .09), k * 16 + s, .13 if s % 4 else .20, sw(s))
        if k % 2 == 0 and k != 14: put(b, bowed(voice(chord_at(HALL, k * 16), 74, 84)[-1], 2.6, .6, k, .5, .8).sum(0) * .7, k * 16, .16)
    return finish(rev(a, .40, 3.0, lo=500) + rev(b, .36, 2.8, lo=400) + rev(c, .28, 2.4, lo=450), 2)
def treasury():
    r = rs("t_gold"); a = buf(); b = buf(); c = buf(); t = parse(GOLD)
    horn = lambda m, L, v: brass(m, L, v, False, 3, 1.15); lowh = lambda m, L, v: brass(m - 12, L, v, False, 3, .9, 1, growl=.12)
    play_tune(a, t, horn, .85, r, .82); play_tune(b, t, lowh, .55, r, .8, late=5)
    third = [(s, max(q for q in voice(chord_at(HALL, s), m - 10, m - 3)), l, f) for s, m, l, f in t if "^" in f]
    play_tune(b, third, horn, .38, r, .8, late=4); low(b, r, lambda m, L, v: tuba(m + 12, L, v), .42)
    for s, m, l, f in t:                                      # coins
        if l >= 3:
            for k in range(3): put(c, damp(musicbox(voice(chord_at(HALL, s), 90, 102)[(k + int(s)) % 3], .8, .7, k), .10), s + k + 1, .20, r.uniform(-8, 8))
    return finish(rev(a, .18, 1.8, lo=300) + rev(b, .16, 1.7, lo=250) + rev(c, .30, 2.0, lo=600), 2)
def belfry():
    r = rs("t_peal"); a = buf(); b = buf(); c = buf(); t = parse(PEAL)
    play_tune(a, t, bz, .85, r, jit=2, grace=0); play_tune(b, t, tub, .60, r, jit=3, grace=0)
    lead = [(k * 16 + s, voice(chord_at(HALL, k * 16 + s), 57, 69)[i], l, "^") for k in range(16) for s, i, l in ((0, 0, 6), (6, 1, 2), (8, 2, 6), (14, 1, 2)) if not quiet_bar(k * 16 + s)]
    play_tune(c, lead, lambda m, L, v: snarl(m, L, v), .62, r, .9, grace=0)
    for k in range(0, 16, 2): put(b, damp(bell(hz((50, 50, 50, 51, 46, 43, 46, 50)[k // 2]), 4.5, 1.5, 2.0, .35, 1.0, v=5), 3.4, .4), k * 16, .5)
    return finish(rev(a, .28, 2.4, lo=350) + rev(b, .32, 2.6, lo=350) + rev(c, .14, 1.6, lo=300), 3)

HALLS = ["choir", "orangery", "vault", "treasury", "belfry"]
def make(h):
    from scipy.signal import resample
    x = globals()[h](); x = eq(x, ("hp", 22, 1)); x = x - x.mean(-1, keepdims=True)
    import render
    return h, x * render.PEAK / np.abs(resample(x, x.shape[-1] * 2)).max()

if __name__ == "__main__":
    import meter, render
    path = os.path.join(render.GAME, "data/music.json"); J = json.load(open(path)); hall = J["cues"]["hall"]["layers"]
    with ProcessPoolExecutor(4) as ex, tempfile.TemporaryDirectory() as d:
        old = ex.submit(render.layer, "hall_tune"); res = dict(ex.map(make, sys.argv[1:] or HALLS)); base = meter.lufs(np.stack([old.result()] * 2))
        for h, x in res.items():
            f = f"m_tune_{h}"; print(f, render.encode((f, x, d))[1]); L = []
            for l in hall:
                l = dict(l)
                if l["file"] == "m_hall_tune": l.update(file=f, db=round(l["db"] + base - meter.lufs(np.stack([x] * 2)), 1), plays="11001101")
                elif l["file"] == "m_hall_tune2": l["plays"] = "00110010"
                L.append(l)
            J["cues"]["hall_" + h] = {"layers": L}; print(h, L[3]["db"])
    cues = ",\n".join('  "%s": {"layers": [\n%s]}' % (c, ",\n".join("    " + json.dumps(l) for l in v["layers"])) for c, v in J["cues"].items())
    open(path, "w").write('{"bpm": 120, "beats": 64, "pre": 1.0, "cues": {\n%s\n}}\n' % cues)
