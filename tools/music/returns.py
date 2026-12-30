"""Run after hall_bass.py to render the five regional answers to the Crypt."""
import tempfile

import numpy as np
from scipy import signal

from forge import N, SR, TAU, add, filt, tline
from hall_bass import ROOTS
from procession import drum, pipe, room
from render import encode, KBPS, PEAK
from response import bow

# Sixteenth, scale degree above the bass and gate. Each four-bar refrain
# changes register and orchestration under the second half of the loop.
LINES = {
    "choir": [
        [(0, 4, 7), (8, 3, 3), (12, 2, 4)],
        [(0, 1, 9), (10, 0, 5)],
        [(2, 2, 5), (7, 4, 3), (10, 5, 5)],
        [(0, 4, 6), (7, 2, 4)],
    ],
    "orangery": [
        [(0, 0, 2), (3, 2, 1), (5, 4, 1), (6, 7, 3), (10, 6, 1), (12, 4, 2)],
        [(1, 2, 2), (4, 0, 2), (7, 1, 1), (8, 2, 3), (13, 4, 2)],
        [(0, 0, 2), (3, 2, 1), (5, 4, 1), (6, 5, 2), (9, 4, 2), (12, 2, 2)],
        [(0, 1, 2), (3, 2, 2), (6, 0, 4)],
    ],
    "vault": [
        [(2, 7, 2), (5, 4, 3), (11, 2, 3)],
        [(2, 6, 2), (5, 4, 1), (7, 2, 2), (11, 1, 4)],
        [(2, 5, 2), (5, 7, 2), (8, 4, 3), (14, 2, 1)],
        [(1, 1, 2), (4, 2, 3), (9, 0, 2)],
    ],
    "treasury": [
        [(0, 0, 3), (4, 0, 1), (6, 4, 4), (11, 2, 2), (14, 1, 1)],
        [(0, 0, 4), (6, 2, 1), (8, 4, 5)],
        [(0, 0, 3), (4, 0, 1), (6, 4, 4), (11, 5, 3)],
        [(0, 4, 2), (3, 2, 2), (6, 0, 5)],
    ],
    "belfry": [
        [(0, 7, 2), (3, 4, 2), (6, 2, 2), (8, 6, 2), (11, 4, 2), (14, 1, 1)],
        [(0, 5, 2), (3, 2, 2), (6, 0, 2), (8, 4, 3), (12, 2, 3)],
        [(0, 7, 2), (3, 4, 2), (6, 2, 2), (8, 9, 2), (11, 7, 2), (14, 4, 1)],
        [(0, 5, 2), (3, 4, 2), (6, 2, 2), (8, 0, 3)],
    ],
}
SCALE = (0, 1, 3, 5, 7, 8, 10)


def pitch(degree):
    octave, index = divmod(degree, 7)
    return 53 + 12*octave + SCALE[index]


def voice(hall, note, gate, rng):
    t = tline(gate/8 + .65)
    p = TAU * 440 * 2**((note-69)/12) * t
    release = np.maximum(0, t-gate/8)
    if hall == "choir":
        # Two breathy vowels rise together, then settle a few cents apart.
        x = np.zeros_like(t)
        for ratio in (.996, 1.004):
            phase = p*ratio + .29*np.sin(31*t)*np.minimum(1, t*4)
            vowel = .42+.32*np.sin(4*t)
            x += np.sin(phase + vowel*np.sin(phase)) + .27*np.sin(3*phase)
        x += .15*filt(rng.normal(size=t.size), [920, 3300], "band")
        return x*(1-np.exp(-14*t))*np.exp(-.62*t-9*release)
    if hall == "orangery":
        fiddle = bow(note, gate, rng)
        reed = pipe(note+12, gate, True)
        fiddle[:len(reed)] += .62*reed
        return fiddle
    if hall == "treasury":
        phase = p - .9*(1-np.exp(-45*t))
        swell = (1-np.exp(-34*t)) * np.exp(-1.45*t-26*release)
        low = np.tanh(1.8*np.sin(phase-1.15*swell*np.sin(phase)) +
                      .52*np.sin(.502*phase) + .28*np.sin(3.004*phase))
        lip = 2.004*phase + .09*np.sin(32*t)
        horn = np.sin(lip - 1.32*swell*np.sin(lip)) + .42*np.sin(2*lip)
        return (.78*low + .71*horn)*swell
    # Frosted glass rings briefly. The tower has a lower, beating pair of bells.
    ratios = (1, 2.72, 4.13, 5.92) if hall == "vault" else (1, 1.007, 1.502, 2.01, 3.22)
    x = sum(np.sin(p*r)*np.exp(-(2.2+1.4*i)*t)/(1+.55*i) for i, r in enumerate(ratios))
    return x*(1-np.exp(-430*t))*np.exp(-10*release)


def answer(hall):
    rng = np.random.default_rng(942 + list(LINES).index(hall))
    lead, reply = np.zeros((2, N))
    kit = [drum(f, 1.3, 16, .7, rng) for f in (146, 211)]
    for bar, root in enumerate(ROOTS[1]):
        degree = SCALE.index(root)
        for i, (step, interval, gate) in enumerate(LINES[hall][bar % 4]):
            at = bar*16 + step + (.06 if step % 2 else 0)
            if 8 <= bar < 12 and i % 2:
                interval += 2
            if bar == 15 and i == 0:
                interval = 7
            note = pitch(degree + interval)
            add(lead, at, voice(hall, note, gate, rng), .78 if i else 1)
            if (bar >= 8 and gate >= 3) or (bar % 4 == 2 and i == 0):
                add(reply, at+.07, pipe(pitch(degree + interval - 2), gate, False), .39)
        if bar % 4 == 3 and bar < 15:
            for step, interval in [(11, 0), (13, 2), (14, 4)]:
                add(reply, bar*16+step, pipe(pitch(degree+interval), 1, True), .61)
        for step in (3, 10, 15) if bar % 4 != 3 else (3, 6):
            add(reply, bar*16+step+.04, kit[(step+bar) % 2], .25)
    echo = .26 if hall in ("vault", "choir") else .13
    x = room(lead + reply + echo*np.roll(lead, round(.375*SR)))
    return np.tanh(1.65*filt(x, [130, 7800], "band"))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as scratch:
        for hall in LINES:
            name = "m_tune_return_" + hall
            x = answer(hall)
            x *= PEAK / np.abs(signal.resample(x, N*2)).max()
            KBPS[name] = 96
            print(encode((name, x, scratch)))
