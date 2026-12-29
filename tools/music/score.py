"""The tunes and the arrangement. Lengths are in 16ths, one text line per bar.
~ before a note = a quick klezmer grace note from below, ^ = accent, . = short, - = silence.
The loop is 16 bars: 1-8 verse (the hook, twice), a break at the end of bar 8, 9-16 chorus (higher, in the major), a fill in bar 16.
The hall has a second 16 bars (part B) that take turns with these, so it is 64 s before anything but the drums and claps comes round again.
The rush (riff) and the boss (bass, choir, tune) have a part B in the same way."""
from synth import *

# THE HOOK, on the cracked bronze bell. "DONG - DONG - ding DING-a-ding": two knocks on D, a jump, a wobble, and a hole the crowd stomps in.
A1 = "^D5:3 ^D5:3 F5:2 ^A5:3 G#5:1 A5:2 -:2 | G5:3 ~F5:3 E5:2 ^C#5:4 -:4 | ^D5:3 ^D5:3 F5:2 ^A5:3 G#5:1 A5:2 .C6:2 | ^Bb5:3 ~A5:3 G5:2 ^A5:4 -:4"
A2 = "^D5:3 ^D5:3 F5:2 ^A5:3 G#5:1 A5:2 -:2 | G5:3 ~F5:3 E5:2 ^C#5:4 .E5:2 .C#5:2 | ^Eb5:3 ^Eb5:3 G5:2 ^Bb5:3 A5:1 Bb5:2 -:2 | ^A5:2 G5:2 E5:2 C#5:2 ^D5:2 -:6"
# the chorus: it enters late, off the beat, and sings up high
B1 = "-:2 ^F6:4 D6:2 ^F6:3 D6:3 Bb5:2 | ^C6:3 A5:3 C6:2 ^F5:4 .A5:2 .C6:2 | -:2 ^D6:4 Bb5:2 ^D6:3 Bb5:3 G5:2 | ^A5:3 C#6:3 E6:2 ^G6:4 .E6:2 .C#6:2"
B2 = "-:2 ^F6:4 D6:2 ^F6:3 G6:3 F6:2 | ^E6:3 C6:3 G5:2 ^C6:4 .D6:2 .E6:2 | ^Eb6:3 G6:3 Eb6:2 ^A6:2 G6:2 E6:2 C#6:2 | ^D6:3 ^D6:3 ^D6:2 -:8"
HOOK = " | ".join([A1, A2, B1, B2])
# second voice under the second time round, and under the chorus
HARM = "A4:3 A4:3 D5:2 ^F5:3 F5:1 F5:2 -:2 | E5:3 D5:3 C#5:2 ^A4:4 .C#5:2 .A4:2 | Bb4:3 Bb4:3 Eb5:2 ^G5:3 F5:1 G5:2 -:2 | ^E5:2 E5:2 C#5:2 A4:2 ^A4:2 -:6"
HARMB = "-:2 ^D5:4 Bb4:2 ^D5:3 Bb4:3 F4:2 | ^A4:3 F4:3 A4:2 ^C5:4 .F4:2 .A4:2 | -:2 ^Bb4:4 G4:2 ^Bb4:3 G4:3 D4:2 | ^E4:3 A4:3 C#5:2 ^E5:4 .C#5:2 .A4:2 | -:2 ^D5:4 Bb4:2 ^D5:3 Eb5:3 D5:2 | ^C5:3 G4:3 E4:2 ^G4:4 .G4:2 .C5:2 | ^G4:3 Bb4:3 G4:2 ^C#5:2 E5:2 C#5:2 A4:2 | ^A4:3 ^A4:3 ^F4:2 -:8"
CH = {"Dm": "D F A", "A7": "C# E G A", "Gm": "D G Bb", "Eb": "Eb G Bb", "Bb": "D F Bb", "F": "C F A", "C": "C E G", "Cm": "C Eb G"}
ROOT = {"Dm": 38, "A7": 45, "Gm": 43, "Eb": 39, "Bb": 46, "F": 41, "C": 48, "Cm": 48}
# chords of the hall: (step in bar, name)
HALL = [[(0, "Dm")], [(0, "A7")], [(0, "Dm")], [(0, "Gm"), (8, "A7")], [(0, "Dm")], [(0, "A7")], [(0, "Eb")], [(0, "A7"), (8, "Dm")],
        [(0, "Bb")], [(0, "F")], [(0, "Gm")], [(0, "A7")], [(0, "Bb")], [(0, "C")], [(0, "Eb"), (8, "A7")], [(0, "Dm")]]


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
SW = 16.0                                   # late 16ths, in ms: the swagger (57% swing)
def sw(s): return SW if s % 2 == 1 else 0.0


# ---------------------------------------------------------------- HALL: five layers, each one a new part of the crowd; bass, tune and choir come in two parts, A and B, that take turns
BREAK = 7 * 16 + 9          # everything stops here ...
DROP = 8 * 16               # ... and comes back here
FILL = 15 * 16 + 8          # last two beats: the roll back to the top
def hush(x, g=-12.):
    """pulls the tails down in the break, so the drop has something to drop from"""
    e = np.zeros(N); a = int(BREAK * STEP + .06 * SR); e[a:int(DROP * STEP) - 40] = g; e = uniform_filter1d(e, 80, mode="wrap"); e[:a + 400] = np.minimum(uniform_filter1d(e, int(.05 * SR), mode="wrap"), e)[:a + 400]; return x * db(e)
def quiet_bar(s): return BREAK <= s < DROP or s >= FILL
# the drum of the hall, one line per bar, one sign per 16th, 1 to 9 = how hard. K kick, B boots, U the lift between the beats (what the crowd hops on), G ghost notes.
# every beat has a hit so the crowd can hop on it; what sits between the beats changes every two bars
PULSE = """9.......7....... ....6.......8... ......8.......9. ...3.......5....
9.........8..... ....8...6...6..7 ..5...9.......3. .3......4....6..
9.....9...5..... ....8...8...6... ..4.......9...8. ...2.4.6.....5.3
6..8....9....... ......7.4...9.9. ....8..5..8..... .3...5.4...6....
9.......9..9.... 4...6.......7... ..9.......9..... .....5.4...3.6.4
9...8.....9.8... ....3...8.5..... ......9.......9. .5.6...3...7....
6.9...9...9..... ....7...6..9.... ............8.9. .6.4.3.5.5.....6
9......7........ ....9........... ..9............. .....5..........
9..9....6..9..6. ....7.......6... ......9......9.. .3...6.3.6....63
9.....9.6....... ....6...4..89... ..9.......9....7 ...6.3.6.....7.5
9...5..9..9.6... 3...9...7......9 ..5...9......8.. .5.6......6..6..
9..9..9...9..... ....6...5...6.9. ........8....... .6...5.6.4.6.5..
6.....9.9....9.. ....9.5.....6... ..9.......9....6 .6.5...6...7...7
9..8....4.9..... 3...9...6..9.... ......9.....9.9. .5...6...6...7..
9.9..9..5..9..9. ....6...9...6... ......6...6..... .7..5.6...6..7.6
9..9..9......... 6..6..9......... ................ ................""".split("\n")
PULSE = [[[(i, (int(c) / 9) ** 1.5) for i, c in enumerate(q) if c != "."] for q in ln.split()] for ln in PULSE]
def pulse_kicks(): return [b * 16 + s for b, ln in enumerate(PULSE) for s, g in ln[0]]
def hall_kicks(): return sorted(set(pulse_kicks()) | set(floor_kicks()))
def floor_kicks(): return [b * 16 + s for b in range(16) for s in {7: (4,), 15: ()}.get(b, (4, 12) if b < 8 else (4, 6, 12))]

