"""Makes the finished models smaller to download: rounds their numbers to what an eye can see, so they pack far better.
python3 tools/squeeze.py game/models/*.bin     (safe to run twice)"""
import gzip, json, struct, sys
import brotli
import numpy as np


def grid(a, step): return (np.round(a / step) * step).astype("<f4")


for path in sys.argv[1:]:
    packed = open(path, "rb").read()
    raw = bytearray(gzip.decompress(packed) if packed[:2] == b"\x1f\x8b" else brotli.decompress(packed))
    n = struct.unpack_from("<I", raw, 0)[0]
    head = json.loads(raw[4:4 + n])
    at = 4 + n
    if "verts" in head:      # a piece of a hall
        a = at; e = a + int(head["verts"]) * 52
        v = np.frombuffer(bytes(raw[a:e]), "<f4").reshape(-1, 13).copy()
        v[:, 0:3] = grid(v[:, 0:3], 1 / 1024); v[:, 3:6] = grid(v[:, 3:6], 1 / 128); v[:, 6:8] = grid(v[:, 6:8], 1 / 8192); v[:, 8:12] = grid(v[:, 8:12], 1 / 256)
        raw[a:e] = v.tobytes()
        head["meshes"] = {}
    for d in head["meshes"].values():
        a = at + int(d[0]); e = a + int(d[1]) * 40
        v = np.frombuffer(bytes(raw[a:e]), "<f4").reshape(-1, 10).copy()
        v[:, 0:3] = grid(v[:, 0:3], 1 / 1024); v[:, 3:6] = grid(v[:, 3:6], 1 / 128); v[:, 6:8] = grid(v[:, 6:8], 1 / 4096); v[:, 9:10] = grid(v[:, 9:10], 1 / 128)
        raw[a:e] = v.tobytes()
    if "bones" in head and int(head.get("frames", 0)) > 0:
        a = at + int(head["anim"]); e = a + int(head["frames"]) * len(head["bones"]) * 48
        m = np.frombuffer(bytes(raw[a:e]), "<f4").copy()
        raw[a:e] = grid(m, 1 / 2048).tobytes()
    out = brotli.compress(bytes(raw), quality=11, lgwin=24)
    if len(out) < len(packed):
        open(path, "wb").write(out)
        print(path.split("/")[-1], len(packed) // 1024, "->", len(out) // 1024, "KB")
