"""Original rush arrangement. Run from repo root after forge.py."""
import tempfile

import numpy as np
from scipy import signal

from forge import N, PEAK, SR, TAU, add, encode, filt, tline


def drum(hz, drop, decay, snap, rng):
    t = tline(.58)
    p = TAU * (hz*t + drop*(1 - np.exp(-53*t)))
    head = np.sin(p) + .43*np.sin(2.01*p) + .28*np.sin(3.03*p)
    stick = filt(rng.normal(size=len(t)), [800, 4500], "band")
    return np.tanh(1.45*head + snap*stick*np.exp(-170*t))*np.exp(-decay*t)


def room(x):
    # Short stone reflections, wrapping the last tail under the first hit.
    return x + sum(g*np.roll(x, int(SR*t)) for t, g in
                   ((.032, .16), (.058, -.12), (.081, .09), (.124, .07), (.194, -.04)))


def feet(flare=False):
    rng = np.random.default_rng(947 if flare else 296)
    track = np.zeros(N)
    kick = drum(57, 5.2, 10, 1.4, rng)
    toms = [drum(f, 1.7, 13, 1.5, rng) for f in (91, 125, 169)]
    t = tline(.5)
    def noise(lo, hi, decay):
        return filt(rng.normal(size=len(t)), [lo, hi], "band")*np.exp(-decay*t)
    clap = .52*np.tanh(noise(930, 8050, 19)*2) + .53*drum(191, .84, 26, .6, rng)[:len(t)]
    ticks = [noise(5600, 13200, decay) for decay in (15, 42, 65)]
    for bar in range(16):
        start = bar*16
        end = bar % 4 == 3
        if flare:
            for pos in (1, 3, 7, 9, 13, 15):
                add(track, start+pos+.06, ticks[2], rng.uniform(.17, .36))
            for pos in ((2, 5, 8, 10, 13, 15) if end else (3, 6, 11, 14)):
                add(track, start+pos, toms[(pos+bar) % 3], .43 if pos % 2 else .29)
            if end:
                swell = noise(1700, 8600, 4)[::-1]
                add(track, start+12, swell, .33)
            continue
        for pos in (0, 4, 8, 12):
            add(track, start+pos, kick, 1.08 if pos == 0 else .9)
        for pos in (4, 12):
            add(track, start+pos, clap, .66)
            add(track, start+pos+.115, clap, .41)
        for pos in (2, 6, 10, 14):
            add(track, start+pos+.025, ticks[int(pos != 6)], .37)
        if end:
            for i, pos in enumerate((10, 11, 13, 14, 15)):
                add(track, start+pos, toms[2-i//2], .45+.06*i)
        elif bar % 2:
            for pos in (7, 15):
                add(track, start+pos, toms[1], .41)
        if bar % 4 == 0:
            add(track, start, noise(3200, 13000, 6), .28)
    return room(track)


def pipe(note, steps, lead):
    t = tline(steps/8+.18)
    f = 440*2**((note-69)/12)
    p = TAU*f*(t + .00048*(1-np.exp(-91*t)))
    if lead:
        # A reed opening into a brass-like vowel, with a softer second player.
        p += .18*np.sin(TAU*5.3*t)*np.minimum(1, t*5)
        breath = (1-np.exp(-108*t))*np.exp(-2.1*t)
        voice = np.sin(p + (1.35*breath+.25)*np.sin(p)) + .39*np.sin(1.004*p)
        voice += .40*np.sin(2*p+.75*np.sin(p)) + .19*np.sin(4*p+1.2*np.sin(p))
        return voice*breath*np.exp(-28*np.maximum(0, t-steps/8))
    body = np.sin(p) + .46*np.sin(2*p) + .31*np.sin(3*p)
    bite = np.sin(2*p+1.7*np.sin(2*p)) + .38*np.sin(3.004*p)
    return np.tanh(1.7*body + bite*np.exp(-13*t))*np.exp(-2.4*t-60*np.maximum(0, t-steps/8))


def riff(alt):
    bass, horns = np.zeros(N), np.zeros(N)
    roots = [29, 29, 32, 27, 29, 36, 32, 27, 37, 37, 32, 36, 29, 32, 27, 29]
    if alt:
        roots = [29, 32, 34, 36, 37, 36, 32, 27, 29, 29, 37, 36, 34, 32, 27, 29]
    calls = [
        [(1, 12, 2), (5, 19, 1), (7, 15, 3)],
        [(3, 10, 2), (6, 12, 5)],
        [(2, 7, 1), (5, 12, 3), (11, 19, 2)],
        [(0, 14, 4), (6, 7, 2)],
    ] if not alt else [
        [(0, 19, 3), (6, 12, 2), (10, 14, 3)],
        [(1, 12, 2), (5, 7, 2), (8, 12, 4)],
        [(3, 7, 1), (6, 12, 1), (9, 19, 4)],
        [(2, 12, 5), (10, 7, 2)],
    ]
    for bar, root in enumerate(roots):
        for pos, semis, length in ([(0, 0, 3), (5, 12, 1), (7, 0, 2), (10, 7, 2), (14, 0, 1)]
                                   if alt else [(0, 0, 2), (3, 0, 1), (6, 12, 2), (9, 0, 3), (14, 7, 1)]):
            if bar % 4 == 3 and pos > 10:
                continue
            add(bass, bar*16+pos, pipe(root+semis, length, False))
        if bar in (5, 9):
            continue
        for pos, interval, length in calls[bar % 4]:
            add(horns, bar*16+pos, pipe(root+12+interval, length, True))
            if bar >= 8:
                add(horns, bar*16+pos+.04, pipe(root+19+interval, length, True), .3)
    # Leave a pocket for the attack of each footfall.
    pump = 1-.74*np.exp(-22*(np.arange(N) % (SR//2))/SR)
    return pump*(filt(bass, 1700) + 1.20*room(horns + .21*np.roll(horns, round(.375*SR))))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as scratch:
        for name, raw in (("drive", feet()), ("high", feet(True)),
                          ("riff", riff(False)), ("riff2", riff(True))):
            x = np.tanh(1.38*filt(raw, 34, "high"))
            x *= PEAK / np.abs(signal.resample(x, N*2)).max()
            encode(("m_rush_"+name, x, scratch))
            print(name, round(10*np.log10(np.mean(x*x)), 2))
