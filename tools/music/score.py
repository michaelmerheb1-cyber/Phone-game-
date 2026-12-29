"""The tunes and the arrangement. Lengths are in 16ths, one text line per bar.
~ before a note = a quick klezmer grace note from below, ^ = accent, . = short, - = silence."""
from synth import *

# THE HOOK. One rhythm (3+3+2+2+2+4) you can hum after one pass, with holes at the end of the phrases where the crowd stomps.
A1 = "A4:3 D5:3 C#5:2 D5:2 E5:2 ^F5:4 | E5:3 ~F5:3 E5:2 C#5:2 Bb4:2 ^A4:4 | A4:3 D5:3 C#5:2 D5:2 F5:2 ^A5:4 | G5:3 ~F5:3 E5:2 ^D5:4 -:4"
A2 = "A4:3 D5:3 C#5:2 D5:2 E5:2 ^F5:4 | E5:3 ~F5:3 E5:2 C#5:2 Bb4:2 ^A4:4 | D5:3 F5:3 E5:2 F5:2 G5:2 ^A5:4 | ^Bb5:3 ~A5:3 C#5:2 ^D5:4 -:4"
B = "^G5:2 .G5:2 ~G5:4 F5:2 Eb5:2 D5:4 | ^F5:2 .F5:2 ~F5:4 E5:2 D5:2 C#5:4 | ^Eb5:2 .Eb5:2 ~Eb5:4 D5:2 C5:2 Bb4:4 | A4:2 C#5:2 E5:2 G5:2 ^Bb5:2 A5:2 G5:2 E5:2"
A3 = "A4:3 D5:3 C#5:2 D5:2 E5:2 ^F5:4 | E5:3 ~F5:3 E5:2 C#5:2 Bb4:2 ^A4:4 | ^A5:3 Bb5:3 A5:2 G5:2 F5:2 E5:4 | F5:3 E5:3 ^D5:4 -:6"
HOOK = " | ".join([A1, A2, B, A3])
# second voice, a sixth or third under the last time round
HARM = "F4:3 F4:3 E4:2 F4:2 G4:2 A4:4 | G4:3 A4:3 G4:2 E4:2 E4:2 C#4:4 | F5:3 G5:3 F5:2 E5:2 D5:2 C#5:4 | A4:3 G4:3 F4:4 -:6"
CH = {"Dm": "D F A", "A7": "C# E G A", "Gm": "D G Bb", "Eb": "Eb G Bb", "Bb": "D F Bb", "F": "C F A"}
# chords of the hall: (step in bar, name)
HALL = [[(0, "Dm")], [(0, "A7")], [(0, "Dm")], [(0, "Gm"), (6, "A7"), (8, "Dm")], [(0, "Dm")], [(0, "A7")], [(0, "Dm")], [(0, "Gm"), (6, "A7"), (8, "Dm")],
        [(0, "Gm")], [(0, "Dm"), (12, "A7")], [(0, "Eb")], [(0, "A7")], [(0, "Dm")], [(0, "A7")], [(0, "Gm"), (8, "A7")], [(0, "Dm")]]


def parse(text, bar0=0, shift=0):
    out = []
    for b, line in enumerate(text.split("|")):
        s = 0.0
        for tok in line.split():
            n, l = tok.split(":"); l = float(l); fl = ""
            while n[0] in "~^.": fl += n[0]; n = n[1:]
            if n != "-": out.append(((bar0 + b) * 16 + s, midi(n) + shift, l, fl))
            s += l
        assert abs(s - 16) < 1e-6, (b, line, s)
    return out
