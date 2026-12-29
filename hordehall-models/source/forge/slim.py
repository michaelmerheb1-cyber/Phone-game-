"""slim.py out-dir files... : rounds numbers in packed models to what an eye can see, so they pack smaller. Same format, no code change."""
import sys, gzip, struct, json, os, numpy as np
import brotli
def r2(x, bits):      # keep a power of two grid: the low bits of each number become zeros
    q = 2.0 ** bits; return np.round(x * q) / q
def slim(b):
    raw = bytearray(gzip.decompress(b) if b[:2] == b"\x1f\x8b" else brotli.decompress(b)); n, = struct.unpack("<I", raw[:4]); h = json.loads(raw[4:4 + n]); o = 4 + n
    for k, (v0, nv, i0, ni) in h["meshes"].items():
        A = np.frombuffer(raw, "<f4", nv * 10, o + v0).reshape(nv, 10).copy(); A[:, :3] = r2(A[:, :3], 11); A[:, 3:6] = r2(A[:, 3:6], 6); A[:, 6:8] = r2(A[:, 6:8], 12); A[:, 9] = r2(A[:, 9], 5); raw[o + v0:o + v0 + A.nbytes] = A.tobytes()
    a = o + h["anim"]; M = np.frombuffer(raw, "<f4", (len(raw) - a) // 4, a).copy(); raw[a:a + M.nbytes] = r2(M, 11 if h["height"] < 3 else 12).astype("<f4").tobytes(); return raw, h, o
def pack(b): raw, h, o = slim(b); return gzip.compress(bytes(raw), 9, mtime=0)
if __name__ == "__main__":
    t0 = t1 = 0
    for f in sys.argv[1:]:
        b = open(f, "rb").read(); c = pack(b); open(f, "wb").write(c); t0 += len(b); t1 += len(c)
    print(len(sys.argv) - 1, "files", t0, "->", t1)