def hall_pulse():
    """what a dark hall sounds like: a knock, the crowd's feet, a lift between the beats, ghost taps. Its colour turns over every two bars. Room for everyone else"""
    r = rs("hall_pulse"); d = buf(); far = buf()
    def lift(b, g):          # who plays the off-beat: bones, rim, chains, tambourine
        k = int(r.integers(4)); return ((bone(k, 1250.), .62 * g), (frame("tek", k), .60 * g), (chain(k, 7, .05), .50 * g), (tamb(k, .05), .42 * g))[(0, 1, 2, 1, 1, 3, 0, 2)[b // 2]]
    for b, (K, B, U, G) in enumerate(PULSE):
        for s, g in K: put(d, thump((b // 2 + s) % 5, (225., 250., 210., 225., 240., 215., 250., 225.)[b // 2], (1650., 1450., 1900., 1650., 1500., 1800., 1650., 1400.)[b // 2]), b * 16 + s, g * r.uniform(.96, 1) * (1 if s % 8 == 0 else .92))
        for s, g in B: put(far, boots(int(r.integers(5)), (14, 9, 20, 14)[b // 2 % 4]), b * 16 + s, g * .72)
        for s, g in U: x, q = lift(b, g); put(d, x, b * 16 + s, 1.25 * q * r.uniform(.94, 1.05), r.uniform(-1, 2)); put(d, frame("dum", s % 4, (196., 147., 220., 175.)[b // 2 % 4]), b * 16 + s, .55 * g)
        for s, g in G: put(d, frame(("ka", "tek")[s % 3 == 0], int(r.integers(4)), (98., 118., 88., 108.)[b // 2 % 4]), b * 16 + s, g * .62 * r.uniform(.85, 1.1), sw(s) + r.uniform(-2, 2))
    TOM = {"D": 147, "E": 165, "G": 196, "A": 220, "B": 247, "d": 294}
    for at, t, v in ((7 * 16 + 8, "GG.AABBd", "47.56789"), (FILL, "dBdABAGd", "85868799")):          # the fills: one climbs out of the break, one tumbles back to the top
        for i, (n, q) in enumerate(zip(t, v)):
            if n != ".": g = int(q) / 9; put(d, tom(TOM[n], i % 2), at + i, .78 * g, sw(i)); put(d, frame("tek", i % 4), at + i, .26 * g, sw(i))
        for i in (0, 4, 6): put(far, boots(i % 5, 18), at + i, .5 + .05 * i)
    for i in range(6): put(d, snare(i % 4, 215, 1., .035), FILL + 5 + i * .5, .10 + .035 * i)          # a drag into the last beat
    for s, g in ((0, .5), (DROP, .6)): put(far, damp(bell(hz(62), 4.5, 1.3, 1.8, .3, 1.0, v=3), 3.2, .5), s, g * .5)          # the far bell says where the tune begins
    x = d + rev(far, .30, 1.7, lo=300) + rev(d, .12, 1.3, lo=350) - d
    x = eq(x, ("hp", 40), ("ls", 95, -.5), ("pk", 260, 1.5, .8), ("pk", 1900, 2, .7))
    return limit(sat(comp(x, -10, 2, .012, .09), 1.1), .92)

BASS = """^D2:3 .D3:1 -:2 .D2:2 ^A2:3 .A2:1 .C3:2 .C#3:2 | ^A2:3 .A2:1 -:2 .E2:2 ^C#3:3 .E3:1 .G2:2 .A2:2 | ^D2:3 .D3:1 -:2 .D2:2 ^F2:3 .F2:1 .A2:2 .F2:2 | ^G2:3 .G2:1 -:2 .Bb2:2 ^A2:3 .A2:1 ^A2:2 ^A2:2
| ^D2:3 .D3:1 -:2 .D2:2 ^A2:3 .A2:1 .C3:2 .C#3:2 | ^A2:3 .A2:1 -:2 .E2:2 ^C#3:3 .E3:1 .G2:2 .A2:2 | ^Eb2:3 .Eb3:1 -:2 .Eb2:2 ^Bb2:3 .Bb2:1 .G2:2 .Eb2:2 | ^A2:2 G2:2 E2:2 C#2:2 ^D2:2 -:6
| ^Bb1:2 .Bb2:2 .Bb1:2 .Bb2:2 ^Bb1:2 .Bb2:2 .D2:2 .D3:2 | ^F2:2 .F3:2 .F2:2 .F3:2 ^F2:2 .F3:2 .A2:2 .A3:2 | ^G2:2 .G3:2 .G2:2 .G3:2 ^G2:2 .G3:2 .Bb2:2 .Bb3:2 | ^A2:2 .A3:2 .G2:2 .G3:2 ^E2:2 .E3:2 .C#2:2 .C#3:2
| ^Bb1:2 .Bb2:2 .Bb1:2 .Bb2:2 ^Bb1:2 .Bb2:2 .D2:2 .D3:2 | ^C2:2 .C3:2 .C2:2 .C3:2 ^E2:2 .E3:2 .G2:2 .G3:2 | ^Eb2:3 .Eb3:1 .Bb2:2 .Eb3:2 ^A2:2 .A3:2 .C#3:2 .E3:2 | ^D3:3 ^A2:3 ^D2:2 -:8"""
# PART B. The hall turns over every 32 s: A is the bell's own tune, B is a quarrel. Same hole in bar 8, same three knocks in bar 16, so either can follow the other;
# both start on a D, so the change-over is one and the same note. Its chords share two notes a bar with part A: the squeeze box in the clap layer plays only those, and fits both.
HALLB = [[(0, "Bb")], [(0, "C")], [(0, "F")], [(0, "Gm"), (8, "A7")], [(0, "Bb")], [(0, "C")], [(0, "Cm")], [(0, "A7"), (8, "Dm")],
         [(0, "Gm")], [(0, "Dm")], [(0, "Eb")], [(0, "A7")], [(0, "Gm")], [(0, "A7")], [(0, "Eb"), (8, "A7")], [(0, "Dm")]]
BASSB = """^D2:3 ^Bb2:3 .F2:2 ^Bb2:3 .D3:1 .D3:2 .Bb2:2 | ^C2:3 ^C3:3 .G2:2 ^C2:3 .E2:1 .G2:2 .Bb2:2 | ^F2:3 ^F3:3 .C3:2 ^F2:3 .A2:1 .C3:2 .F2:2 | ^G2:3 ^G3:3 .D3:2 ^A2:3 .A2:1 ^A2:2 ^C#3:2
| ^Bb1:3 ^Bb2:3 .F2:2 ^Bb1:3 .D2:1 .F2:2 .Bb2:2 | ^C2:3 ^C3:3 .G2:2 ^C2:3 .E2:1 .G2:2 .C3:2 | ^C2:3 ^Eb3:3 .C3:2 ^G2:3 .G2:1 .Eb2:2 .D2:2 | ^C#2:3 ^E2:3 .A2:2 ^D2:2 -:6
| ^G2:3 .G2:1 -:2 ^G3:2 -:1 ^G2:2 .Bb2:1 ^D3:2 .D3:2 | ^D2:3 .D2:1 -:2 ^D3:2 -:1 ^D2:2 .F2:1 ^A2:2 .C3:2 | ^Eb2:3 .Eb2:1 -:2 ^Eb3:2 -:1 ^Eb2:2 .G2:1 ^Bb2:2 .Bb2:2 | ^A2:3 .A2:1 -:2 ^A3:2 -:1 ^G2:2 .E2:1 ^C#2:2 .E2:2
| ^G2:3 .G2:1 -:2 ^G3:2 -:1 ^F2:2 .F2:1 ^Eb2:2 .Eb2:2 | ^E2:3 .E2:1 -:2 ^E3:2 -:1 ^C#3:2 .C#3:1 ^A2:2 .G2:2 | ^Eb2:3 .Eb3:1 -:2 .Eb2:2 ^A2:3 .A2:1 ^C#3:2 ^E3:2 | ^D3:3 ^A2:3 ^D2:2 -:8"""
def floor_kicks_b(): return [b * 16 + s for b in range(16) for s in {7: (4,), 15: ()}.get(b, (4, 11, 12) if b < 8 else (4, 9, 12))]
def hall_kicks_b(): return sorted(set(pulse_kicks()) | set(floor_kicks_b()))
def hall_bass2(): return hall_bass(BASSB, True)
def hall_bass(text=BASS, B=False):
    """the bass line and the other two kicks of the bar"""
    r = rs("hall_bass" + "2" * B); kicks = hall_kicks_b() if B else hall_kicks(); floor = floor_kicks_b() if B else floor_kicks(); g_ = buf(); st = buf(); d = buf()
    for s, m, l, f in parse(text):
        L = round((l * .55 if "." in f else l * .86) * .125, 3); v = round(min(1, (.98 if "^" in f else .8) * r.uniform(.95, 1.03)), 2); m = m if m > 34 else m + 12
        put(g_, growl(m, L, v, int(r.integers(2)), .35, 1.2 if s >= DROP else .9), s, .8, sw(s) - 2)
        if s >= DROP or "^" in f: put(st, reeds((m + 12, m + 24), max(.05, L * .7), .7, 1, 2200), s, .20 if s < DROP else .26, sw(s))
    for s in floor: put(d, thump(int(s) % 4, 240.), s, .62 if s % 4 == 0 else .4)
    for b in range(16):                                                # a hand drum running in the gaps
        for s, k, g in ((1, "ka", .4), (3, "tek", .65), (6, "tek", .6), (8, "ka", .35), (10, "ka", .5), (13, "tek", .7), (15, "ka", .45)) if B else ((2, "ka", .5), (5, "ka", .35), (7, "tek", .6), (9, "ka", .4), (13, "ka", .45), (14, "tek", .65)):
            if not quiet_bar(b * 16 + s): put(d, frame(k, int(r.integers(4)), 112.), b * 16 + s, g * .30, sw(s) + r.uniform(-3, 3))
    x = duck(rev(g_, .08, 1.2, lo=300) + rev(st, .12, 1.4, lo=350), kicks, .35, .02, .07) + rev(d, .10, 1.2, lo=350)
    x = eq(x, ("hp", 44), ("ls", 120, -.5), ("pk", 330, 1.5, .7), ("pk", 780, 3, .7), ("hs", 5000, -2))
    return limit(hush(sat(comp(x, -13, 2.5, .01, .1), 1.3)), .9)

def shared(s, lo, hi):
    """the notes parts A and B have in common here"""
    two = voice(chord_at(HALLB, s), lo, hi); return tuple(m for m in voice(chord_at(HALL, s), lo, hi) if m in two)
def hall_clap():
    """hands, shakers and squeeze box between the beats. In the chorus the hats open"""
    r = rs("hall_clap"); c = buf(); a = buf(); h = buf(); ch = buf()
    for b in range(16):
        top = b >= 8
        cl = {3: ((4, 1), (12, 1), (13, .5), (14, .95)), 7: ((4, 1), (8, .8)), 15: tuple((q, g) for q, g in ((0, .8), (3, .8), (6, 1), (8, .4), (10, .5), (12, .7), (13, .75), (14, .9), (15, 1)))}.get(b, ((4, 1), (12, 1), (15, .45)) if top else ((4, 1), (12, 1)))
        for s, g in cl: put(c, clap(int(r.integers(6)), 11), b * 16 + s, g, r.uniform(-1, 3))
        for s in range(16):
            if BREAK <= b * 16 + s < DROP: continue
            roll = b == 15 and s >= 8
            put(h, shaker(int(r.integers(6))), b * 16 + s, (.46 if s % 4 == 2 else .17 if s % 2 else .24) * r.uniform(.8, 1.15) * (1.2 if top else 1), sw(s) - 12)
            if s % 4 == 2 and not roll: put(h, hat(int(r.integers(4)), .03, open_=top), b * 16 + s, (.40 if top else .24) * r.uniform(.9, 1.1))
            if top and not roll and s % 4 != 2: put(h, hat(int(r.integers(4)), .012), b * 16 + s, .15 if s % 2 else .10, sw(s))
            if roll: put(c, snare(s % 4, 215, 1., .05), b * 16 + s, .22 + .055 * (s - 8), sw(s))
            n = shared(b * 16 + s, *((64, 76) if top else (60, 72)))
            if s in ((2, 6, 10, 14) if not top else (2, 3, 6, 10, 11, 14)) and not quiet_bar(b * 16 + s): put(a, reeds(n, .05 if s % 2 or s % 4 == 2 and top else .085, .9, s % 3), b * 16 + s, (.62 if s in (6, 14) else .5) * r.uniform(.92, 1.05), sw(s) + r.uniform(-2, 3))
        for s, g in ((0, .5), (3, .8), (6, .9), (8, .4), (11, .8), (14, .7)):                   # rib bones clacking 3+3+2
            if b % 2 == 1 and not quiet_bar(b * 16 + s): put(h, bone(int(r.integers(5)), 1450 if s % 8 < 6 else 1150), b * 16 + s, .30 * g, sw(s) + r.uniform(-3, 3))
        if b % 4 == 1: put(ch, chain(b % 5), b * 16 + 12, .30)
    for s, g in ((28, .30), (30, .36), (60, .34), (62, .4), (124, .85), (248 - 16, .0)):
        if g: put(c, hey(int(s) % 7, 18, 62, 10., 1.25, .24, .5), s, g)          # the dancers answer the bell; in the break they are alone
    for b in range(8, 15): put(c, hey(b % 7, 14, 64, 10., 1.3, .16, .5), b * 16 + 14, .24)
    x = rev(c, .24, 1.4, lo=350) + rev(a, .15, 1.5, lo=350) + rev(h, .09, 1.1, lo=600) + rev(ch, .3, 2.0, lo=600)
    x = eq(x, ("hp", 200), ("pk", 560, -2, .8), ("pk", 1300, 1.5, .8), ("hs", 6500, 4))
    return limit(sat(comp(x, -15, 2, .008, .09), 1.2), .9)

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
bz = lambda m, L, v: damp(bronze(m, 1.4, v), L * 1.25 + .05, .07)
def hall_tune():
    """the bell plays the hook; hammered strings make each note's pitch clear; muted horns answer, then sing an octave under the chorus"""
    r = rs("hall_tune"); bl = buf(); pl = buf(); mb = buf(); br = buf(); lead = buf(); T_ = parse(HOOK)
    dul = lambda m, L, v: damp(dulcimer(m, 1.5, v, 0), L * 1.1 + .03, .06)
    play_tune(bl, T_, bz, 1.0, r, jit=2); play_tune(pl, T_, dul, .55, r)
    A = lambda lo, hi: [q for q in T_ if lo * 16 <= q[0] < hi * 16]
    for s, m, l, f in T_:                                         # the clapper stutters inside long notes
        if l == 4 and s % 16 >= 8 and s < 240:
            for k, g in ((1, .30), (2, .42), (3, .26)): put(pl, dulcimer(m if k != 2 else m - 12, 1.0, .55, k), s + k, g * .7, sw(k) + r.uniform(-3, 3))
    mut = lambda m, L, v: brass(m, L, v, True, 2); ope = lambda m, L, v: brass(m - 12, L, v, False, 3, 1.1)
    for bar, seq_ in ((0, ((14, 69),)), (1, ((12, 64), (13, 67), (14, 69), (15, 67))), (3, ((12, 64), (13, 67), (14, 70), (15, 73)))):
        for s, m in seq_: put(br, brass(m, .09, .85, True, 2), bar * 16 + s, .42, sw(s))
    play_tune(br, parse(HARM, 4), mut, .50, r, .85, late=4)
    play_tune(lead, A(8, 16), ope, .50, r, .86, late=2); play_tune(br, parse(HARMB, 8), mut, .36, r, .8, late=5)
    for bar, run in ((4, "F6 - A6 - F6 - D6 -"), (5, "E6 - G6 - E6 - C#6 -"), (6, "G6 - Bb6 - Eb7 - Bb6 -")):       # sparks above the second round
        for i, n in enumerate(run.split()):
            if n != "-": put(mb, damp(musicbox(midi(n), 1.3, .7, 2), .13), bar * 16 + i * 2 + 1, .20, SW)
    for b in range(8, 15):                                        # and rolling under the chorus
        for s in range(0, 16): 
            v = voice(chord_at(HALL, b * 16 + s), 74, 86); put(mb, damp(musicbox(v[(s * 2 + s // 8) % len(v)], 1.0, .6, 3), .11), b * 16 + s, .13 if s % 4 else .08, sw(s))
    for i, n in enumerate("D5 E5 F5 G5 A5 Bb5 C#6 E6".split()): put(bl, damp(bronze(midi(n), 1., .8), .14), FILL + i, .42 + .06 * i, sw(i)); put(pl, dulcimer(midi(n), .8, .7), FILL + i, .30, sw(i))     # the run back up to the top
    x = rev(bl, .20, 1.9, lo=350) + rev(pl, .16, 1.7, lo=350) + rev(mb, .24, 2.0, lo=400) + rev(br, .22, 1.8, lo=300) + rev(lead, .18, 1.8, lo=300)
    x = duck(x, [s for s in hall_kicks() if s % 4 == 0], .10, .01, .06)
    x = eq(x, ("hp", 200), ("pk", 420, -2.5, .8), ("pk", 2700, 3, .7), ("hs", 6000, 4))
    return limit(hush(sat(comp(x, -14, 2.2, .008, .11), 1.2)), .9)

CHOIR = [  # bass, baritone, tenor, high voices
 "D2:8 F2:8 | E2:8 A2:8 | D2:8 A2:8 | G2:8 A2:4 -:4 | D2:8 F2:8 | E2:8 A2:8 | Eb2:8 G2:8 | A2:8 D2:2 -:6 | Bb2:8 F2:8 | A2:8 F2:8 | G2:8 D3:8 | A2:8 G2:8 | Bb2:8 D3:8 | C3:8 E3:8 | Eb3:8 A2:8 | D3:3 D3:3 D3:3 -:7",
 "A2:8 D3:8 | C#3:8 E3:8 | D3:8 F3:8 | D3:8 E3:4 -:4 | A3:8 F3:8 | E3:8 G3:8 | G3:8 Eb3:8 | E3:8 F3:2 -:6 | F3:8 Bb3:8 | C4:8 A3:8 | Bb3:8 G3:8 | C#4:8 A3:8 | F3:8 Bb3:8 | G3:8 C4:8 | Bb3:8 C#4:8 | A3:3 A3:3 D4:3 -:7",
 "F3:8 F3:8 | G3:8 A3:8 | A3:8 A3:8 | Bb3:8 C#4:4 -:4 | D4:8 D4:8 | C#4:8 C#4:8 | Eb4:8 Bb3:8 | C#4:8 A3:2 -:6 | D4:8 F4:8 | F4:8 C4:8 | D4:8 D4:8 | E4:8 C#4:8 | D4:8 F4:8 | E4:8 G4:8 | G4:8 E4:8 | F4:3 F4:3 F4:3 -:7",
 "-:16 | -:16 | -:16 | -:16 | -:8 A4:8 | G4:8 A4:8 | Bb4:8 G4:8 | G4:8 F4:2 -:6 | Bb4:8 D5:8 | C5:8 A4:8 | Bb4:8 D5:8 | C#5:8 E5:8 | D5:8 F5:8 | E5:8 G5:8 | G5:8 A5:8 | A5:3 A5:3 A5:3 -:7"]
def hall_choir():
    """the hall is full of light: everyone sings, strings run in sixteenths, tambourines, cymbals. This layer is meant to be too much"""
    c = buf(2); s2 = buf(2); p = buf(2); r = rs("hall_choir"); mel = parse(HOOK)
    for vi, line in enumerate(CHOIR):
        for s, m, l, f in parse(line):
            if m < 45 and vi == 0: m += 12
            top = s >= DROP; g = (.6, .85, .9, .95)[vi] * (1.15 if top else .85); v1, v2 = ("a", "a") if top else ("o", "a") if s >= 64 else ("o", "o")
            put(c, choir_note(m, round(l * .125 - .02, 3), 1.0, vi, 6 if vi < 3 else 7, v1, v2, 1.0 if vi < 3 else 1.14, att=.05, rel=.12, pan=((-.4, .4), (-.9, .2), (-.2, .9), (-.8, .8))[vi], bw=8000), s, g * .5, -22)
            if s >= 64: put(s2, strings(m + 12, round(l * .125, 3), .7, vi, 5, dark=1.0), s, .22 if vi < 3 else .30, -18, pan=(0, -.6, .6, .1)[vi])
    for s, g in ((14, .6), (28, .8), (30, .9), (46, .6), (60, .8), (62, .9), (78, .6), (124, 1.2)):                 # "HOH!" in the holes of the tune
        for m in (50, 57, 62, 69): put(c, choir_note(m, .12, 1.0, m, 6, "o", "a", att=.010, rel=.05, breath=.10), s, g * .42)
    fid = lambda m, L, v: strings(m + (12 if m < 81 else 0), L, v, 1, 6, vib=22, att=.018)                                         # fiddles double the tune
    q = [n for n in mel if n[0] >= 64]; tmp = buf(); play_tune(tmp, q, fid, .55, r, .92, late=-2); s2 += np.stack([tmp * .8, tmp])
    for b in range(16):
        for s in range(16):
            i = b * 16 + s
            if BREAK <= i < DROP: continue
            if b >= 4 and i < FILL:                              # sawing sixteenths, up an octave in the chorus
                v = voice(chord_at(HALL, i), *((62, 74) if b < 8 else (74, 88))); put(s2, strings(v[(0, 2, 1, 2, 0, 3, 1, 2)[s % 8] % len(v)], .075, .8, s % 3, 4, short=True), i, (.30 if s % 4 == 0 else .24 if s % 2 == 0 else .15) * (1 if b < 8 else 1.1), sw(s), pan=-.45)
            put(p, tamb(int(r.integers(5)), .06 if s % 4 == 2 else .03), i, (.36 if s % 4 == 2 else .10 if s % 2 else .2) * (.7 if b < 8 else 1.1) * r.uniform(.85, 1.1), sw(s), pan=.5)
        if b >= 8 and b < 15:
            for s in (4, 12): put(p, snare(b % 4, 200, 1.0, .10), b * 16 + s, .42); put(p, boots(b % 5, 20), b * 16 + s, .34)
    for s, g in ((0, .30), (64, .28), (DROP, .75), (192, .5)): put(p, crash(int(s) % 3, 3.0, .9), s, g, pan=-.2)
    for i in range(8): put(p, tom((147, 147, 165, 165, 196, 196, 247, 294)[i], i % 2), FILL + i, .32 + .06 * i, sw(i), pan=(i - 4) / 6)
    for e, l, g in ((DROP, 5, .5), (256, 8, .5)): put(p, sweepnoise(l * .125, 700, 9000, e), e - l, g)
    for s, g in ((0, .30), (64, .30), (DROP, .55), (192, .45)): put(s2, bell(hz(62), 5.0, 1.7, 1.8, .25, 1.0, v=5), s, g * .6, pan=.25)
    x = rev(c, .36, 2.5, lo=250) + rev(s2, .26, 2.2, lo=350) + rev(p, .16, 1.6, lo=400)
    x = duck(x, hall_kicks(), .26, .02, .10)
    x = eq(x, ("hp", 130), ("pk", 300, -3, .7), ("pk", 620, -2.5, .9), ("pk", 1300, 2, .8), ("pk", 3000, 3, .7), ("hs", 6500, 3))
    return limit(hush(ride(sat(comp(x, -15, 2, .02, .16), 1.2), -3, -1.5, 0, .8)), .9)


# --- part B: a gritty lead calls, the cracked bell answers over its shoulder. In the second half the bell goes first and the lead snaps back
CALL = """-:3 ^F4:2 .D4:1 ^Bb4:2 -:1 .A4:1 -:6 | .E4:1 -:1 .G4:1 ^C5:3 Bb4:1 ^G4:2 -:7 | .F4:1 -:1 .A4:1 ^C5:3 D5:1 ^C5:2 -:7 | .Bb4:1 -:1 .Bb4:1 ^~D5:3 C5:1 .Bb4:1 ^A4:2 -:6
| .D4:1 -:1 .F4:1 ^Bb4:3 A4:1 ^F4:2 -:7 | .E4:1 -:1 .G4:1 ^C5:3 Bb4:1 ^G4:2 -:7 | .G4:1 -:1 .G4:1 ^C5:3 D5:1 ^Eb5:2 -:7 | ^~C#5:3 ^E5:3 C#5:1 A4:1 ^D5:1 -:7
| -:10 .G4:1 .Bb4:1 ^D5:2 .D5:2 | -:10 .F4:1 .A4:1 ^D5:2 .C5:2 | -:10 .Eb4:1 .G4:1 ^Bb4:2 .Bb4:2 | -:10 .E4:1 .G4:1 ^A4:2 .C#5:2
| -:10 ^D5:3 .Bb4:1 .G4:2 | -:10 ^E5:3 .C#5:1 .A4:2 | ^Eb5:3 .D5:1 ^Eb5:2 .G4:2 ^E5:3 .C#5:1 .E5:2 .A4:2 | ^D5:3 ^F5:3 ^D5:2 -:8"""
ANSWER = """^D5:3 -:7 .D5:1 .F5:1 ^Bb5:2 .A5:2 | -:9 ^E5:1 -:1 ^G5:1 -:4 | -:10 .F5:1 .A5:1 ^C6:2 .D6:2 | -:9 ^C#6:3 -:4
| -:10 .D5:1 .F5:1 ^Bb5:1 C6:1 ^D6:2 | -:9 ^G5:1 -:1 ^C6:1 ^E6:2 .C6:2 | -:9 .C6:1 -:1 Eb6:1 ^G6:2 .Eb6:2 | -:8 ^D6:2 -:6
| -:2 ^D6:3 .Bb5:1 ^G6:4 -:6 | -:2 ^A5:3 .D6:1 ^F6:4 -:6 | -:2 ^G5:3 .Bb5:1 ^Eb6:4 -:6 | -:2 ^E6:3 .C#6:1 ^A5:3 -:7
| -:1 ^D6:3 ^D6:3 .Bb5:1 ^G6:2 -:6 | -:1 ^E6:3 ^E6:3 .C#6:1 ^G6:2 -:6 | ^Eb6:3 .D6:1 ^Eb6:2 .G6:2 ^E6:3 .C#6:1 .E6:2 .A6:2 | ^D6:3 ^F6:3 ^D6:2 -:8"""
def hall_tune2():
    r = rs("hall_tune2"); bl = buf(); pl = buf(); br = buf(); lead = buf(); mb = buf(); C, W = parse(CALL), parse(ANSWER)
    sn = lambda m, L, v: snarl(m, L, v); dul = lambda m, L, v: damp(dulcimer(m, 1.5, v, 0), L * 1.1 + .03, .06)
    play_tune(lead, C, sn, .88, r, .95, late=2, jit=2); play_tune(bl, W, bz, 1.0, r, jit=2); play_tune(pl, W, dul, .50, r)
    for s, m, l, f in W:                                          # each answer is thrown back once, quieter, by the far wall
        if (s + l) % 16 == 0 and s < 240: put(mb, damp(musicbox(m + 12 if m < 82 else m, 1.0, .6, 4), .12), s + 3, .16, sw(s + 3))
    for b in range(1, 15):                                        # horns push just ahead of the beat: 3 + 3 + 2, never on one
        for s, g in ((3, .8), (6, 1.), (11, .9), (14, 1.)) if b >= 8 else ((6, .9), (15, .7)) if b >= 4 else ((6, .8),):
            if quiet_bar(b * 16 + s): continue
            v = voice(chord_at(HALLB, b * 16 + (s + 1 if s == 15 else s)), 57, 69)
            for i, m in enumerate(v[:3]): put(br, brass(m, .10 if s != 6 else .16, .9, b < 8, 2, 1.0, 21), b * 16 + s, .26 * g, sw(s) + i * 2)
    for s, m, l, f in C:                                          # second voice under the lead's second half
        if 64 <= s < DROP and "^" in f: v = [q for q in voice(chord_at(HALLB, s), m - 9, m - 3)]; put(br, brass(v[-1], round(l * .11, 3), .8, True, 2), s, .40, sw(s) + 4)
    for i, n in enumerate("D6 C#6 Bb5 A5 G5 F5 E5 C#5".split()): put(bl, damp(bronze(midi(n), 1., .8), .14), FILL + i, .44 + .05 * i, sw(i)); put(lead, snarl(midi(n) - 12, .09, .8), FILL + i, .30 + .03 * i, sw(i))     # tumbling down onto the D that starts either part
    x = rev(lead, .14, 1.5, lo=350) + rev(bl, .22, 1.9, lo=350) + rev(pl, .16, 1.7, lo=350) + rev(mb, .30, 2.2, lo=400) + rev(br, .20, 1.6, lo=300)
    x = duck(x, [s for s in hall_kicks_b() if s % 4 == 0], .10, .01, .06)
    x = eq(x, ("hp", 200), ("pk", 420, -2, .8), ("pk", 1500, 1.5, .7), ("pk", 2900, 1.5, .7), ("hs", 6000, 4))
    return limit(hush(sat(comp(x, -14, 2.2, .008, .11), 1.2)), .9)

CHOIRB = ["Bb2:8 D3:8 | C3:8 G2:8 | F2:8 A2:8 | G2:8 A2:4 -:4 | Bb2:8 D3:8 | C3:8 E3:8 | C3:8 G2:8 | A2:8 D3:2 -:6 | G2:6 Bb2:10 | D3:6 A2:10 | Eb3:6 Bb2:10 | A2:6 C#3:10 | G2:6 Bb2:10 | A2:6 C#3:10 | Eb3:8 A2:8 | D3:3 D3:3 D3:3 -:7",
 "F3:8 F3:8 | E3:8 E3:8 | F3:8 F3:8 | D3:8 E3:4 -:4 | F3:8 F3:8 | G3:8 G3:8 | G3:8 Eb3:8 | E3:8 F3:2 -:6 | D3:6 G3:10 | F3:6 F3:10 | G3:6 G3:10 | E3:6 G3:10 | D3:6 G3:10 | E3:6 G3:10 | G3:8 G3:8 | F3:3 F3:3 F3:3 -:7",
 "Bb3:8 Bb3:8 | C4:8 C4:8 | A3:8 C4:8 | Bb3:8 C#4:4 -:4 | D4:8 Bb3:8 | C4:8 C4:8 | C4:8 C4:8 | C#4:8 A3:2 -:6 | Bb3:6 D4:10 | A3:6 D4:10 | Bb3:6 Eb4:10 | C#4:6 E4:10 | D4:6 Bb3:10 | C#4:6 E4:10 | Bb3:8 C#4:8 | A3:3 A3:3 D4:3 -:7",
 "-:16 | -:16 | -:16 | -:16 | F4:8 F4:8 | E4:8 G4:8 | Eb4:8 G4:8 | G4:8 F4:2 -:6 | G4:6 Bb4:10 | A4:6 D5:10 | G4:6 Bb4:10 | A4:6 G4:10 | Bb4:6 D5:10 | C#5:6 E5:10 | Eb5:8 E5:8 | A5:3 A5:3 A5:3 -:7"]
HIGH = "D6:6 F6:10 | E6:6 G6:10 | G6:6 Eb6:10 | E6:8 D6:2 -:6 | Bb5:6 D6:4 Bb5:3 G5:3 | A5:6 F6:4 D6:3 A5:3 | Bb5:6 Eb6:4 D6:3 Bb5:3 | C#6:6 E6:4 G6:3 E6:3 | D6:6 Bb6:4 A6:3 G6:3 | E6:6 G6:4 A6:3 G6:3 | Eb6:4 G6:4 E6:4 A6:4 | D6:3 F6:3 D6:3 -:7"
def hall_choir2():
    """part B in full light: the singers lean ahead of the beat, the fiddles leave the tune and sing a line of their own, everyone else chops 3 + 3 + 2"""
    c = buf(2); s2 = buf(2); p = buf(2); r = rs("hall_choir2")
    for vi, line in enumerate(CHOIRB):
        for s, m, l, f in parse(line):
            if m < 45 and vi == 0: m += 12
            top = s >= DROP; g = (.6, .85, .9, .95)[vi] * (1.15 if top else .85); v1, v2 = ("e", "a") if top else ("o", "a") if s >= 64 else ("u", "o")
            put(c, choir_note(m, round(l * .125 - .04, 3), 1.0, vi + 4, 6 if vi < 3 else 7, v1, v2, 1.0 if vi < 3 else 1.14, att=.04, rel=.10, pan=((-.4, .4), (-.9, .2), (-.2, .9), (-.8, .8))[vi], bw=8000), s, g * .5, -20)
    for s, g in ((14, .6), (28, .8), (30, .9), (46, .6), (60, .8), (62, .9), (124, 1.2)):                 # the shouts stay where the crowd shouts
        for m in (50, 57, 62, 69): put(c, choir_note(m, .12, 1.0, m, 6, "o", "a", att=.010, rel=.05, breath=.10), s, g * .42)
    fid = lambda m, L, v: strings(m, L, v, 1, 6, vib=22, att=.03); tmp = buf(); play_tune(tmp, parse(HIGH, 4), fid, .62, r, .97, late=-6); s2 += np.stack([tmp, tmp * .8])
    for b in range(16):
        for s in range(16):
            i = b * 16 + s
            if BREAK <= i < DROP: continue
            if i < FILL and b >= 2 and s in (0, 3, 6, 8, 11, 14):     # short bows
                v = voice(chord_at(HALLB, i), *((57, 69) if b < 8 else (62, 76)))
                for k, m in enumerate(v[:4]): put(s2, strings(m, .085, .9, k, 4, short=True), i, (.30 if s in (3, 6, 11, 14) else .22) * (1 if b < 8 else 1.2), sw(s), pan=(-.6, .5, -.2, .7)[k])
            put(p, tamb(int(r.integers(5)), .06 if s in (3, 6, 11, 14) else .03), i, (.38 if s in (3, 6, 11, 14) else .12) * (.7 if b < 8 else 1.1) * r.uniform(.85, 1.1), sw(s), pan=.5)
        if b >= 8 and b < 15:
            for s, g in ((4, .42), (12, .42), (7, .16), (15, .2)): put(p, snare(b % 4, 200, 1.0, .10 if s % 4 == 0 else .03), b * 16 + s, g, sw(s))
            for s in (4, 12): put(p, boots(b % 5, 20), b * 16 + s, .34)
    for s, g in ((0, .24), (64, .28), (DROP, .75), (192, .5)): put(p, crash(int(s) % 3, 3.0, .9), s, g, pan=.2)
    for i in range(8): put(p, tom((294, 247, 247, 196, 196, 165, 147, 147)[i], i % 2), FILL + i, .32 + .06 * i, sw(i), pan=(4 - i) / 6)
    for e, l, g in ((DROP, 5, .5), (256, 8, .5)): put(p, sweepnoise(l * .125, 700, 9000, e + 1), e - l, g)
    for s, g in ((0, .30), (64, .30), (DROP, .55), (192, .45)): put(s2, bell(hz(62), 5.0, 1.7, 1.8, .25, 1.0, v=5), s, g * .6, pan=-.25)
    x = rev(c, .36, 2.5, lo=250) + rev(s2, .26, 2.2, lo=350) + rev(p, .16, 1.6, lo=400)
    x = duck(x, hall_kicks_b(), .26, .02, .10)
    x = eq(x, ("hp", 130), ("pk", 300, -3, .7), ("pk", 620, -2.5, .9), ("pk", 1300, 2, .8), ("pk", 3000, 3, .7), ("hs", 6500, 3))
    return limit(hush(ride(sat(comp(x, -15, 2, .02, .16), 1.2), -3, -1.5, 0, .8)), .9)


# ---------------------------------------------------------------- RUSH: the hall runs. Same tempo, twice the notes
# The rush in the game lasts about 14 s from its start, so the first two bars are the wind-up (riser, stomps, a clap roll, a hole) and everything lands on bar 3.
# Four phrases of 8 s, none like the one before: 1 wind-up and drop, 2 broken 3 + 3 + 2, 3 the big sung chorus, 4 the gallop. The riff has a part B on the same chords; drums and top layer always play.
RUSH = [[(0, "Dm")], [(0, "A7")], [(0, "Dm")], [(0, "Gm"), (8, "A7")], [(0, "Dm")], [(0, "Eb")], [(0, "Gm")], [(0, "A7")],
        [(0, "Bb")], [(0, "F")], [(0, "C")], [(0, "A7")], [(0, "Gm")], [(0, "Dm")], [(0, "Eb"), (8, "A7")], [(0, "Dm")]]
LAND = 32                   # the step where the beat lands
RIFF = """^D5:4 -:4 ^D5:4 -:4 | ^A5:4 -:12 | ^D5:2 .D5:1 F5:1 ^A5:2 G#5:1 A5:1 ^D6:3 C#6:1 ^A5:2 .F5:2 | ^G5:2 .G5:1 Bb5:1 ^D6:2 C#6:1 D6:1 ^E6:3 D6:1 ^C#6:2 .A5:2
| -:2 ^D5:1 .D5:1 -:2 ^F5:1 .F5:1 -:1 ^A5:3 G#5:2 ^A5:2 | -:2 ^Eb5:1 .Eb5:1 -:2 ^G5:1 .G5:1 -:1 ^Bb5:3 A5:2 ^Bb5:2 | ^D6:1 C#6:1 D6:1 Bb5:1 ^G5:1 Bb5:1 D6:1 G6:1 ^F6:2 .D6:2 ^Bb5:2 .G5:2 | ^A5:3 ^C#6:3 ^E6:2 -:2 ^G6:1 E6:1 C#6:1 A5:1 ^E6:2
| ^F6:6 .D6:2 ^F6:3 G6:3 F6:2 | ^C6:6 .A5:2 ^C6:3 D6:3 C6:2 | ^E6:6 .C6:2 ^E6:3 F6:3 G6:2 | ^A6:4 ^G6:2 E6:2 ^C#6:2 E6:2 ^G6:2 .E6:2
| ^G6:1 F6:1 D6:1 ^G6:1 F6:1 D6:1 ^Bb5:1 D6:1 ^G6:1 F6:1 D6:1 ^Bb5:1 A5:1 G5:1 ^Bb5:1 D6:1 | ^F6:1 E6:1 D6:1 ^F6:1 E6:1 D6:1 ^A5:1 D6:1 ^F6:1 E6:1 D6:1 ^A5:1 G#5:1 A5:1 ^D6:1 F6:1 | ^Eb6:2 G6:2 ^Bb6:3 G6:1 ^A6:3 G6:1 ^E6:2 C#6:2 | ^D6:3 ^A5:3 ^D5:2 -:8"""
RIFFB = """^A5:4 -:4 ^G#5:4 -:4 | ^A5:4 -:12 | ^D5:3 ^D5:3 ^C5:2 ^D5:3 F5:1 ^A4:2 .C5:2 | ^Bb4:3 ^Bb4:3 ^D5:2 ^C#5:3 E5:1 ^G5:2 .E5:2
| ^A5:1 .A5:1 -:2 ^F5:1 .F5:1 -:2 ^D5:1 .D5:1 -:1 ^F5:1 G5:1 G#5:1 A5:2 | ^Bb5:1 .Bb5:1 -:2 ^G5:1 .G5:1 -:2 ^Eb5:1 .Eb5:1 -:1 ^G5:1 A5:1 Bb5:1 D6:2 | ^D6:3 .Bb5:1 ^D6:3 .Bb5:1 ^G5:2 A5:2 ^Bb5:2 D6:2 | ^C#6:2 .A5:2 ^E6:2 .C#6:2 -:2 ^A5:1 Bb5:1 C#6:1 D6:1 E6:2
| -:2 ^D6:2 ^F6:4 -:2 ^D6:2 ^Bb5:4 | -:2 ^C6:2 ^F6:4 -:2 ^C6:2 ^A5:4 | -:2 ^C6:2 ^G6:4 -:2 ^E6:2 ^C6:4 | -:2 ^E6:2 ^A6:4 ^G6:2 .E6:2 ^C#6:2 .A5:2
| ^G5:1 Bb5:1 D6:1 Bb5:1 ^G5:1 Bb5:1 D6:1 G6:1 ^F6:1 D6:1 Bb5:1 D6:1 ^G5:2 ^Bb5:2 | ^A5:1 D6:1 F6:1 D6:1 ^A5:1 D6:1 F6:1 A6:1 ^G#6:1 F6:1 D6:1 F6:1 ^A5:2 ^D6:2 | ^G6:3 Eb6:1 ^Bb5:2 Eb6:2 ^E6:3 C#6:1 ^A5:2 C#6:2 | ^D6:3 ^F5:3 ^D5:2 -:8"""
def rush_kicks():
    P = {0: (0,), 1: (0,), 3: (0, 4, 7, 8, 12, 15), 7: (0, 4), 15: (0, 3, 6)}
    return [b * 16 + s for b in range(16) for s in P.get(b, ((0, 4, 8, 12), (0, 3, 6, 8, 11, 14), (0, 4, 8, 12), (0, 4, 6, 8, 12, 14))[b // 4])]
def climbtone(dur, m0, m1, seed=0):
    """the riser's voice: a reed note pulled up while its colour opens"""
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur; y = np.zeros(n)
    for c in (0, 7, 12.1): y += additive(hz(m0 + c + (m1 - m0) * u ** 1.7), lambda fr, tt: lp(fr, 350 + 4200 * (tt / dur) ** 2, 1.5, .4), 8000, seed=("ct", seed, c), spread=1.)
    return norm(fade(y * u ** 1.4 * (1 + .35 * np.sin(2 * np.pi * np.cumsum(4 + 12 * u) / SR)), 900))
def rush_drive():
    r = rs("rush_drive"); d = buf(); sn = buf(); h = buf(); bs = buf(); w = buf()
    def LOW(s): m = ROOT[chord_at(RUSH, s)]; return m - 12 if m == 48 else m if m > 35 else m + 12
    for s in rush_kicks(): put(d, thump(s % 4, 235., 1800., .55, .26, .042), s, .55 if s < LAND else 1.0 if s % 4 == 0 else .7)
    # the wind-up: the crowd stamps the beat, hands start to roll, everything rises, then a hole
    for i, s in enumerate((0, 4, 8, 12, 16, 20, 24, 28)): put(w, boots(i % 5, 26, .008), s, .30 + .035 * i); put(w, stomp(i % 5, 16, .008), s, .16 + .02 * i)
    for i, s in enumerate((6, 14, 16, 18, 20, 21, 22, 23, 24, 24.67, 25.33, 26, 26.5, 27, 27.5, 28)): put(w, clap(i % 6, 11), s, .16 + .026 * i, r.uniform(-1, 2)); put(w, snare(i % 4, 215 + 5 * i, 1., .035), s, .02 * i)
    for i, s in enumerate((22, 23, 24, 25, 26, 27, 28)): put(w, tom((147, 147, 165, 196, 220, 247, 294)[i], i % 2), s, .14 + .04 * i)
    for s in range(0, 28, 2): put(w, growl(38 if s < 16 else 45, .13, .9 if s % 4 == 0 else .75, 0, .35, .5 + s / 28), s, .34 + .012 * s); put(w, shaker(s % 6), s, .22 + .012 * s)          # one low string, knocking in eighths
    put(w, sweepnoise(29.5 * .125, 350, 9500, "rush"), 0, .60); put(w, climbtone(29.5 * .125, 50, 69), 0, .34)
    put(w, hey(3, 20, 60, 9., 1.2, .22, .4), 28, .62); put(w, hey(8, 10, 69, 9., 1.35, .2, .4), 28, .34)
    for b in range(2, 16):
        ph = b // 4; roll = {7: 8, 11: 12, 15: 8}.get(b, 99)                   # snare rolls, growing, twice as fast at the end
        for s, g in (((2, .62), (6, .74), (10, .62), (14, .74)), ((4, 1.), (12, 1.), (7, .26), (15, .34)), ((4, .95), (12, .95), (2, .26), (6, .3), (10, .26), (14, .3)), ((2, .66), (3, .30), (6, .78), (10, .66), (11, .30), (14, .74), (15, .42)))[ph]:
            if s >= roll: continue
            put(sn, snare(int(r.integers(4)), 215 if ph != 1 else 195, 1.1, .055 if ph != 1 else .09), b * 16 + s, g); put(sn, clap(int(r.integers(6)), 8 if ph != 2 else 14), b * 16 + s, g * (.45 if ph != 2 else .75))
        for s in ((5, 9, 13), (1, 10), (7, 15), (5, 13))[ph]:
            if s < roll: put(sn, snare(s % 4, 230, 1., .03), b * 16 + s, .42 if s == 9 else .28, sw(s) * .4)
        if ph == 1 and roll == 99:                                             # skulls and rims carry the broken bars
            for s, k in ((0, 0), (3, 1), (6, 2), (9, 3), (11, 1), (14, 4)): put(sn, bone(k, 1150. + 180 * k), b * 16 + s, .42, sw(s) * .4)
            for s in (8, 10, 13): put(sn, tom((196, 220, 165)[s % 3], s % 2), b * 16 + s, .36)
        if roll < 99:
            q = np.arange(roll, 16, .5) if b in (7, 15) else np.arange(roll, 16, 1.)
            for i, s in enumerate(q): put(sn, snare(i % 4, 220 + 3 * i, 1., .045), b * 16 + s, .26 + .5 * (i / len(q)) ** 1.3)
            for i, s in enumerate(range(roll, 16)): put(sn, tom((294, 294, 247, 247, 220, 220, 196, 196)[i % 8], i % 2), b * 16 + s, .34)
        for s, g in (((4, .8), (12, 1.)) if roll > 12 else ((4, .8),) if b != 15 else ((0, 1.), (3, 1.), (6, 1.))): put(sn, boots(int(r.integers(5)), 16), b * 16 + s, .45 * g)
        for s in range(16):
            if b == 15 and s > 6: break
            if ph == 1:                                                        # hats step back to 3 + 3 + 2, the shaker walks on
                if s in (0, 3, 6, 8, 11, 14): put(h, hat(int(r.integers(4)), .03), b * 16 + s, .72 * r.uniform(.9, 1.1), sw(s) * .4)
            else: put(h, hat(int(r.integers(4)), .018, open_=(s % 4 == 2 and ph == 2)), b * 16 + s, (.70 if s % 4 == 2 else .74 if s % 2 else .42) * r.uniform(.88, 1.1), sw(s) * .4)
            put(h, shaker(int(r.integers(6))), b * 16 + s, (.80 if s % 2 else .30) * (.6 if ph == 1 else 1) * r.uniform(.85, 1.1), sw(s) * .4 - 10)
            if ph == 2 and s % 2 == 0: put(h, tamb(s % 5), b * 16 + s + 1, .22, sw(1) * .4)
            if ph == 3 and s % 4 != 1: put(h, tamb(s % 5, .03), b * 16 + s, .26 if s % 4 == 2 else .15, sw(s) * .4)
        LINE = (((0, 0, .9), (2, 12, .7), (3, 0, .7), (4, 0, .9), (6, 12, .7), (7, 0, .7), (8, 0, .9), (10, 12, .7), (11, 0, .7), (12, 0, .9), (14, 7, .7), (15, 12, .7)),
                ((0, 0, 2.2), (3, 0, 2.2), (6, 12, 1.4), (8, 0, 2.2), (11, 7, 2.2), (14, 12, .8), (15, 7, .7)),
                tuple((s, 12 * (s % 4 == 2), 1.5) for s in range(0, 16, 2)),
                tuple((s, (0, 0, 12, 0, 7, 0, 12, 0)[s % 8], .8) for s in range(16)))[ph]
        if b == 7: LINE = ((0, 0, 1.4), (4, 0, 1.4))
        if b == 15: LINE = ((0, 0, 2.4), (3, 0, 2.4), (6, 0, 1.8))
        for s, o, l in LINE: put(bs, growl(LOW(b * 16 + s) + o, round(l * .125, 3), .98 if s % 4 == 0 else .85, 0, .35, 1.5), b * 16 + s, .62 if ph != 3 or s % 4 == 0 else .52, sw(s) * .4)
    for b, g in ((2, .85), (4, .35), (8, .65), (12, .5)): put(h, crash(b % 3), b * 16, g)
    put(d, giant(1, 62.), LAND, .5); put(d, thump(3, 215., 2400., .6, .3, .08), LAND, .5)                  # the landing
    low_ = duck(eq(bs, ("hp", 55), ("pk", 820, 4, .7)), rush_kicks(), .5, .015, .06)
    x = d * .9 + rev(sn, .13, 1.1, lo=350) + rev(h, .08, 1.1, lo=600) + rev(low_, .05, 1.0, lo=300)
    x = eq(x, ("hp", 42), ("ls", 100, -.5), ("pk", 1700, 1.5, .7), ("hs", 6000, 3)) + .95 * eq(rev(w, .22, 1.5, lo=300), ("hp", 60))
    return limit(sat(comp(x, -10, 2.5, .008, .07), 1.4), .92)
def rush_riff2(): return rush_riff(RIFFB, True)
def rush_riff(text=RIFF, B=False):
    """each phrase has its own band: all together, then short horns, then fiddles and open horns singing, then hammers racing. Part B gives the lead to the gritty horn"""
    r = rs("rush_riff" + "2" * B); br = buf(); og = buf(); bl = buf(); pl = buf(); ld = buf(); Q = parse(text)
    P = lambda *w: [q for q in Q if q[0] >= LAND and int(q[0] // 64) in w]
    dul = lambda m, L, v: damp(dulcimer(m, 1.0, v, 0), L + .03, .05)
    horn = lambda m, L, v: brass(m - 12, L, v, False, 3, 1.25, growl=.2, vib=8); mut = lambda m, L, v: brass(m, L, v, True, 3, 1.2, 4)
    fid = lambda m, L, v: strings(m, L, v, 2, 5, short=L < .2, att=.012)
    for s, m, l, f in Q:                                    # the wind-up: one bell, tolling
        if s < LAND: put(bl, damp(bronze(m, 1.4, .9), .9, .2), s, .62); put(bl, damp(bronze(m - 12, 1.4, .8, 1), .9, .2), s, .30)
    for w, g in ((0, (.85, .5, .75, .0, .42)), (1, (.45, .35, .30, .80, .30)), (2, (.55, .30, .80, .0, .62)), (3, (.80, .70, .45, .0, .50))):
        n = P(w); L = .8 if w != 2 else .92
        if B: g = (g[0] * .55, g[1], g[2] * .45, g[3] * .5, g[4])
        play_tune(bl, n, bz, g[0], r, jit=2); play_tune(pl, n, dul, g[1], r)
        play_tune(br, n, horn, g[2], r, L, late=0, jit=2)
        if g[3]: play_tune(br, n, mut, g[3], r, L, late=0, jit=2)
        play_tune(br, n, fid, g[4], r, L, late=0, jit=2)
        if B: play_tune(ld, n, lambda m, L, v: snarl(m if m < 80 else m - 12, L, v), .62, r, .9, late=0, jit=2)
    for s, m, l, f in P(2):                                 # second voice under the chorus
        if l >= 3: v = voice(chord_at(RUSH, s), m - 9, m - 3); put(br, brass(v[-1], round(l * .11, 3), .8, False, 2, 1.1), s, .30, sw(s) + 4)
    STAB = ((2, 3, 6, 10, 11, 14), (0, 4, 8, 12), (0, 8), (2, 6, 10, 14)) if not B else ((0, 6, 12, 14), (2, 6, 10, 14), (0, 6, 12), (0, 3, 6, 8, 11, 14))
    for b in range(2, 16):                                  # organ
        for s in STAB[b // 4]:
            if (b in (7, 15) and s > 4) or (b == 11 and s > 8): continue
            long = b // 4 == 2
            for m in voice(chord_at(RUSH, b * 16 + s), 65, 77) if not long else voice(chord_at(RUSH, b * 16 + s), 57, 72): put(og, organ(m, .80 if long and not B else .5 if long else .06, .7, 2), b * 16 + s, .085 if long else .17 if s % 2 == 0 else .11, sw(s) * .4)
    og = sat(og * 2.2, 2.0) * .55
    x = rev(bl, .14, 1.4, lo=400) + rev(pl, .12, 1.3, lo=400) + rev(br, .14, 1.5, lo=350) + rev(og, .12, 1.4, lo=350) + rev(ld, .12, 1.4, lo=350)
    x = duck(x, [s for s in rush_kicks() if s % 4 == 0], .15, .01, .05)
    x = eq(x, ("hp", 190), ("pk", 400, -2, .8), ("pk", 2600, 2.5, .7), ("hs", 7000, 3))
    return limit(sat(comp(x, -13, 2.5, .008, .09), 1.4), .9)
def rush_high():
    """the scream on top: fiddles sawing sixteenths, a high counter tune on tubular bells, shouts, risers"""
    r = rs("rush_high"); tb = buf(); hy = buf(); rz = buf(); mb = buf(); st = buf()
    UP = "-:16 | -:16 | ^A6:8 F6:8 | ^G6:8 ^E6:8 | -:8 ^D6:2 F6:2 ^A6:4 | -:8 ^Eb6:2 G6:2 ^Bb6:4 | ^Bb6:6 G6:2 D6:8 | ^E6:4 ^G6:4 ^A6:8 | ^Bb5:3 D6:3 F6:2 ^Bb6:8 | ^A5:3 C6:3 F6:2 ^A6:8 | ^G5:3 C6:3 E6:2 ^G6:8 | ^A5:3 C#6:3 E6:2 ^A6:8 | G6:4 D6:4 ^Bb6:8 | F6:4 A6:4 ^D6:8 | ^G6:8 ^A6:8 | ^D6:3 ^D6:3 ^D6:2 -:8"
    for s, m, l, f in parse(UP): put(tb, damp(tubular(m, 2.4, .9 if "^" in f else .75), max(.25, l * .14), .12), s, .50, sw(s) * .4); put(st, strings(m, round(l * .122, 3), .9, 0, 6, vib=24, att=.03), s, .42, -8)
    for i in range(20): put(st, strings((74, 76, 77, 79, 81)[i // 4], .07, .8, i % 3, 4, short=True), 8 + i, .10 + .016 * i)          # fiddles creep up in the wind-up
    FIG = ((0, 1, 2, 1, 3, 2, 1, 2), (0, 0, 2, 3, 1, 1, 3, 2), (0, 1, 2, 3, 4, 3, 2, 1), (3, 2, 0, 3, 2, 0, 1, 2))
    for b in range(2, 16):
        ph = b // 4
        for s in range(16):
            if (b in (7, 15) and s > 7) or (ph == 1 and s % 4 < 2): continue            # phrase 2 only answers, in pairs
            v = voice(chord_at(RUSH, b * 16 + s), *((74, 86), (77, 89), (77, 94), (74, 91))[ph]); acc = s % 8 in (0, 3, 6) if ph == 3 else s % 4 == 0
            put(st, strings(v[FIG[ph][s % 8] % len(v)], .07, .9, s % 3, 4, short=True), b * 16 + s, (.5 if acc or ph == 1 else .34) * r.uniform(.92, 1.08) * (1.25 if s % 2 else 1), sw(s) * .4)
            if s % 2 and ph != 1: put(mb, musicbox(v[(s * 3 + b) % len(v)], .6, .7, 3), b * 16 + s, .16, sw(s) * .4)
    HEY = {2: (0, 12), 3: (12,), 4: (0, 6), 5: (0, 6), 6: (0, 6), 7: (4, 12), 11: (4, 12), 12: (4, 12), 13: (4, 12), 14: (4, 8, 12)}
    for b in range(2, 15):
        for s in HEY.get(b, (12,)): g = .95 if s != 12 or b in (7, 11, 14) else .55; put(hy, hey((b + s) % 5, 16, 60, 9., 1.1, .24, .4), b * 16 + s, g); put(hy, hey(5 + s % 3, 8, 70, 9., 1.3, .2, .4), b * 16 + s, .45)
    for e, l, g in ((30, 24, .6), (64, 6, .3), (128, 8, .7), (192, 8, .5)): put(rz, sweepnoise(l * .125, 600, 10000, e), e - l, g)
    for b in (2, 8): put(rz, sweepnoise(1.2, 7000, 500, b, up=False), b * 16, .35)
    x = rev(tb, .24, 1.9, lo=400) + rev(mb, .2, 1.8, lo=500) + rev(st, .16, 1.6, lo=400) + rev(hy, .22, 1.5, lo=350) + rev(rz, .16, 1.6, lo=400)
    x = eq(x, ("hp", 260), ("pk", 3200, 2, .8), ("hs", 7500, 3))
    return limit(sat(comp(x, -14, 2.2, .008, .11), 1.25), .9)


# ---------------------------------------------------------------- BOSS: half the speed, twice the size. 700 to 2500 Hz is kept low so his warning horn cuts through
BOSS = [[(0, "Dm")], [(0, "Dm")], [(0, "Eb")], [(0, "A7")], [(0, "Dm")], [(0, "Bb")], [(0, "Gm")], [(0, "A7")]] + HALL[:8]
def GAP(x, g=-4.5): return eq(x, ("pk", 1000, g, .9), ("pk", 1850, g, .9))
def boss_hits(): return [b * 16 + s for b in range(16) for s in ((0, 8) if b == 15 else (0, 6) if b % 2 == 0 else (0, 6, 10))]
def boss_drums():
    r = rs("boss_drums"); g_ = buf(); an = buf(); sm = buf()
    for s in boss_hits():
        a = 1.0 if s % 16 == 0 else .66
        put(g_, giant(s % 3, 62.), s, a * .55); put(g_, damp(giant(3 + s % 3, 208., .7), .12, .06), s, a * .62); put(g_, thump(s % 4, 215., 2900., .6, .3, .08), s, a * .8); put(sm, boots(s % 5, 22, .009), s, .4 * a)
    for b in range(16):
        if b != 15:
            put(an, anvil(b % 3, 1174.7, .4), b * 16 + 8, .5); put(g_, snare(b % 4, 205, 1.3, .13), b * 16 + 8, .85); put(sm, boots(b % 5, 24, .010), b * 16 + 8, .8); put(sm, clap(b % 5, 14, .011), b * 16 + 8, .5); put(g_, tom(247, b % 2), b * 16 + 8, .55)
        if b % 4 == 3 and b != 15:
            for i, s in enumerate((10, 11, 12, 13, 14, 15)): put(g_, tom((294, 294, 247, 247, 220, 196)[i], i % 2), b * 16 + s, .5 + .07 * i, sw(s))
        for s in range(0, 16, 2 if b < 8 else 1):              # a tick that never lets go; doubles in the second half
            if b == 15 and s > 8: break
            put(sm, hat(s % 4, .02), b * 16 + s, (.22 if s % 4 else .32) * (1.2 if b >= 8 else 1) * r.uniform(.85, 1.1), sw(s))
            if b >= 8 and s % 4 == 2: put(sm, tamb(b % 5), b * 16 + s, .30)
        if b >= 8 and b != 15: put(g_, thump(1, 230., 2900.), b * 16 + 4, .5); put(g_, thump(2, 230., 2900.), b * 16 + 12, .5)
        if b % 2 == 1 and b != 15: put(sm, chain(b % 5, 22, .4), b * 16 + 11, .22)
    for i in range(6): put(g_, snare(i % 4, 205, 1., .05), 15 * 16 + 10 + i, .3 + .09 * i); put(g_, tom((196, 196, 220, 220, 247, 294)[i], i % 2), 15 * 16 + 10 + i, .4 + .08 * i)
    put(sm, crash(1), 0, .4); put(sm, crash(2), 128, .6)
    x = rev(g_, .18, 1.7, lo=200) + rev(an, .30, 2.4, lo=350) + rev(sm, .20, 1.7, lo=350)
    x = GAP(eq(x, ("hp", 38), ("ls", 110, 1), ("pk", 330, 2.0, .7), ("pk", 3600, 6, .8), ("hs", 6500, 5)), -2.5)
    return limit(sat(comp(x, -11, 2.5, .012, .13), 1.4), .92)
OST = {"Dm": "^D2:3 D2:3 ^Eb2:2 D2:3 .D2:1 C#2:2 A2:2", "Eb": "^Eb2:3 Eb2:3 ^F2:2 Eb2:3 .Eb2:1 D2:2 Bb2:2", "A7": "^A2:3 A2:3 ^Bb2:2 A2:3 .A2:1 G2:2 E2:2", "Bb": "^Bb2:3 Bb2:3 ^C3:2 Bb2:3 .Bb2:1 D3:2 F2:2", "Gm": "^G2:3 G2:3 ^A2:2 G2:3 .G2:1 F2:2 D2:2"}
def boss_low():
    r = rs("boss_low"); br = buf(); og = buf(); lo = buf()
    for b in range(16):
        c = BOSS[b][0][1]; line = OST[c]
        if b == 11: line = "^G2:3 G2:3 ^Bb2:2 A2:3 .A2:1 G2:2 E2:2"
        if b == 15: line = "^A2:2 G2:2 E2:2 C#2:2 ^D2:3 -:5"
        for s, m, l, f in parse(line, b):
            L = round(l * .125 * (.62 if l == 3 else .8), 3); v = .97 if "^" in f else .82
            put(br, brass(m + 12, L, v, False, 3, .62, growl=.2, vib=4), s, .62, sw(s) + r.uniform(-3, 3)); put(lo, growl(m, L, v, 0, .5, .55), s, .85, sw(s)); put(lo, tuba(m + 12, L, v, 0, .6), s, .42, sw(s))
            if "^" in f: put(br, brass(m + 24, L, .85, False, 2, .5, 1, growl=.25), s, .30, sw(s))
        for m in voice(c, 50, 66)[:4]: put(og, organ(m, 1.85 if b != 15 else 1.2, .7, 0, (.2, 1, .8, .2, .1, .05, 0, 0), .1), b * 16, .06 if b < 8 else .08)
    og = duck(sat(og * 2, 1.2) * .5, boss_hits(), .5, .03, .2); lo = duck(lo, boss_hits() + [b * 16 + 8 for b in range(16)], .4, .03, .08)
    x = rev(br, .18, 2.0, lo=250) + rev(og, .22, 2.4, lo=300) + rev(lo, .06, 1.4, lo=280)
    x = GAP(eq(x, ("hp", 42), ("ls", 130, 0), ("pk", 400, 3, .7), ("hs", 3500, 6)))
    return limit(sat(comp(x, -13, 2.5, .012, .13), 1.4), .9)
BCH = ["D2:16 | D2:16 | Eb2:16 | C#2:16 | D2:3 D2:3 D2:2 D2:4 F2:4 | Bb2:3 Bb2:3 Bb2:2 Bb2:4 F2:4 | G2:3 G2:3 G2:2 G2:4 Bb2:4 | A2:8 A2:8",
       "A2:16 | G#2:16 | Bb2:16 | A2:16 | A2:3 A2:3 A2:2 A2:4 A2:4 | D3:3 D3:3 D3:2 D3:4 Bb2:4 | D3:3 D3:3 D3:2 D3:4 G3:4 | C#3:8 G3:8",
       "D3:8 F3:8 | F3:8 D3:8 | G3:8 Eb3:8 | E3:8 G3:8 | F3:3 F3:3 G#3:2 A3:4 F3:4 | F3:3 F3:3 G3:2 Bb3:4 F3:4 | G3:3 G3:3 A3:2 Bb3:4 D4:4 | C#4:8 Bb3:8",
       "-:16 | A3:8 B3:8 | Bb3:8 Bb3:8 | A3:8 C#4:8 | D4:3 D4:3 D4:2 E4:4 D4:4 | D4:3 D4:3 E4:2 F4:4 D4:4 | Bb3:3 D4:3 D4:2 G4:4 G4:4 | E4:8 G4:8"]
BCH = [a + " | " + b for a, b in zip(BCH, [" | ".join(q.split(" | ")[:8]) for q in CHOIR[:3]] + ["D4:8 F4:8 | E4:8 C#4:8 | D4:8 A4:8 | G4:8 E4:4 -:4 | F4:8 A4:8 | G4:8 E4:8 | G4:8 Bb4:8 | A4:8 A4:2 -:6"])]
def boss_choir():
    c = buf(2); bl = buf(2); a = buf(2)
    for vi, line in enumerate(BCH):
        for s, m, l, f in parse(line):
            ch = 64 <= s < 112; v1, v2 = ("u", "o") if s < 64 else ("o", "o")          # dark vowels: their colour sits below the gap
            put(c, choir_note(m + (12 if vi == 0 else 0), round(l * .125 * (.8 if ch else 1) - .02, 3), 1.0, vi, 6, v1, v2, .92 if vi < 3 else 1.0, att=.025 if ch else .06, rel=.09 if ch else .13, breath=.05, pan=((-.5, .5), (-.9, .3), (-.3, .9), (-.8, .8))[vi]), s, (.7, .85, .9, .8)[vi] * .5 * (1.15 if ch else 1), -8 if ch else -20)
            if s >= 128: put(a, strings(m, round(l * .125, 3), .7, vi, 5, dark=.8), s, .22, -15, pan=(0, -.6, .6, .1)[vi])
    for s, g in ((0, 1), (32, .7), (64, .9), (96, .6), (128, 1), (160, .7), (192, .9), (216, .7)):      # the split bell: two notes that hate each other
        put(bl, bell(hz(50), 5.5, 1.7, 2.6, .5, 1.0, v=7), s, g * .42, pan=-.4); put(bl, bell(hz(51) * 1.006, 5.5, 1.3, 3.4, .3, .9, v=8), s, g * .30, 9, pan=.4)
    for e, l, g in ((128, 8, .35), (256, 6, .35)): put(a, sweepnoise(l * .125, 2500, 10000, e), e - l, g)
    x = rev(c, .32, 2.6, lo=240) + rev(bl, .26, 2.6, lo=300) + rev(a, .24, 2.2, lo=300)
    x = duck(x, boss_hits() + [b * 16 + 8 for b in range(16)], .3, .03, .14)
    x = GAP(eq(x, ("hp", 110), ("pk", 3600, 5, .8), ("hs", 6000, 4)))
    return limit(ride(sat(comp(x, -15, 2.2, .03, .2), 1.2), -2.5, -.5, 0, 1), .9)
BHOOK = " | ".join([A1, A2])                             # the hall's own hook comes back an octave down, in the horns
def boss_fast():
    r = rs("boss_fast"); st = buf(); hi = buf(); br = buf()
    RUN = ["D4 E4 F4 E4 D4 C#4 D4 A3 D4 E4 F4 G4 A4 G4 F4 E4", "D4 F4 A4 F4 D4 F4 G#4 F4 D4 F4 A4 F4 G#4 F4 E4 D4", "Eb4 F4 G4 F4 Eb4 D4 Eb4 Bb3 Eb4 G4 Bb4 G4 Eb4 G4 F4 Eb4", "C#4 E4 G4 E4 A4 G4 E4 C#4 Bb4 A4 G4 E4 C#4 E4 G4 A4",
           "D4 E4 F4 E4 D4 C#4 D4 A3 D4 E4 F4 G4 A4 G4 F4 E4", "D4 F4 Bb4 F4 D4 F4 Bb4 F4 Bb4 A4 G4 F4 E4 F4 D4 F4", "G4 D4 G4 A4 Bb4 A4 G4 D4 G4 Bb4 A4 G4 F4 Eb4 D4 C4", "A3 C#4 E4 G4 Bb4 G4 E4 C#4 A3 C#4 E4 A4 Bb4 A4 G4 E4"]
    for b in range(16):
        if b < 8: ns = [midi(n) for n in RUN[b].split()]
        else: ns = [(lambda v: v[(0, 2, 1, 2, 3, 2, 1, 2)[s % 8] % len(v)])(voice(chord_at(BOSS, b * 16 + s), 55, 70)) for s in range(16)]
        for s, m in enumerate(ns):
            if b == 15 and s > 8: break
            a = (.8 if s % 4 == 0 else .62 if s % 2 == 0 else .52) * r.uniform(.92, 1.06)
            put(st, strings(m, .075, .9, s % 3, 4, short=True), b * 16 + s, a * (.85 if b < 8 else .6), sw(s) * .5 + r.uniform(-3, 3))
            put(st, hat(s % 4, .010), b * 16 + s, .10 * a)
            if s % 2 == 0: put(hi, musicbox(ns[s] + 36 if ns[s] + 36 < 103 else ns[s] + 24, .5, .7, 1), b * 16 + s, .16 * a)       # frost above the gap
    q = [(s + 128, m - 12, l, f) for s, m, l, f in parse(BHOOK)]
    play_tune(br, q, lambda m, L, v: brass(m, L, v, False, 3, .75, growl=.12), .85, r, .86); play_tune(br, [(s + 64, m - 12, l, f) for s, m, l, f in parse(HARM, 8)], lambda m, L, v: brass(m, L, v, False, 2, .6, 1), .35, r, .86)
    play_tune(br, q, lambda m, L, v: damp(bronze(m + 12, 1.2, v, 0, .8), L * 1.2, .06), .55, r, jit=2)
    for s, m, l, f in q: put(br, dulcimer(m, 1.2, .8), s, .3, sw(s))
    x = rev(st, .16, 1.8, lo=350) + rev(hi, .26, 2.2, lo=600) + rev(br, .16, 1.8, lo=300)
    x = GAP(eq(x, ("hp", 190), ("pk", 430, 2.5, .7), ("pk", 4200, 9, .7), ("hs", 7500, 6)))
    return limit(ride(sat(comp(x, -15, 2.2, .01, .12), 1.3), -1, 0, .5, 1), .9)


# --- part B of the boss: he stands up. Eight bars with one blow to the half bar, the hall's hook at half speed; then eight bars that climb a step each, faster and faster, to the note that starts either part
BOSSB = [[(0, c)] for c in "Dm Dm Gm A7 Bb F Gm A7 Dm Eb F Gm A7 Bb C A7".split()]
HEAVY = "^D2:6 .D2:2 ^D2:6 .C#2:2 | ^D2:6 .F2:2 ^G#2:4 ^A2:4 | ^G2:6 .G2:2 ^G2:6 .Bb2:2 | ^A2:6 .G2:2 ^E2:4 ^C#2:4 | ^Bb2:6 .Bb2:2 ^Bb2:6 .A2:2 | ^F2:6 .F2:2 ^A2:4 ^F2:4 | ^G2:6 .G2:2 ^D2:6 .G2:2 | ^A2:4 ^G2:4 ^E2:4 ^C#2:4"
def climb():
    """bass of bars 9 to 16: eighths, then 3 + 3 + 2, then sixteenths, one step of the scale higher every bar"""
    out = []
    for b, (m, nx) in enumerate(((38, 39), (39, 41), (41, 43), (43, 45), (45, 46), (46, 48), (48, 49))):
        i = 128 + b * 16
        if b < 2: n = [(s, m + 12 * (s % 4 == 2), 2, "^" if s % 8 == 0 else ".") for s in range(0, 14, 2)] + [(14, nx, 2, "^")]
        elif b < 4: n = [(s, m + o, l, "^") for s, o, l in ((0, 0, 3), (3, 0, 3), (6, 12, 2), (8, 0, 3), (11, 0, 3))] + [(14, nx, 2, "^")]
        else: n = [(s, m + (0, 0, 12, 0)[s % 4], 1, "^" if s % 4 == 0 else ".") for s in range(16)]
        out += [(i + s, q, l, f) for s, q, l, f in n]
    return out + parse("^A2:2 ^C#3:2 ^E3:2 ^G3:2 ^A3:3 -:5", 15)
def boss_low2():
    r = rs("boss_low2"); br = buf(); og = buf(); lo = buf(); g_ = buf()
    for s, m, l, f in parse(HEAVY) + climb():
        L = round(l * .125 * (.86 if l > 3 else .75), 3); v = .97 if "^" in f else .82; up = s >= 128
        put(lo, growl(m, L, v, 0, .5, .75 if not up else .6 + .06 * ((s - 128) // 16)), s, .85, sw(s)); put(lo, tuba(m + 12, L, v, 0, .7), s, .5, sw(s))
        if "^" in f:
            put(br, brass(m + 12, L, v, False, 3, .8, growl=.3, vib=4), s, .72, sw(s) + r.uniform(-3, 3)); put(br, brass(m + 19 if not up else m + 24, L, .85, False, 2, .6, 1, growl=.25), s, .34, sw(s))
    for b in range(8):                                        # a door falls shut twice in every bar
        for s, g in ((0, 1.), (8, .8)): put(g_, giant(b % 3, 62.), b * 16 + s, .42 * g); put(g_, damp(giant(3 + b % 3, 208., .7), .16, .07), b * 16 + s, .5 * g); put(g_, anvil(b % 3, 440., .5), b * 16 + s, .22 * g)
    for b in range(16):
        for m in voice(BOSSB[b][0][1], 50, 66)[:4]: put(og, organ(m, 1.85 if b != 15 else 1.2, .7, 0, (.2, 1, .8, .2, .1, .05, 0, 0), .1), b * 16, .05 if b < 8 else .05 + .006 * (b - 8))
    og = duck(sat(og * 2, 1.2) * .5, boss_hits(), .5, .03, .2); lo = duck(lo, boss_hits() + [b * 16 + 8 for b in range(16)], .3, .03, .08)
    x = rev(br, .20, 2.2, lo=250) + rev(og, .22, 2.4, lo=300) + rev(lo, .06, 1.4, lo=280) + rev(g_, .22, 2.2, lo=220)
    x = GAP(eq(x, ("hp", 42), ("ls", 130, 0), ("pk", 400, 3, .7), ("hs", 3500, 6)))
    return limit(ride(sat(comp(x, -13, 2.5, .012, .13), 1.4), -.5, -.5, -1, 1.2), .9)
_h = lambda ns: " | ".join("%s:6 -:2 %s:6 -:2" % tuple((q + " " + q).split()[:2] if " " not in q else q.split()) for q in ns.split(", "))
BCHB = [_h("D3, D3, G2, A2, Bb2, F2, G2, A2") + " | D3:16 | Eb3:16 | F3:16 | G3:16 | A3:8 A3:8 | Bb3:8 Bb3:8 | C4:4 C4:4 C4:4 C4:4 | A3:6 C#4:5 -:5",
        _h("A2, A2, D3, C#3, D3, C3, D3, E3") + " | A3:16 | Bb3:16 | C4:16 | D4:16 | E4:8 E4:8 | F4:8 F4:8 | G4:4 G4:4 G4:4 G4:4 | E4:6 G4:5 -:5",
        _h("F3, F3 G#3, G3 Bb3, A3 G3, F3, A3, Bb3 G3, A3 G3") + " | D4:16 | Eb4:16 | F4:16 | G4:16 | A4:8 G4:8 | Bb4:8 A4:8 | C5:4 C5:4 C5:4 C5:4 | A4:6 C#5:5 -:5",
        _h("A3, D4, D4, E4, D4, F4 C4, D4, C#4 E4") + " | F4:16 | G4:16 | A4:16 | Bb4:16 | C#5:8 E5:8 | D5:8 F5:8 | E5:4 G5:4 E5:4 G5:4 | G5:6 A5:5 -:5"]
def boss_choir2():
    """men on the two blows of the bar, one split bell to each bar; then everyone holds and climbs, the women on top"""
    c = buf(); bl = buf(); a = buf()
    for vi, line in enumerate(BCHB):
        for s, m, l, f in parse(line):
            up = s >= 128; k = (s - 128) / 128 if up else 0; v1, v2 = ("o", "a") if up else ("o", "o")
            put(c, choir_note(m, round(l * .125 * (1 if up else .92) - .02, 3), 1.0, vi + 4, 6, v1, v2, .92 if vi < 3 else 1.0, att=.05 if up else .02, rel=.12, breath=.05).sum(0) * .7, s, (.75, .85, .9, .8)[vi] * (.42 + .22 * k if up else .60), -20 if up else -8)
            if up: put(a, strings(m + 12, round(l * .125, 3), .7, vi, 5, dark=.9), s, .16 + .16 * k, -15)
    for b in range(8): put(bl, bell(hz(50), 5.5, 1.5, 2.6, .5, 1.0, v=7), b * 16, .40 if b % 2 == 0 else .28); put(bl, bell(hz(51) * 1.006, 5.5, 1.2, 3.4, .3, .9, v=8), b * 16 + 8, .24)
    for b, m in enumerate((50, 51, 53, 55, 57, 58, 60, 61)): put(bl, damp(bell(hz(m), 4., 1.3, 2.2, .4, 1.0, v=9), 1.7, .15), 128 + b * 16, .26 + .02 * b)
    for e, l, g in ((128, 8, .3), (248, 56, .55)): put(a, sweepnoise(l * .125, 1500, 10000, e), e - l, g)
    x = rev(c, .32, 2.6, lo=240) + rev(bl, .24, 2.6, lo=300) + rev(a, .24, 2.2, lo=300)
    x = duck(x, boss_hits() + [b * 16 + 8 for b in range(16)], .3, .03, .14)
    x = GAP(eq(x, ("hp", 110), ("pk", 3600, 5, .8), ("hs", 6000, 4)))
    return limit(ride(sat(comp(x, -15, 2.2, .03, .2), 1.2), -1.5, -1, -1, 2.2), .9)
SLOW = "^D5:6 ^D5:6 F5:4 | ^A5:6 G#5:2 A5:6 -:2 | ^G5:6 ~F5:6 E5:4 | ^C#5:8 -:8 | ^D5:6 ^D5:6 F5:4 | ^A5:6 G#5:2 A5:4 ^C6:4 | ^Bb5:6 ~A5:6 G5:4 | ^A5:8 -:8"      # the hook at half speed
STEPUP = "^D5:3 ^F5:3 ^A5:2 ^G#5:4 .A5:4 | ^Eb5:3 ^G5:3 ^Bb5:2 ^A5:4 .Bb5:4 | ^F5:3 ^A5:3 ^C6:2 ^B5:4 .C6:4 | ^G5:3 ^Bb5:3 ^D6:2 ^C#6:4 .D6:4 | ^A5:3 ^C#6:3 ^E6:2 ^A5:2 C#6:2 ^G6:2 E6:2 | ^Bb5:3 ^D6:3 ^F6:2 ^Bb5:2 D6:2 ^F6:2 D6:2 | ^C6:2 E6:2 ^G6:2 E6:2 ^C6:2 E6:2 ^G6:2 E6:2 | ^C#6:2 E6:2 ^G6:2 E6:2 ^A6:3 -:5"
def boss_fast2():
    r = rs("boss_fast2"); st = buf(); hi = buf(); br = buf(); q = [(s, m - 12, l, f) for s, m, l, f in parse(SLOW) + parse(STEPUP, 8)]
    for b in range(8):                                        # heavy: fiddles chop once to the beat, low and thick
        for s in (0, 4, 6, 8, 12, 14):
            v = voice(BOSSB[b][0][1], 50, 64)
            for k, m in enumerate(v[:4]): put(st, strings(m, .16 if s % 8 == 0 else .10, .95, k, 4, short=True), b * 16 + s, (.62 if s % 8 == 0 else .40) * r.uniform(.94, 1.05))
            if s % 4 == 0: put(hi, musicbox(v[s // 4 % len(v)] + 36, .8, .7, 1), b * 16 + s, .16)
    for s0 in (56, 120):                                      # the horns' reply in the two holes of the tune
        for s, m in ((0, 57), (3, 58), (4, 57), (6, 61)): put(br, brass(m, .16, .95, False, 3, .8, growl=.3), s0 + s, .55, sw(s)); put(br, brass(m + 7, .16, .9, False, 2, .7, growl=.3), s0 + s, .30, sw(s))
    for b in range(8, 16):                                    # the climb: each bar runs up its chord, and starts higher than the last
        k = b - 8; v = voice(BOSSB[b][0][1], 55 + k * 2, 74 + k * 2)
        for s in range(16):
            if b == 15 and s > 8: break
            m = v[min(len(v) - 1, s * len(v) // 16)] if s % 2 == 0 else v[max(0, s * len(v) // 16 - 1)]; a = (.8 if s % 4 == 0 else .58) * (.62 + .05 * k) * r.uniform(.92, 1.06)
            put(st, strings(m, .075, .9, s % 3, 4, short=True), b * 16 + s, a, sw(s) * .5); put(st, hat(s % 4, .010), b * 16 + s, .10 * a)
            if s % 2 == 0: put(hi, musicbox(min(102, m + 24), .5, .7, 1), b * 16 + s, .15 * a)
    play_tune(br, q, lambda m, L, v: brass(m, L, v, False, 3, .75, growl=.15), .85, r, .9); play_tune(br, q, lambda m, L, v: damp(bronze(m + 12, 1.6, v, 0, .8), L * 1.1, .08), .55, r, jit=2)
    for s, m, l, f in q:
        put(br, dulcimer(m, 1.2, .8), s, .3, sw(s))
        if "^" in f: v = voice(chord_at(BOSSB, s), m - 9, m - 3); put(br, brass(v[-1], round(l * .11, 3), .8, False, 2, .6, 1), s, .36, sw(s) + 4)
    x = rev(st, .16, 1.8, lo=350) + rev(hi, .26, 2.2, lo=600) + rev(br, .18, 2.0, lo=300)
    x = GAP(eq(x, ("hp", 190), ("pk", 430, 2.5, .7), ("pk", 4200, 9, .7), ("hs", 7500, 6)))
    return limit(ride(sat(comp(x, -15, 2.2, .01, .12), 1.3), -.5, -.5, -.5, 1.6), .9)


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
    prog = [HALL[i // 2] if i < 8 else HALL[8 + (i - 8) // 2] for i in range(16)]; prog[6] = [(0, "Gm")]; prog[7] = [(0, "A7")]
    for b in range(16):
        for i, (s, c) in enumerate(prog[b]):
            L = ((prog[b][i + 1][0] if i + 1 < len(prog[b]) else 16) - s) * .125; v = voice(c, 50, 65)
            root = ROOT[c]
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
