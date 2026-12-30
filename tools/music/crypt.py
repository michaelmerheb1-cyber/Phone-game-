"""Ember Crypt lead over forge.py's first bass progression. Run after forge.py."""
import tempfile

import numpy as np
from scipy import signal

from forge import N, PEAK, SR, TAU, add, encode, filt, tline
from procession import drum, pipe, room


# Sixteenth, MIDI pitch, gate in sixteenths. The opening call returns
# on a lower instrument after the eighth bar, then both answer together.
BARS = [
    [(2, 65, 2), (5, 68, 1), (7, 72, 4), (13, 68, 2)],
    [(0, 65, 5), (9, 60, 2), (12, 63, 2)],
    [(2, 68, 2), (5, 72, 1), (7, 75, 3), (11, 72, 2), (14, 68, 1)],
    [(0, 66, 6), (10, 61, 2), (13, 66, 1)],
    [(2, 65, 2), (5, 68, 1), (7, 72, 4), (13, 77, 2)],
    [(0, 75, 4), (6, 72, 3), (11, 68, 2)],
    [(1, 70, 3), (6, 65, 2), (9, 68, 3), (13, 65, 2)],
    [(0, 66, 5), (6, 61, 2)],
    [(2, 65, 2), (5, 68, 1), (7, 73, 4), (13, 68, 2)],
    [(0, 65, 4), (7, 61, 3), (12, 68, 2)],
    [(1, 70, 4), (7, 65, 2), (10, 61, 3)],
    [(0, 60, 4), (6, 67, 2), (10, 72, 3), (14, 75, 1)],
    [(2, 68, 2), (5, 72, 1), (7, 75, 4), (13, 72, 2)],
    [(0, 70, 3), (5, 66, 2), (9, 61, 2), (13, 66, 2)],
    [(0, 65, 3), (5, 68, 1), (7, 72, 3), (11, 68, 2)],
    [(0, 65, 6), (8, 60, 2), (11, 65, 1)],
]


def hammer(note, gate):
    t = tline(gate/8 + .62)
    phase = TAU * 440 * 2**((note-69)/12) * t
    # Hard mallet on bronze, damped with the hand at the end of each note.
    body = sum(gain*np.sin(ratio*phase)*np.exp(-rate*t) for ratio, gain, rate in
               [(1, 1, 3.3), (2.006, .52, 6), (2.99, .24, 10), (4.16, .17, 15), (6.53, .16, 30)])
    return body*(1-np.exp(-780*t))*np.exp(-14*np.maximum(0, t-gate/8))


def crypt():
    bronze, reed, bass = np.zeros((3, N))
    rng = np.random.default_rng(421)
    skins = [drum(hz, 1.45, 15, .96, rng) for hz in (96, 143, 178)]
    roots = [41, 41, 44, 42, 41, 48, 46, 42, 49, 49, 46, 48, 44, 42, 41, 41]
    for bar, phrase in enumerate(BARS):
        for pos, note, gate in phrase:
            at = 16*bar + pos + .055*(pos % 2)
            if bar < 8 or bar >= 12 or pos >= 10:
                add(bronze, at, hammer(note, gate), .78 if gate == 1 else 1)
            if bar >= 8 or gate >= 3:
                add(reed, at+.065, pipe(note-12, gate, True), .91)
        if bar % 4 != 3:
            for pos in (3, 10, 14) if bar % 2 == 0 else (3, 6, 14):
                add(bass, 16*bar+pos+.08, hammer(roots[bar]+7, 1), .32)
        # Answer the kit in the spaces between kicks. Keep the last
        # half of every fourth bar clear for the existing snare fill.
        pattern = [(3, 1), (10, 0), (13, 2)] if bar % 2 == 0 else [(2, 2), (7, 1), (10, 0)]
        for pos, skin in pattern:
            if bar % 4 != 3 or pos < 8:
                add(bass, 16*bar+pos+.055, skins[skin], .55 if skin else .89)
    reflections = .24*np.roll(bronze, round(.375*SR)) + .12*np.roll(bronze, round(.75*SR))
    lead = room(.72*bronze + reflections + reed + bass)
    envelope = 1-.55*np.exp(-28*(np.arange(N) % (SR//2))/SR)
    return np.tanh(1.35*filt(lead*envelope, 120, "high"))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as scratch:
        x = crypt()
        x *= PEAK / np.abs(signal.resample(x, N*2)).max()
        encode(("m_hall_tune", x, scratch))
        print("Crypt RMS", round(10*np.log10(np.mean(x*x)), 2))
