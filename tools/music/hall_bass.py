"""Original hall bass parts. Run after forge.py to replace the two bass stems."""
import tempfile

import numpy as np
from scipy import signal

from forge import N, PEAK, SR, TAU, add, encode, filt, tline

# Follow the two lead progressions. Each phrase has a different way
# of stepping around the kick. Entries are sixteenth, interval and gate.
ROOTS = (
    (0, 0, 3, 1, 0, 7, 5, 1, 8, 8, 5, 7, 3, 1, 0, 0),
    (0, 0, 1, 5, 0, 3, 7, 8, 5, 5, 3, 1, 8, 7, 1, 0),
)
RIFFS = (
    [
        [(0,0,2.6), (3,12,.6), (6,0,1.5), (8,0,2.4), (11,7,1), (14,12,1.1)],
        [(0,0,2), (3,0,3.1), (7,7,.7), (8,0,1.4), (10,12,1.3), (14,0,1.4)],
        [(0,0,4.6), (6,12,.7), (8,0,2.1), (11,0,.7), (13,7,2.3)],
        [(0,0,2.7), (4,7,1.1), (6,12,1.3), (8,0,3.6)],
    ],
    [
        [(0,0,4.2), (5,7,.7), (7,12,2), (10,7,.8), (12,0,2.8)],
        [(0,0,1.6), (3,12,1.6), (6,7,1.3), (8,0,3.6), (13,12,.7), (15,7,.7)],
        [(0,0,3.2), (5,0,1.3), (7,7,3.5), (12,12,1.6), (14,7,1.2)],
        [(0,0,1.4), (2,0,1.1), (5,7,1.5), (8,0,3.9)],
    ],
)


def pluck(note, gate, slide, rng):
    t = tline(gate / 8 + .18)
    freq = 440 * 2**((note - 69)/12)
    # A short upward scoop into accented notes and a stiff wound string.
    pitch = freq * (1 + .038*np.exp(-65*t) - slide*np.exp(-31*t))
    p = TAU * np.cumsum(pitch) / SR
    string = np.sin(p) + .46*np.sin(2.002*p) + .27*np.sin(3.009*p)
    bite = sum(np.sin(r*p)*k for r, k in [(4.01,.42), (5.03,.38), (7.04,.28), (9.05,.17)])
    pick = filt(rng.normal(size=t.size), [720, 3400], "band") * np.exp(-114*t)
    edge = np.tanh(2.1*string + bite + .6*pick)
    amp = filt(edge, [235, 1900], "band")
    env = (1-np.exp(-550*t))*np.exp(-1.24*t-55*np.maximum(0, t-gate/8))
    return (.78*string + 1.45*amp*(.54+.76*np.exp(-9*t)) + .32*np.sin(p*2.003)) * env


def bass(turn):
    rng = np.random.default_rng(851 + turn)
    out = np.zeros(N)
    for bar, root in enumerate(ROOTS[turn]):
        line = RIFFS[turn][bar % 4]
        if bar in (7, 15):
            line = line[:-1] + [(8, 0, 1.3), (10, 12, .75)]
        elif bar in (5, 9, 13):
            line = line[:-2] + [(10, 7, 2.6), (14, 12, .8)]
        for pos, interval, gate in line:
            slide = .21 if pos == 0 and bar % 4 == 0 else .12 if interval == 12 else 0
            note = pluck(29 + root + interval, gate, slide, rng)
            gain = 1 if pos in (0, 8) else .79 if gate > 1 else .59
            add(out, 16*bar + pos + (.052 if pos % 2 else 0), note, gain)
    # Leave the kick's initial attack clear on every downbeat.
    t = np.arange(N) % SR / SR
    # Overdriven harmonics give small speakers an audible
    # pitch between attacks. Filter them separately from the bottom end.
    growl = filt(np.tanh(3.4*out), [320, 1580], "band")
    return np.tanh(2.12*out + .57*growl)*(1-.38*np.exp(-26*t))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as scratch:
        for turn, name in enumerate(("m_hall_bass", "m_hall_bass2")):
            x = bass(turn)
            x *= .94 * PEAK / np.abs(signal.resample(x, N*2)).max()
            encode((name, x, scratch))
