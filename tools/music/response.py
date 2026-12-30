"""Second hall passage, over the alternate bass from forge.py. Render after forge.py."""
import tempfile

import numpy as np
from scipy import signal

from forge import N, PEAK, SR, TAU, add, encode, filt, tline
from procession import drum, pipe, room


# A bowed call, then small pipes and a dry answer from the drum circle.
# Positions and gates are sixteenths. Leave the hall's fills uncovered.
CALL = [
    [(0, 60, 5), (7, 65, 2), (10, 68, 3)],
    [(2, 67, 2), (5, 65, 5)],
    [(0, 66, 3), (4, 61, 2), (7, 66, 2), (10, 70, 4)],
    [(0, 68, 3), (4, 65, 4)],
    [(0, 60, 4), (6, 65, 2), (9, 68, 3), (13, 72, 2)],
    [(2, 70, 2), (5, 68, 4), (11, 63, 2)],
    [(0, 67, 4), (6, 63, 2), (9, 67, 2), (12, 72, 3)],
    [(0, 73, 5), (7, 68, 2)],
    [(1, 70, 3), (5, 65, 1), (7, 61, 3), (12, 65, 2)],
    [(2, 68, 2), (6, 65, 3), (10, 61, 2)],
    [(1, 68, 3), (5, 63, 1), (7, 60, 3), (12, 63, 2)],
    [(2, 61, 3), (6, 66, 3)],
    [(0, 68, 4), (6, 73, 2), (9, 72, 3)],
    [(0, 67, 3), (4, 63, 2), (7, 67, 2), (10, 72, 4)],
    [(0, 70, 4), (6, 66, 2), (9, 61, 2), (12, 66, 2)],
    [(0, 65, 6), (8, 60, 2)],
]


def bow(note, gate, rng):
    t = tline(gate/8 + .22)
    hz = 440 * 2**((note-69)/12)
    # Brief slide into pitch, a little vibrato once the bow settles.
    phase = TAU*hz*(t - .00055*(1-np.exp(-65*t)))
    phase += .32*np.sin(TAU*5.7*t)*np.minimum(1, 4*t)
    attack = 1-np.exp(-62*t)
    release = np.exp(-29*np.maximum(0, t-gate/8))
    hair = filt(rng.normal(size=len(t)), [980, 4100], "band")
    body = sum(np.sin(k*phase + .09*k*attack) / k**1.16 for k in range(1, 10))
    return (body + .19*hair*np.exp(-35*t))*attack*release*np.exp(-1.8*t)


def response():
    rng = np.random.default_rng(911)
    strings, pipes, skins = np.zeros((3, N))
    kit = [drum(hz, 1.2, 18, .8, rng) for hz in (118, 175, 229)]
    for bar, phrase in enumerate(CALL):
        for pos, note, gate in phrase:
            at = 16*bar + pos + .06*(pos % 2)
            if bar < 8 or bar >= 12 or gate >= 3:
                add(strings, at, bow(note, gate, rng), .85 if gate < 3 else 1)
            if bar >= 8 or bar % 2 or pos >= 9:
                add(pipes, at+.06, pipe(note-12 if bar < 8 else note, gate, True), .62)
        for pos in ((3, 6, 11, 14) if bar % 2 else (2, 5, 10, 13)):
            if bar % 4 == 3 and pos >= 8:
                continue
            voice = (pos+bar) % 3
            add(skins, 16*bar+pos+.04, kit[voice], .56 if voice else .78)
    echo = .18*np.roll(strings, round(.375*SR)) + .11*np.roll(pipes, round(.75*SR))
    lead = room(strings + pipes + echo + skins)
    space = 1-.56*np.exp(-29*(np.arange(N) % (SR//2))/SR)
    return np.tanh(1.45*filt(lead*space, 135, "high"))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as scratch:
        x = response()
        x *= PEAK / np.abs(signal.resample(x, N*2)).max()
        encode(("m_hall_tune2", x, scratch))