def chord_at(prog, step):
    b = prog[int(step // 16) % len(prog)]; s = step % 16; return [c for q, c in b if q <= s][-1]
def voice(name, lo, hi):
    pc = [midi(x + "0") % 12 for x in CH[name].split()]; return tuple(m for m in range(lo, hi + 1) if m % 12 in pc)
SW = 9.0                                    # late 16ths, in ms: the swagger
def sw(s): return SW if s % 2 == 1 else 0.0


# ---------------------------------------------------------------- HALL
def hall_kicks():
    k = []
    for b in range(16):
        k += [b * 16 + s for s in {3: (0, 4, 8, 12, 14), 7: (0, 4, 8), 11: (0, 4, 8, 12, 14), 15: (0, 4)}.get(b, (0, 4, 8, 12))]
        if b % 2 == 1 and b not in (3, 7, 11, 15): k.append(b * 16 + 11)
    return k

def hall_pulse():
    r = rs("hall_pulse"); d = buf(); room = buf(); bs = buf()
    for s in hall_kicks():
        g = 1.0 if s % 4 == 0 else .62
        put(d, kick(v=int(s) % 4), s, g * r.uniform(.96, 1))
    # frame drum: the dance step, in twos with an answer
    P1 = ((0, "dum", .55), (3, "tek", .8), (5, "ka", .32), (6, "dum", .75), (8, "ka", .3), (10, "tek", .85), (11, "ka", .4), (13, "ka", .35), (14, "tek", .6))
    P2 = ((0, "dum", .55), (3, "tek", .8), (4, "ka", .3), (6, "dum", .8), (9, "ka", .4), (10, "tek", .85), (12, "dum", .5), (13, "tek", .5), (14, "tek", .7), (15, "ka", .45))
    FILL = ((0, "dum", .6), (2, "ka", .4), (3, "tek", .85), (5, "ka", .4), (6, "dum", .8), (8, "tek", .8), (9, "ka", .5), (10, "tek", .8))
    for b in range(16):
        p = FILL if b in (3, 7, 15) else (P2 if b % 2 else P1)
        if b == 11: p = tuple((s, "tek" if s % 3 == 0 else "ka", .35 + .045 * s) for s in range(16))      # roll up into the last round
        if b == 15: p = ((0, "dum", .6), (3, "tek", .8), (6, "dum", .8), (8, "tek", .8))
        for s, k, g in p: put(d, frame(k, int(r.integers(4))), b * 16 + s, g * r.uniform(.85, 1.1) * .80, sw(s) + r.uniform(-3, 3))
        # the crowd's feet
        st = {3: ((4, .8), (12, 1), (14, .9)), 7: ((4, .8), (12, 1), (13, .7), (14, 1)), 11: ((4, .8), (8, .7), (12, .9), (14, 1)), 15: ((4, .85), (8, 1.0), (14, .8), (15, .55))}.get(b, ((4, .8), (12, .85)))
        for s, g in st: put(room, stomp(int(r.integers(5)), 18), b * 16 + s, g * .75)
    # smallest possible bass: answers the kick, says what chord it is
    ROOT = {"Dm": 38, "A7": 33, "Gm": 31, "Eb": 39}
    for b in range(16):
        for s, o, l, g in ((2, 0, 1.6, .75), (6, 12, 1.2, .8), (10, 0, 1.6, .7), (14, 12 if b % 2 else 7, 1.4, .8)):
            if (b in (3, 7) and s > 9) or (b == 15 and s > 5): continue
            m = ROOT[chord_at(HALL, b * 16 + s)] + o
            put(bs, synbass(m + (12 if m < 36 else 0), l * .125, .8, 0, 1.0, 1500), b * 16 + s, g * .55)
    for s, g in ((0, .16), (128, .2), (240 - 0, .0)):
        if g: put(room, bell(hz(50), 6, 2.0, 1.4, .1, .8, v=3), s, g)
    x = d + rev(duck(bs, hall_kicks(), .35), .06, 1.2) + rev(room, .34, 1.9) + rev(d, .16, 1.5, lo=260) - d
    x = eq(x, ("hp", 32), ("ls", 90, -1.5), ("pk", 260, 2, .8), ("pk", 1500, 4.5, .6), ("hs", 4500, 5))
    return limit(sat(comp(x, -12, 2.2, .012, .1), 1.25), .92)

BASS = """D2:3 .D2:1 F2:2 .E2:2 A2:4 .F2:2 .E2:2 | C#2:3 .C#2:1 E2:2 .A2:2 G2:4 .E2:2 .C#2:2 | D2:3 .D2:1 F2:2 .G2:2 A2:4 .C3:2 .A2:2 | G2:3 G2:3 A2:2 D2:4 ^D2:2 ^D2:2
| D2:3 .D2:1 F2:2 .E2:2 A2:4 .D3:2 .A2:2 | A2:3 .A2:1 G2:2 .E2:2 C#2:4 .E2:2 .A2:2 | D2:3 .D2:1 A2:2 .D2:2 F2:4 .E2:2 .F2:2 | G2:3 G2:3 A2:2 D3:4 ^D2:1 D2:1 ^D2:2
| G2:2 .G2:2 D3:2 .G2:2 Bb2:4 .A2:2 .G2:2 | D2:2 .D2:2 A2:2 .D2:2 F2:4 .E2:2 .C#2:2 | Eb2:2 .Eb2:2 Bb2:2 .Eb2:2 G2:4 .F2:2 .Eb2:2 | A2:2 .A2:2 .G2:2 .F2:2 .E2:2 .D2:2 .C#2:2 .A1:2
| D2:3 .D2:1 F2:2 .E2:2 A2:4 .F2:2 .E2:2 | C#2:3 .C#2:1 E2:2 .A2:2 G2:4 .E2:2 .C#2:2 | G2:3 G2:3 D3:2 A2:4 .A2:2 .C#3:2 | D3:3 A2:3 ^D2:4 -:6"""
def hall_bass():
    r = rs("hall_bass"); tb = buf(); sy = buf(); st = buf()
    for s, m, l, f in parse(BASS):
        L = (l * .52 if "." in f else l * .86) * .125; v = min(1, (.95 if "^" in f or s % 16 == 0 else .78) * r.uniform(.93, 1.04)); v = round(v, 2)
        put(tb, tuba(m, L, v, int(r.integers(2))), s, .8, sw(s) - 3)
        put(sy, synbass(m, L, v, 0, 1.1, 1100, .8), s, .55)
        if l >= 2 and "." not in f: put(st, strings(m + 12, L, round(v * .8, 2), 0, 4, short=l < 4, dark=.7), s, .42, 4)
    k = hall_kicks(); lowb = duck(sy + .6 * eq(tb, ("lp", 160)), k, .55, .03, .11) + duck(eq(tb, ("hp", 120, 1)), k, .22, .02, .08)
    x = rev(lowb, .10, 1.4, lo=250) + rev(st, .22, 1.9)
    x = eq(x, ("hp", 36), ("pk", 95, 1.5, .8), ("pk", 300, -1.5, .9), ("pk", 850, 2, .7), ("hs", 4000, -2))
    return limit(sat(comp(x, -14, 2.5, .012, .12), 1.3), .9)

def hall_clap():
    r = rs("hall_clap"); c = buf(); a = buf(); h = buf(); ch = buf()
    for b in range(16):
        mid = 8 <= b < 12
        cl = {3: ((4, 1), (12, 1), (14, .95)), 7: ((4, 1), (12, 1), (13, .6), (14, 1)), 11: tuple((s, .45 + .04 * s) for s in (4, 8, 10, 12, 13, 14, 15)), 15: ((4, 1), (8, 1))}.get(b, ((4, 1), (12, 1)) if not mid else ((4, 1), (7, .5), (12, 1), (15, .45)))
        for s, g in cl: put(c, clap(int(r.integers(6)), 11), b * 16 + s, g * 1.0, r.uniform(-1, 3))
        for s in range(16):
            if b == 15 and s > 8: continue
            put(h, shaker(int(r.integers(6))), b * 16 + s, (.42 if s % 4 == 2 else .16 if s % 2 else .24) * r.uniform(.8, 1.15), sw(s) - 12)
            if s % 4 == 2: put(h, hat(int(r.integers(4)), .03, open_=(s == 14 and b % 2 == 1)), b * 16 + s, .26 * r.uniform(.85, 1.1))
            if s % 4 == 0 and b >= 4: put(h, hat(int(r.integers(4)), .012), b * 16 + s, .10)
        # accordion pushes: always between the kicks
        for s in (2, 6, 10, 14):
            if (b in (3, 7) and s > 9) or (b == 15 and s > 6): continue
            n = chord_at(HALL, b * 16 + s); long_ = (s == 14 and b % 4 == 1)
            put(a, reeds(voice(n, 57, 68), .17 if long_ else .085, .9, s % 3), b * 16 + s, (.62 if s in (6, 14) else .5) * r.uniform(.92, 1.05), r.uniform(-2, 3))
            if mid and s in (6, 14): put(a, reeds(voice(n, 57, 68), .05, .7, 1), b * 16 + s + 1, .38, sw(1))
        # rib bones clacking 3+3+2, busier in the middle
        for s, g in ((0, .5), (3, .8), (6, .9), (8, .4), (11, .8), (14, .7)) if (b % 4 == 2 or mid) and b != 11 else ():
            put(h, bone(int(r.integers(5)), 1450 if s % 8 < 6 else 1150), b * 16 + s, .30 * g, sw(s) + r.uniform(-3, 3))
        if b % 2 == 1 and b != 15: put(ch, chain(b % 5), b * 16 + 12, .30)
    put(ch, chain(7, 26, .5), 15 * 16 + 9, .34)
    for s, g in ((62, .16), (126, .34), (248, .38)): put(c, hey(int(s) % 7, 18, 62, 10., 1.25, .24, .5), s, g)       # the dancers join in
    x = rev(c, .26, 1.5, lo=350) + rev(a, .15, 1.5, lo=350) + rev(h, .10, 1.2, lo=600) + rev(ch, .3, 2.0, lo=600)
    x = eq(x, ("hp", 170), ("pk", 560, -2.5, .8), ("pk", 1300, 1.5, .8), ("hs", 6500, 3.5))
    return limit(ride(sat(comp(x, -16, 2, .01, .09), 1.2), -1.5, 0, 0, .5), .9)

def damp(x, t, rel=.045):
    """a hand on the string: stops a note ringing into the next one"""
    i = int(t * SR)
    if i >= x.shape[-1]: return x
    y = x[..., :i + int(rel * 6 * SR)].copy(); y[..., i:] *= np.exp(-np.arange(y.shape[-1] - i) / SR / rel); return y
def play_tune(b, notes, fn, gain, r, legato=.92, late=0.0, grace=1.0, jit=3.0):
    for s, m, l, f in notes:
        v = round(min(1, (.92 if "^" in f else .74 if "." not in f else .66) * r.uniform(.94, 1.05)), 2)
        if "~" in f and grace:
            g = m - 1 if (m - 1) % 12 in (1, 4, 6, 9, 10, 3) else m - 2
            put(b, fn(g, .055, round(v * .8, 2)), s, gain * .7 * grace, late - 52)
        L = l * .125 * (legato if "." not in f else .45)
        put(b, fn(m, round(L, 3), v), s, gain, late + sw(s) + r.uniform(-jit, jit))

def hall_tune():
    r = rs("hall_tune"); pl = buf(); mb = buf(); br = buf(); lead = buf(); T_ = parse(HOOK)
    dul = lambda m, L, v: damp(dulcimer(m, 1.7, v, 0), L * 1.12 + .03, .06); box = lambda m, L, v: damp(musicbox(m + 12, 1.6, v, 0), L * 1.05, .05)
    pl_ = buf(); play_tune(pl_, T_, dul, 1.0, r); pl += eq(pl_, ("pk", 620, 3.5, .5)); play_tune(mb, T_, box, .20, r, late=2, jit=2)
    A = lambda lo, hi: [q for q in T_ if lo * 16 <= q[0] < hi * 16]
    # dulcimer roll: soft re-strikes inside long notes keep the tune shimmering
    for s, m, l, f in T_:
        if l == 4 and s < 240:
            for k, g in ((1, .28), (2, .4), (3, .24)): put(pl, dulcimer(m if k != 2 else m - 12, 1.2, .5, k), s + k, g * .8, sw(k) + r.uniform(-4, 4))
    # muted brass: only punctuates first, then joins, then leads the middle part
    mut = lambda m, L, v: brass(m, L, v, True, 2); ope = lambda m, L, v: brass(m, L, v, False, 3, .85)
    for bar, seq_ in ((0, ((12, 65), (14, 69))), (1, ((12, 57), (14, 61))), (2, ((12, 69), (14, 65)))):
        for s, m in seq_: put(br, brass(m, .10, .8, True, 2), bar * 16 + s, .34)
    play_tune(br, A(4, 8), mut, .46, r, .85, late=4)
    play_tune(lead, A(8, 12), ope, .60, r, .84, late=2)
    play_tune(lead, A(12, 16), ope, .50, r, .84, late=2)
    play_tune(br, parse(HARM, 12), mut, .40, r, .85, late=5)
    # music box answers in the gaps of the middle part
    for bar, run in ((8, "D6 G6 Bb6 G6"), (9, "C#6 E6 A6 E6"), (10, "Bb5 Eb6 G6 Eb6")):
        for i, n in enumerate(run.split()): put(mb, damp(musicbox(midi(n), 1.5, .8, 1), .16), bar * 16 + 12 + i, .30, sw(i))
    # and a counter line above the second round
    for bar, run in ((4, "F6 - A6 - F6 - D6 -"), (5, "E6 - G6 - E6 - C#6 -"), (6, "F6 - A6 - D7 - A6 -"), (12, "F6 A6 D6 A6 F6 A6 D6 A6"), (13, "E6 G6 C#6 G6 E6 G6 C#6 G6")):
        q = run.split()
        for i, n in enumerate(q):
            if n != "-": put(mb, damp(musicbox(midi(n), 1.3, .6, 2), .13), bar * 16 + i * 2 + 1, .13, SW)
    for i, n in enumerate("D5 A5 D6 F6 A6 D7".split()): put(mb, musicbox(midi(n), 2.0, .7, 1), 15 * 16 + 10 + i, .22 + .02 * i, sw(i))   # the breath: box alone climbs back
    x = rev(pl, .20, 1.9, lo=300) + rev(mb, .30, 2.4, lo=400) + rev(br, .24, 2.0, lo=300) + rev(lead, .22, 2.0, lo=300)
    x = duck(x, [s for s in hall_kicks() if s % 4 == 0], .12, .01, .07)
    x = eq(x, ("hp", 190), ("pk", 420, -1.5, .8), ("pk", 2400, 2, .8), ("hs", 6500, 3.5))
    return limit(ride(sat(comp(x, -15, 2.2, .01, .12), 1.2), -1.5, -.5, .3, 1.2), .9)

CHOIR = [  # bass, baritone, tenor, high voices ; long notes, moving against the tune
 "D2:16 | C#2:16 | D2:8 F2:8 | G2:8 D2:4 -:4 | D2:16 | A2:8 C#2:8 | D2:8 F2:8 | G2:6 A2:2 D2:4 -:4 | G2:16 | D2:12 C#2:4 | Eb2:16 | A2:8 A2:8 | D2:16 | C#2:16 | G2:8 A2:8 | D2:10 -:6",
 "A2:16 | G2:8 A2:8 | A2:8 C3:8 | Bb2:6 C#3:2 A2:4 -:4 | A2:8 F3:8 | E3:8 G3:8 | F3:8 D3:8 | D3:6 E3:2 F3:4 -:4 | D3:8 Bb2:8 | A2:12 A2:4 | Bb2:8 G2:8 | C#3:8 E3:8 | A2:8 F3:8 | E3:8 G3:8 | D3:8 E3:8 | A2:10 -:6",
 "D3:8 F3:8 | E3:8 C#3:8 | D3:8 A3:8 | Bb3:6 G3:2 F3:4 -:4 | F3:8 A3:8 | A3:8 Bb3:4 A3:4 | A3:8 F3:8 | G3:6 G3:2 A3:4 -:4 | Bb3:8 G3:8 | F3:8 A3:4 E3:4 | G3:8 Eb3:8 | E3:8 G3:8 | F3:8 A3:8 | A3:8 C#4:8 | G3:8 C#4:8 | F3:10 -:6",
 "-:16 | -:16 | -:16 | -:8 A3:4 -:4 | -:16 | C#4:8 E4:8 | D4:8 F4:8 | G4:6 E4:2 D4:4 -:4 | D4:8 G4:4 Bb4:4 | A4:12 E4:4 | G4:8 Bb4:4 G4:4 | A4:8 C#5:8 | D5:8 A4:8 | G4:8 E4:8 | D5:8 A4:8 | D5:10 -:6"]
def hall_choir():
    c = buf(2); s2 = buf(2); r = rs("hall_choir")
    vows = [("o", "o"), ("o", "a"), ("o", "a"), ("a", "o")]
    for vi, line in enumerate(CHOIR):
        for s, m, l, f in parse(line):
            g = (.85, .8, .8, .62)[vi] * (1.12 if 128 <= s < 192 else 1.0) * (.8 if s < 64 else 1)
            v1, v2 = vows[(int(s) // 32) % 4]
            if s >= 128: v1, v2 = "a", "a"
            put(c, choir_note(m, l * .125 - .02, 1.0, vi, 6 if vi < 3 else 5, v1, v2, 1.0 if vi < 3 else 1.14, att=.07, rel=.13, pan=((-.5, .5), (-.9, .3), (-.3, .9), (-.8, .8))[vi]), s, g * .5, -25)
            if vi >= 1 and s >= 64:           # strings double the upper parts from the second round
                put(s2, strings(m + 12, round(l * .125, 3), .6, vi, 5, dark=.75), s, .20 if vi < 3 else .24, -20, pan=(0, -.6, .6, .1)[vi])
    # the monks grunt with the stomps
    for s, g in ((60, .8), (62, .8), (124, .8), (126, .9), (232, .0), (248 - 0, .9)):
        for m in (38, 45, 50):
            if g: put(c, choir_note(m, .13, 1.0, m, 6, "o", "a", att=.012, rel=.05, breath=.08), s, g * .55)
    for s, g in ((0, .30), (128, .40), (192, .32)): put(s2, bell(hz(62), 5.5, 1.7, 1.8, .15, .9, v=5), s, g * .55, pan=.25)
    # quick violin sparks near the end of the middle part
    for i, n in enumerate("A4 C#5 E5 G5 A5 Bb5 A5 G5 E5 G5 A5 Bb5 C#6 Bb5 A5 G5".split()): put(s2, strings(midi(n), .09, .7, 0, 4, short=True), 11 * 16 + i, .10 + .012 * i, sw(i), pan=-.5)
    x = rev(c, .42, 2.7, lo=220) + rev(s2, .34, 2.6, lo=300)
    x = duck(x, hall_kicks(), .38, .03, .14)
    x = eq(x, ("hp", 100), ("pk", 240, -4, .7), ("pk", 620, -3, .9), ("pk", 1300, 3.5, .8), ("pk", 2800, 5.5, .7), ("hs", 6000, 3))
    return limit(ride(sat(comp(x, -16, 2, .03, .2), 1.1), -3, -1, 0, 1.2), .9)


# ---------------------------------------------------------------- RUSH: the hall runs
RUSH = [[(0, "Dm")], [(0, "Dm")], [(0, "Eb")], [(0, "A7")], [(0, "Dm")], [(0, "Dm")], [(0, "Gm")], [(0, "A7")],
        [(0, "Gm")], [(0, "Dm"), (12, "A7")], [(0, "Eb")], [(0, "A7")], [(0, "Dm")], [(0, "Dm")], [(0, "Eb"), (8, "A7")], [(0, "Dm")]]
RIFF = """^D4:3 ^A4:3 G#4:2 A4:2 F4:2 ^D4:4 | ^D4:3 ^A4:3 G#4:2 .A4:1 .Bb4:1 A4:2 ^F4:4 | ^Eb4:3 ^Bb4:3 A4:2 Bb4:2 G4:2 ^Eb4:4 | C#4:2 E4:2 G4:2 ^Bb4:2 A4:2 .G4:1 .E4:1 ^A4:2 ^A4:2
| ^D4:3 ^A4:3 G#4:2 A4:2 F4:2 ^D4:4 | ^D4:3 ^A4:3 G#4:2 .A4:1 .Bb4:1 A4:2 ^F4:4 | ^G4:3 ^D5:3 C#5:2 D5:2 Bb4:2 ^G4:4 | ^A4:2 C#5:2 E5:2 C#5:2 Bb4:2 A4:2 ^A4:2 ^A4:2
| ^G4:2 .G4:2 ~G4:4 F4:2 Eb4:2 D4:4 | ^F4:2 .F4:2 ~F4:4 E4:2 D4:2 C#4:4 | ^Eb4:2 .Eb4:2 ~Eb4:4 D4:2 C4:2 Bb3:4 | A3:2 C#4:2 E4:2 G4:2 ^Bb4:2 A4:2 C#5:2 E5:2
| ^D4:3 ^A4:3 G#4:2 A4:2 F4:2 ^D4:4 | ^D4:3 ^A4:3 G#4:2 .A4:1 .Bb4:1 A4:2 ^F4:4 | ^Eb5:3 D5:3 Bb4:2 ^A4:2 G4:2 E4:2 C#4:2 | ^D4:3 ^D4:3 ^D4:4 -:6"""
def rush_kicks():
    k = []
    for b in range(16):
        k += [b * 16 + s for s in ((0, 4, 8, 12) if b < 15 else (0, 3, 6))]
        if b % 2 == 1 and b != 15: k += [b * 16 + 7, b * 16 + 15]
    return k
def rush_drive():
    r = rs("rush_drive"); d = buf(); sn = buf(); h = buf(); bs = buf()
    for s in rush_kicks(): put(d, kick(55., 210., .3, .09, 3.0, .6, s % 4), s, 1.0 if s % 4 == 0 else .7)
    for b in range(16):
        fill = b % 4 == 3
        for s in (2, 6, 10, 14):
            if (fill and s > 7) or (b == 15 and s > 5): continue
            put(sn, snare(int(r.integers(4)), 190, 1.0, .06), b * 16 + s, .72 if s % 8 == 6 else .6)
            put(sn, clap(int(r.integers(6)), 8), b * 16 + s, .30)
        if fill and b != 15:
            for i, s in enumerate(range(8, 16)): put(sn, tom((165, 165, 139, 139, 110, 110, 92, 92)[i], i % 2), b * 16 + s, .7 + .03 * i); put(sn, snare(i % 4, 200, .8, .04), b * 16 + s, .16 + .05 * i)
        for s, g in (((4, .8), (12, 1.)) if b != 15 else ((0, 1.), (3, 1.), (6, 1.0))): put(sn, stomp(int(r.integers(5)), 16), b * 16 + s, .5 * g)
        for s in range(16):
            if b == 15 and s > 6: break
            put(h, hat(int(r.integers(4)), .018), b * 16 + s, (.34 if s % 4 == 2 else .15 if s % 2 else .22) * r.uniform(.85, 1.1), sw(s) * .6)
        if 8 <= b < 12:
            for s in (1, 3, 5, 7, 9, 11, 13, 15): put(h, frame("tek", s % 4), b * 16 + s, .22 * r.uniform(.7, 1.1), 4)
        ch = lambda s: {"Dm": 38, "A7": 33, "Gm": 31, "Eb": 39}[chord_at(RUSH, b * 16 + s)]
        for s, o, l in ((0, 0, .9), (2, 12, .8), (3, 0, .8), (4, 0, .9), (6, 12, .8), (7, 0, .8), (8, 0, .9), (10, 12, .8), (11, 0, .8), (12, 0, .9), (14, 7, .8), (15, 12, .8)) if b != 15 else ((0, 0, 2.6), (3, 0, 2.6), (6, 0, 4)):
            put(bs, synbass(ch(s) + o + (12 if ch(s) + o < 33 else 0), l * .125, .95 if s % 4 == 0 else .8, 0, 2.6, 2600, .5), b * 16 + s, .62, sw(s) * .5)
    for b, g in ((0, .5), (8, .5), (12, .4)): put(h, crash(b % 3), b * 16, g)
    put(h, chain(3, 26, .5), 15 * 16 + 9, .4)
    low_ = duck(eq(bs, ("hp", 45), ("pk", 900, 4, .7), ("lp", 5000, 1)), [k for k in rush_kicks()], .6, .02, .07)
    x = d * .95 + rev(sn, .14, 1.1, lo=350) + rev(h, .10, 1.2, lo=600) + rev(low_, .05, 1.0, lo=300)
    x = eq(x, ("hp", 32), ("pk", 320, -2, .8), ("hs", 6000, 2))
    return limit(sat(comp(x, -10, 2.5, .01, .08), 1.4), .92)
def rush_riff():
    r = rs("rush_riff"); br = buf(); og = buf(); q = parse(RIFF)
    play_tune(br, q, lambda m, L, v: brass(m, L, v, False, 3, 1.15, growl=.25, vib=8), .8, r, .8, late=0, jit=3)
    play_tune(br, q, lambda m, L, v: brass(m - 12, L, v, False, 2, 1.0, 1, growl=.3, vib=5), .55, r, .8, late=3, jit=3)
    for s, m, l, f in q:
        L = l * .125 * .82
        put(og, organ(m - 12, L, .9), s, .42, sw(s)); put(og, organ(m - 5 if (m - 5) % 12 in (0, 2, 3, 5, 7, 9, 10, 4) else m - 12, L, .7, 1), s, .22, sw(s))
        if l == 4 and s < 240 and s % 32 >= 16:            # chattering answer on the long notes
            for k in (1, 2, 3): put(br, brass(m + (0, 0, 0, 0)[k], .07, .7, True, 2), s + k, .42, sw(k))
    for b in range(16):                                     # organ stabs between the beats
        for s in (2, 6, 10, 14):
            if b == 15 and s > 5: continue
            for m in voice(chord_at(RUSH, b * 16 + s), 62, 73): put(og, organ(m, .07, .7, 2), b * 16 + s, .10)
    og = sat(og * 2.2, 2.0) * .55
    x = rev(br, .16, 1.6, lo=350) + rev(og, .12, 1.4, lo=350)
    x = duck(x, [s for s in rush_kicks() if s % 4 == 0], .18, .01, .06)
    x = eq(x, ("hp", 130), ("pk", 350, -2, .8), ("pk", 1800, 2, .7), ("hs", 7000, 1))
    return limit(ride(sat(comp(x, -13, 2.5, .008, .1), 1.5), -.5, 0, -1.5, 1), .9)
BELLS = """D5:8 A5:8 | D5:8 F5:8 | Eb5:8 Bb5:8 | A5:8 C#5:8 | ^A4:3 D5:3 C#5:2 D5:2 E5:2 ^F5:4 | A4:3 D5:3 C#5:2 D5:2 F5:2 ^A5:4 | ^Bb5:3 A5:3 G5:2 F5:2 D5:2 ^G5:4 | ^A5:3 G5:3 E5:2 C#5:2 E5:2 ^A5:4
| G5:4 G5:4 Bb5:4 D5:4 | F5:4 F5:4 A5:4 E5:4 | Eb5:4 Eb5:4 G5:4 Bb5:4 | A5:4 C#5:4 E5:4 A5:4 | ^A4:3 D5:3 C#5:2 D5:2 E5:2 ^F5:4 | A4:3 D5:3 C#5:2 D5:2 F5:2 ^A5:4 | ^Bb5:3 Bb5:3 G5:2 ^A5:2 G5:2 E5:4 | ^D5:3 ^D5:3 ^D5:10"""
def rush_high():
    r = rs("rush_high"); tb = buf(); hy = buf(); rz = buf(); mb = buf(); q = parse(BELLS)
    for s, m, l, f in q:
        put(tb, damp(tubular(m, 2.6, .9 if "^" in f else .75), max(.25, l * .15), .12), s, .62, sw(s)); put(mb, damp(musicbox(m + 12, 1.4, .8), l * .13), s, .22, sw(s))
        if 64 <= s < 128 or s >= 192: put(mb, strings(m + 12, l * .115, .8, 0, 5, short=l < 3), s, .30, sw(s))
    for b in range(15):
        ch = voice(chord_at(RUSH, b * 16), 81, 93)
        for s in range(16):
            if b % 4 != 3 and s % 4 != 0: put(mb, musicbox(ch[(s * 3 + b) % len(ch)], .7, .6, 3), b * 16 + s, .10 * r.uniform(.7, 1.1), sw(s))
    for b in (3, 7, 11, 15):
        for s in (4, 12): put(hy, hey((b + s) % 5, 16, 57, 9., 1.06, .27, .4), b * 16 + s, 1.0 if s == 12 else .85); put(hy, hey(5 + s % 3, 8, 69, 9., 1.3, .22, .4), b * 16 + s, .5)
    for b, l, g in ((3, .5, .3), (7, 1, .5), (11, 1, .5), (15, .375, .4)): put(rz, sweepnoise(l * 2, 500, 9000, b), (b + 1) * 16 - l * 16, g)
    for b in (0, 8): put(rz, sweepnoise(1.4, 6000, 400, b, up=False), b * 16, .35)
    x = rev(tb, .3, 2.2, lo=350) + rev(mb, .25, 2.0, lo=400) + rev(hy, .28, 1.6, lo=350) + rev(rz, .2, 1.8, lo=400)
    x = eq(x, ("hp", 220), ("pk", 3000, 1.5, .8), ("hs", 8000, 1.5))
    return limit(ride(sat(comp(x, -14, 2.2, .008, .12), 1.2), -1, 0, -1.5, 1.5), .9)


# ---------------------------------------------------------------- BOSS: half the speed, twice the size
BOSS = [[(0, "Dm")], [(0, "Dm")], [(0, "Eb")], [(0, "A7")], [(0, "Dm")], [(0, "Bb")], [(0, "Gm")], [(0, "A7")]] + HALL[8:]
def boss_hits(): return [b * 16 + s for b in range(16) for s in ((0, 6) if b % 2 == 0 else (0, 6, 10)) if not (b == 15 and s > 3)] + [15 * 16 + 6]
def boss_drums():
    r = rs("boss_drums"); g_ = buf(); an = buf(); sm = buf()
    for s in boss_hits():
        a = 1.0 if s % 16 == 0 else .62
        put(g_, giant(s % 3), s, a); put(g_, kick(55., 230., .3, .08, 3., .7), s, a * .55); put(sm, stomp(s % 5, 22, .009), s, .4 * a)
    for b in range(16):
        put(an, anvil(b % 3, 1174.7, .4), b * 16 + 8, .62 if b != 15 else .8); put(g_, snare(b % 4, 150, 1.0, .13), b * 16 + 8, .7); put(sm, stomp(b % 5, 24, .010), b * 16 + 8, .8); put(sm, clap(b % 5, 14, .011), b * 16 + 8, .5)
        if b % 4 == 1: put(an, anvil(1, 880., .2), b * 16 + 14, .26); put(an, anvil(2, 987.8, .2), b * 16 + 15, .2)
        if b % 4 == 3 and b != 15:
            for i, s in enumerate((10, 11, 12, 13, 14, 15)): put(g_, tom((139, 139, 110, 110, 82, 82)[i], i % 2), b * 16 + s, .55 + .07 * i, sw(s))
        for s in range(0, 16, 2 if b < 8 else 1):              # a tick that never lets go; doubles in the second half
            if b == 15 and s > 8: break
            put(sm, frame("ka" if s % 4 else "tek", s % 4), b * 16 + s, (.16 if s % 4 else .24) * (1.2 if b >= 8 else 1) * r.uniform(.85, 1.1), sw(s))
        if b >= 12 and b != 15:
            for s in (4, 12): put(g_, kick(v=1), b * 16 + s, .6)
        if b % 2 == 1: put(an, chain(b % 5, 22, .4), b * 16 + 11, .22)
    put(sm, crash(1), 0, .35); put(sm, crash(2), 128, .4)
    x = rev(g_, .20, 1.8, lo=180) + rev(an, .32, 2.6, lo=350) + rev(sm, .22, 1.8, lo=300)
    x = eq(x, ("hp", 34), ("ls", 75, -3), ("pk", 110, 1.5, .8), ("pk", 300, -2, .8), ("pk", 2500, 1.5, .7), ("hs", 7000, 2))
    return limit(sat(comp(x, -11, 2.5, .012, .15), 1.4), .92)
OST = {"Dm": "^D2:3 D2:3 ^Eb2:2 D2:3 .D2:1 C#2:2 A1:2", "Eb": "^Eb2:3 Eb2:3 ^F2:2 Eb2:3 .Eb2:1 D2:2 Bb1:2", "A7": "^A1:3 A1:3 ^Bb1:2 A1:3 .A1:1 G2:2 E2:2", "Bb": "^Bb1:3 Bb1:3 ^C2:2 Bb1:3 .Bb1:1 D2:2 F2:2", "Gm": "^G2:3 G2:3 ^A2:2 G2:3 .G2:1 F2:2 D2:2"}
def boss_low():
    r = rs("boss_low"); br = buf(); og = buf(); lo = buf()
    for b in range(16):
        c = BOSS[b][0][1]; line = OST[c]
        if b == 14: line = "^G2:3 G2:3 ^Bb2:2 A2:3 .A2:1 G2:2 E2:2"
        if b == 15: line = "^D2:3 ^D2:3 ^D2:4 -:6"
        for s, m, l, f in parse(line, b):
            L = l * .125 * (.62 if l == 3 else .8); v = .95 if "^" in f else .78
            put(br, brass(m + 12, round(L, 3), v, False, 3, .75, growl=.15, vib=4), s, .62, sw(s) + r.uniform(-3, 3))
            put(lo, tuba(m if m > 32 else m + 12, round(L, 3), v), s, .7, sw(s)); put(lo, synbass(m if m > 32 else m + 12, round(L, 3), v, 0, 2.0, 1500), s, .42, sw(s))
            if "^" in f: put(br, brass(m + 24, round(L, 3), .85, False, 2, .9, 1, growl=.2), s, .34, sw(s))
        root = voice(c, 38, 62)
        for m in root[:4]: put(og, organ(m, 1.85 if b != 15 else 1.2, .7, 0, (.2, 1, .8, .5, .3, .35, .2, .25), .1), b * 16, .085 if b < 8 else .11)
    og = duck(sat(og * 2, 1.4) * .5, boss_hits(), .4, .03, .2); lo = duck(lo, boss_hits(), .35, .03, .1)
    x = rev(br, .22, 2.2, lo=250) + rev(og, .25, 2.6, lo=300) + rev(lo, .08, 1.6, lo=250)
    x = eq(x, ("hp", 38), ("pk", 260, -2, .8), ("pk", 950, 3, .7), ("hs", 5000, 1))
    return limit(sat(comp(x, -13, 2.5, .012, .14), 1.5), .9)
BCH = ["D2:16 | D2:16 | Eb2:16 | C#2:16 | D2:3 D2:3 D2:2 D2:4 F2:4 | Bb2:3 Bb2:3 Bb2:2 Bb2:4 F2:4 | G2:3 G2:3 G2:2 G2:4 Bb2:4 | A2:8 A2:8 | G2:16 | D2:12 C#2:4 | Eb2:16 | A2:8 A2:8 | D2:16 | C#2:16 | G2:8 A2:8 | D2:10 -:6",
       "A2:16 | G#2:16 | Bb2:16 | A2:16 | A2:3 A2:3 A2:2 A2:4 A2:4 | D3:3 D3:3 D3:2 D3:4 Bb2:4 | D3:3 D3:3 D3:2 D3:4 G3:4 | C#3:8 G3:8 | Bb2:16 | A2:12 A2:4 | Bb2:16 | C#3:8 E3:8 | A2:16 | E3:16 | D3:8 E3:8 | A2:10 -:6",
       "D3:8 F3:8 | F3:8 D3:8 | G3:8 Eb3:8 | E3:8 G3:8 | F3:3 F3:3 G#3:2 A3:4 F3:4 | F3:3 F3:3 G3:2 Bb3:4 F3:4 | G3:3 G3:3 A3:2 Bb3:4 D4:4 | C#4:8 Bb3:8 | D4:8 Bb3:8 | A3:8 F3:4 E3:4 | G3:8 Eb3:8 | G3:8 Bb3:8 | F3:8 A3:8 | G3:8 A3:8 | Bb3:8 C#4:8 | D4:10 -:6",
       "-:16 | A3:8 B3:8 | Bb3:8 Bb3:8 | A3:8 C#4:8 | D4:3 D4:3 D4:2 E4:4 D4:4 | D4:3 D4:3 E4:2 F4:4 D4:4 | Bb3:3 D4:3 D4:2 G4:4 G4:4 | E4:8 G4:8 | G4:8 F4:4 D4:4 | F4:12 C#4:4 | Eb4:8 G4:8 | E4:8 G4:8 | A4:8 F4:8 | G4:8 E4:8 | D5:8 C#5:8 | D5:10 -:6"]
def boss_choir():
    c = buf(2); bl = buf(2)
    for vi, line in enumerate(BCH):
        for s, m, l, f in parse(line):
            ch = 64 <= s < 112; v1, v2 = ("o", "a") if s < 64 or ch else ("a", "a")
            put(c, choir_note(m, l * .125 * (.8 if ch else 1) - .02, 1.0, vi, 6, v1, v2, 1.0 if vi < 3 else 1.12, att=.025 if ch else .06, rel=.09 if ch else .13, breath=.03, pan=((-.5, .5), (-.9, .3), (-.3, .9), (-.8, .8))[vi]), s, (.85, .8, .85, .72)[vi] * .5 * (1.15 if ch else 1), -8 if ch else -20)
    for s, g in ((0, 1), (32, .7), (64, .9), (96, .6), (128, 1), (160, .7), (192, .9), (216, .7)):      # the split bell: two notes that hate each other
        put(bl, bell(hz(50), 5.5, 1.7, 2.6, .5, 1.0, v=7), s, g * .42, pan=-.4); put(bl, bell(hz(51) * 1.006, 5.5, 1.3, 3.4, .3, .9, v=8), s, g * .30, 9, pan=.4)
    x = rev(c, .38, 2.8, lo=220) + rev(bl, .3, 3.0, lo=250)
    x = duck(x, boss_hits() + [b * 16 + 8 for b in range(16)], .32, .03, .15)
    x = eq(x, ("hp", 90), ("pk", 260, -3, .8), ("pk", 1100, 2, .8), ("pk", 2800, 3, .7), ("hs", 6000, 2))
    return limit(ride(sat(comp(x, -15, 2.2, .03, .2), 1.2), -2.5, -.5, 0, 1), .9)
def boss_fast():
    r = rs("boss_fast"); st = buf(); hi = buf(); br = buf()
    RUN = ["D5 E5 F5 E5 D5 C#5 D5 A4 D5 E5 F5 G5 A5 G5 F5 E5", "D5 F5 A5 F5 D5 F5 G#5 F5 D5 F5 A5 F5 G#5 F5 E5 D5", "Eb5 F5 G5 F5 Eb5 D5 Eb5 Bb4 Eb5 G5 Bb5 G5 Eb5 G5 F5 Eb5", "C#5 E5 G5 E5 A5 G5 E5 C#5 Bb5 A5 G5 E5 C#5 E5 G5 A5",
           "D5 E5 F5 E5 D5 C#5 D5 A4 D5 E5 F5 G5 A5 G5 F5 E5", "D5 F5 Bb5 F5 D5 F5 Bb5 F5 Bb5 A5 G5 F5 E5 F5 D5 F5", "G5 D5 G5 A5 Bb5 A5 G5 D5 G5 Bb5 A5 G5 F5 Eb5 D5 C5", "A4 C#5 E5 G5 Bb5 G5 E5 C#5 A4 C#5 E5 A5 Bb5 A5 G5 E5"]
    for b in range(16):
        if b < 8: ns = [midi(n) for n in RUN[b].split()]
        else:
            ns = [];
            for s in range(16): v = voice(chord_at(BOSS, b * 16 + s), 60, 75); ns.append(v[(0, 2, 1, 2, 3, 2, 1, 2)[s % 8] % len(v)])
        for s, m in enumerate(ns):
            if b == 15 and s > 7: break
            a = (.8 if s % 4 == 0 else .62 if s % 2 == 0 else .52) * r.uniform(.92, 1.06)
            put(st, strings(m, .075, .8, s % 3, 4, short=True), b * 16 + s, a * (.85 if b < 8 else .55), sw(s) * .5 + r.uniform(-3, 3))
            if b < 8 and s % 4 == 0: put(st, strings(m - 12, .11, .8, 0, 4, short=True), b * 16 + s, .4)
    for s, m, l in ((0, 81, 16), (16, 80, 16), (32, 82, 16), (48, 81, 8), (56, 85, 8), (64, 81, 16), (80, 82, 16), (96, 86, 16), (112, 85, 8), (120, 88, 8)): put(hi, strings(m, l * .125, .7, 0, 6, vib=22), s, .30, -15)
    q = [n for n in parse(HOOK) if n[0] >= 128]
    play_tune(hi, q, lambda m, L, v: strings(m + 12, L, v, 1, 6, short=False, vib=22, att=.02), .62, r, .95, late=-4)
    play_tune(br, q, lambda m, L, v: brass(m, L, v, False, 3, 1.05), .62, r, .86); play_tune(br, parse(HARM, 12), lambda m, L, v: brass(m, L, v, False, 2, .9, 1), .4, r, .86)
    for s, m, l, f in q: put(br, dulcimer(m + 12, 1.2, .8), s, .22, sw(s))
    x = rev(st, .18, 1.9, lo=350) + rev(hi, .26, 2.4, lo=350) + rev(br, .2, 2.0, lo=350)
    x = eq(x, ("hp", 200), ("pk", 500, -1, .8), ("pk", 2800, 2, .7), ("hs", 7500, 1.5))
    return limit(ride(sat(comp(x, -15, 2.2, .01, .12), 1.3), -1, 0, .3, 1), .9)


# ---------------------------------------------------------------- SHOP: the Tallow Man hums while he counts
SHOPM = """A4:3 D5:3 C#5:10 | -:4 D5:2 E5:2 F5:8 | E5:6 F5:2 E5:8 | -:4 C#5:4 Bb4:4 A4:4 | -:2 Bb4:3 D5:3 G5:8 | F5:4 E5:2 D5:10 | -:4 Eb5:3 D5:3 Bb4:6 | A4:6 G4:2 E4:8
| A4:3 D5:3 C#5:10 | -:4 D5:2 F5:2 A5:8 | G5:6 F5:2 D5:8 | -:4 E5:4 D5:4 Bb4:4 | -:2 G4:3 Bb4:3 D5:8 | E5:4 F5:2 A4:10 | -:4 Eb5:3 G5:3 C#5:6 | D5:16"""
SHOPC = ["D2 A3 F4 E4", "C3 A3 F4 E4", "Bb2 F3 D4 A4", "A2 G3 C#4 Bb3", "G2 F3 Bb3 A4", "F2 D3 A3 D4", "Eb2 G3 D4 Bb3", "A2 E3 G3 C#4", "D2 A3 F4 E4", "C#3 A3 F4 D4", "Bb2 F3 D4 G4", "E2 G3 D4 Bb3", "G2 Bb3 E4 D4", "A2 F3 A3 D4", "Eb2 Bb3 G4 C#4", "D2 A3 F4 E4"]
def shop_room():
    r = rs("shop"); p = buf(2); k = buf(2); pad = buf(2); pc = buf(2)
    for s, m, l, f in parse(SHOPM):
        j = r.uniform(-8, 14); put(p, felt(m, 3.2, .62), s, .95 * r.uniform(.88, 1.05), j, pan=.18)
        if l >= 8: put(k, musicbox(m + 12, 1.8, .6), s + 2, .16, j, pan=.55)
        if s % 32 >= 24 or l <= 3: put(k, dulcimer(m - 12, 1.6, .5, 0, soft=.8), s, .20, j + 10, pan=-.35)
    for b, ch in enumerate(SHOPC):
        n = [midi(x) for x in ch.split()]
        put(p, felt(n[0], 3.4, .6), b * 16, .75, r.uniform(-5, 8), pan=-.2); put(k, dulcimer(n[0] + (12 if n[0] < 40 else 0), 1.4, .6, 1, 1.2, 2, .9), b * 16, .42, pan=-.1); put(k, dulcimer(n[0] + (12 if n[0] < 43 else 0), 1.0, .5, 2, 1.0, 2, .9), b * 16 + 10, .30, 6, pan=-.1)
        for i, s in enumerate((6, 8, 12) if b % 2 == 0 else (6, 10, 14)): put(p, felt(n[1 + i], 2.6, .42, 1), b * 16 + s, .60 * r.uniform(.85, 1.1), r.uniform(-6, 14), pan=-.05)
        for m in n[1:3]: put(pad, choir_note(m, 1.95, .8, b, 4, "u", "u" if b % 4 != 3 else "o", att=.35, rel=.3, breath=.05), b * 16, .13, -60)
        for s in (0, 4, 8, 12): put(pc, bone(s % 5, 2100 if s % 8 == 0 else 1750), b * 16 + s, .085, pan=-.6 if s % 8 == 0 else .6)      # the shop clock keeps the dance alive
        put(pc, kick(55., 120., .3, .09, 1.2, .05), b * 16, .30); put(pc, kick(55., 120., .3, .09, 1.2, .05), b * 16 + 8, .24)
        for s in (4, 12): put(pc, clap(b % 5, 2, .003), b * 16 + s, .10, pan=.3)
        if b % 8 == 6: put(pad, bowed(75, 1.8, .5), b * 16, .10)
        if b % 4 == 3: put(pc, chain(b % 5, 5, .3), b * 16 + 13, .05, pan=.7)
    w = r.normal(0, 1, N); cr = buf(2)
    for i in range(90): q = bp(r.normal(0, 1, 260), 1500, 8000) * np.exp(-np.arange(260) / 40); put(cr, norm(q), r.uniform(0, 256), .035 * r.random() ** 2, pan=r.uniform(-.8, .8))     # candles spitting
    x = rev(p, .16, 1.3, lo=250) + rev(k, .22, 1.6, lo=300) + rev(pad, .3, 2.2, lo=250) + rev(pc, .14, 1.2, lo=300) + cr
    x = eq(x, ("hp", 45), ("pk", 300, -3.5, .7), ("pk", 2200, 3.5, .7), ("hs", 4500, 6))
    return limit(sat(comp(x, -18, 2.2, .015, .2, 3), 1.2), .85)


# ---------------------------------------------------------------- MENU: the empty cathedral remembers the tune
def menu_air():
    r = rs("menu"); a = buf(2); m_ = buf(2); lo = buf(2); q = [n for n in parse(HOOK) if n[0] < 64] + [(n[0] - 64,) + n[1:] for n in parse(HOOK) if 128 <= n[0] < 192]
    for s, m, l, f in q:
        s, l = s * 2, l * 2
        put(m_, musicbox(m + 12, 2.6, .8), s, .42, r.uniform(-6, 10), pan=.15); put(m_, felt(m, 3.4, .55), s, .55, r.uniform(-4, 12), pan=-.1)
        if l >= 4: put(a, bowed(m, l * .125, .7, 0, .25, .7), s, .20, -60)
        if l == 8: put(m_, musicbox(m + 19 if (m + 19) % 12 in (0, 2, 4, 5, 7, 9, 10, 1) else m + 24, 2.2, .5), s + 4, .16, pan=-.5)
    prog = [HALL[i // 2] if i < 8 else HALL[8 + (i - 8) // 2] for i in range(16)]; prog[7] = [(0, "Dm")]; prog[6] = [(0, "Gm"), (12, "A7")]; prog[11] = [(0, "Dm"), (8, "A7")]
    for b in range(16):
        for i, (s, c) in enumerate(prog[b]):
            L = ((prog[b][i + 1][0] if i + 1 < len(prog[b]) else 16) - s) * .125; v = voice(c, 50, 65)
            root = {"Dm": 38, "A7": 45, "Gm": 43, "Eb": 39}[c]
            put(lo, strings(root, L, .7, b % 2, 5, dark=.45, att=.35), b * 16 + s, .26, -80); put(lo, choir_note(root + 12, L, .8, b, 6, "u", "o", att=.3, rel=.3, breath=.05), b * 16 + s, .20, -80)
            for m in v[1:4]: put(a, choir_note(m, L, .8, b + 1, 5, "u", "o" if b >= 8 else "u", att=.35, rel=.35, breath=.06), b * 16 + s, .13 if b < 8 else .17, -90)
            for m in v[-2:]: put(a, bowed(m + 12, L, .6, 1, .6, .9), b * 16 + s, .12 if b < 8 else .16, -120)
    for s, g in ((0, .5), (64, .32), (128, .5), (192, .32)): put(lo, bell(hz(50), 6, 2.2, 1.2, .08, .75, v=9, strike=.4), s, g * .7, pan=0); put(lo, giant(1), s, g * .35)
    for b in range(16): put(m_, kick(55., 120., .3, .09, 1.1, .02), b * 16, .22); put(m_, kick(55., 120., .3, .09, 1.1, .02), b * 16 + 3, .10)     # a slow heart under the floor
    n = np.fft.rfft(r.normal(0, 1, (2, N))); f = np.fft.rfftfreq(N, 1 / SR); wind = np.fft.irfft(n * np.exp(-(np.log2(np.maximum(f, 1) / 650) / .8) ** 2), N); t = np.arange(N) / N
    wind = wind / np.abs(wind).max() * (.5 + .3 * np.sin(2 * np.pi * 3 * t) + .2 * np.sin(2 * np.pi * 7 * t + 1))
    x = rev(m_, .42, 3.0, lo=250) + rev(a, .45, 3.0, lo=250) + rev(lo, .3, 2.8, lo=200) + wind * .035
    x = eq(x, ("hp", 45), ("pk", 280, -4, .7), ("pk", 2500, 4, .7), ("hs", 4500, 6))
    return limit(sat(comp(x, -18, 2, .02, .25, 3), 1.15), .85)
