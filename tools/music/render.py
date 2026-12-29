"""RERUN: pip install numpy scipy numba && python3 tools/music/render.py  (add "music" or "sfx" to do only one)     (needs ffmpeg; about 70 seconds; same result every time)
Makes game/sounds/m_*.mp3, game/data/music.json and every sound effect in game/sounds/*.wav, all from maths, no samples.
Tunes and arrangement: score.py. Instruments and mixing: synth.py. Balance of the layers: mix.py. Effects: sfx.py. Checks: check.py (timing, pitch, loop points), measure.py (what a phone speaker keeps)."""
import json, os, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
GAME = os.path.join(HERE, "../../game"); OUT = os.path.join(GAME, "sounds")
KBPS = {"m_hall_bass": 80, "m_boss_low": 80, "m_hall_pulse": 96, "m_rush_drive": 96, "m_boss_drums": 112, "m_rush_high": 96, "m_rush_riff2": 96, "m_boss_low2": 80, "m_boss_choir": 112, "m_boss_choir2": 96, "m_boss_fast2": 96, "m_hall_bass2": 80, "m_hall_tune2": 96, "m_hall_choir2": 112}      # the rest: 112 mono, 128 stereo
# the MP3 encoder turns everything down by 0.45 dB, so music.json gives it back
PEAK = 10 ** (-1.5 / 20)

def layer(fn):
    import score, meter
    from scipy.signal import resample
    x = getattr(score, fn)(); x = score.eq(x, ("hp", 22, 1)); x = x - x.mean(-1, keepdims=True)
    return x * PEAK / np.abs(resample(x, x.shape[-1] * 2, axis=-1)).max()
def encode(job):
    name, x, scratch = job; sr = 44100; y = np.concatenate([x[..., -sr:], x, x[..., :sr]], -1); ch = 2 if x.ndim == 2 else 1
    pcm = (np.atleast_2d(y).T * 8388607).round().astype("<i4") * 256; dst = os.path.join(OUT, name + ".mp3"); tmp = os.path.join(scratch, name + ".mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s32le", "-ar", str(sr), "-ac", str(ch), "-i", "-", "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", f"{KBPS.get(name, 128 if ch == 2 else 112)}k", "-compression_level", "0", tmp], input=pcm.tobytes(), check=True)
    open(dst, "wb").write(open(tmp, "rb").read()); return name, os.path.getsize(dst)
def effect(n):
    import sfx; return sfx.write(n, OUT)

if __name__ == "__main__":
    import mix, meter, sfx; t0 = time.time(); a = sys.argv[1:]; what = a[0] if a else "all"
    with ProcessPoolExecutor(4) as ex, tempfile.TemporaryDirectory() as scratch:
        if what in ("all", "music"):
            jobs = {(c, l[0]): ex.submit(layer, l[1]) for c in mix.CUES for l in mix.CUES[c]}; res = {k: f.result() for k, f in jobs.items()}; J = {"bpm": 120, "beats": 64, "pre": 1.0, "cues": {}}
            for c, ls in mix.CUES.items():
                g, m = mix.solve(c, {l[0]: res[c, l[0]] for l in ls}); J["cues"][c] = {"layers": [{"file": f"m_{c}_{l[0]}", "db": round(g[l[0]] + .45, 1), "from": l[3], "pan": l[4], **({"turn": l[5]} if len(l) > 5 else {})} for l in ls]}
                print(f"{c}: " + "; ".join(f"{meter.lufs(y):.1f} LUFS, peak {meter.tp(y):.1f} dBTP" for y in m))
            size = dict(ex.map(encode, [(f"m_{c}_{l}", x, scratch) for (c, l), x in res.items()])); print("music", len(size), "files", round(sum(size.values()) / 1e6, 2), "MB")
            cues = ",\n".join('  "%s": {"layers": [\n%s]}' % (c, ",\n".join("    " + json.dumps(l) for l in v["layers"])) for c, v in J["cues"].items())
            open(os.path.join(GAME, "data/music.json"), "w").write('{"bpm": 120, "beats": 64, "pre": 1.0, "cues": {\n%s\n}}\n' % cues)
        if what in ("all", "sfx"):
            r = list(ex.map(effect, sfx.S)); print(len(r), "effects", round(sum(b for _, b in r) * 64000 / 1e6, 2), "MB")
    print("done in", round(time.time() - t0), "s")
