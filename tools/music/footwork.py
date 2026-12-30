"""Original hall percussion. Run after forge.py to replace only the pulse."""
import tempfile

import numpy as np
from scipy import signal

from forge import N, PEAK, SR, TAU, add, encode, filt, tline
from procession import drum, room


def pulse():
    rng = np.random.default_rng(4431)
    bed, tops = np.zeros((2, N))
    t = tline(.64)
    def noise(lo, hi, decay):
        return filt(rng.normal(size=t.size), [lo, hi], "band") * np.exp(-t * decay)

    # A second, tighter head keeps the beat on small speakers.
    p = TAU*(55*t + 3.4*(1-np.exp(-72*t)) + 1.65*(1-np.exp(-17*t)))
    kick = np.tanh(1.7*np.sin(p) + .45*np.sin(2*p))*np.exp(-10*t)
    kick += .55*np.sin(3.02*p)*np.exp(-19*t) + 1.08*noise(900, 4400, 235)
    heads = [drum(hz, 1.25, 13, .85, rng) for hz in (94, 132, 182)]
    rim = sum(np.sin(TAU*f*t) for f in (471, 718, 1240, 2021))*.20*np.exp(-49*t)
    snare = .68*np.sin(TAU*(184*t+.9*(1-np.exp(-92*t))))*np.exp(-21*t)
    snare += .56*np.tanh(1.65*noise(780, 5700, 31))
    snare += .18*noise(1900, 8500, 15)
    chain = [noise(4900, 13800, k) for k in (59, 35, 14)]
    for bar in range(16):
        base = 16*bar
        end = bar % 4 == 3
        # Leave a gap before each answer. Keep the downbeat fixed.
        pattern = [(0, 6, 8, 11), (0, 3, 8, 10, 14), (0, 6, 8, 13), (0, 4, 8)]
        for pos in pattern[bar % 4]:
            add(bed, base+pos, kick, 1 if pos % 4 == 0 else .68)
        for pos in (4, 12):
            if end and pos == 12:
                continue
            add(tops, base+pos+.035 + .011*(bar % 3), snare, .63 if pos == 4 else .69)
            add(tops, base+pos+.124, heads[2], .50)
        for pos in range(0, 16, 2):
            if end and pos > 10:
                break
            sound = chain[2] if pos == 14 and bar % 2 else chain[1 if pos % 4 else 0]
            add(tops, base+pos+.025, sound, (.27 if pos % 4 else .115)*rng.uniform(.76, 1.0))
        for pos in ((1, 7, 11) if bar % 2 else (3, 7, 15)):
            add(tops, base+pos+.085, rim, .47 if pos == 7 else .29)
        if end:
            for pos, index in enumerate(((2, 1, 0, 0), (2, 0, 1, 0))[bar//4 % 2]):
                add(tops, base+12+pos, heads[index], [.85, .42, .92, .48][pos])
            if bar in (7, 15):
                add(tops, base+11, noise(1300, 7700, 6)[::-1], .45)
        elif bar >= 4:
            for pos, index in ([(3, 0), (9, 1)] if bar % 2 == 0 else [(6, 1), (13, 0)]):
                add(tops, base+pos+.08, heads[index], .39)
        if bar % 4 == 0:
            add(tops, base, noise(3600, 14800, 6), .27)
    return np.tanh(1.43*filt(bed + room(tops), 34, "high"))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as scratch:
        x = pulse()
        x *= .90 * PEAK / np.abs(signal.resample(x, N*2)).max()
        encode(("m_hall_pulse", x, scratch))
