#!/usr/bin/env python3
"""Counts the real images in art/sheets against docs/ART-LIST.md and lists what is missing."""
import hashlib, pathlib, re, struct, sys, zlib

root = pathlib.Path(__file__).resolve().parent.parent
names = re.findall(r"^\| `(\d\d-[a-z0-9-]+\.png)` \|", (root / "docs/ART-LIST.md").read_text(encoding="utf-8"), re.M)


def problem(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return "not a real PNG"
    pos, pixels, size = 8, b"", None
    while pos + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            size = struct.unpack(">II", body[:8])
        elif kind == b"IDAT":
            pixels += body
        elif kind == b"IEND":
            break
        pos += length + 12
    else:
        return "cut short"
    try:
        zlib.decompress(pixels)
    except zlib.error:
        return "damaged"
    if not size or min(size) < 900:
        return f"too small {size}"
    return None


good, missing, bad, seen = [], [], [], {}
for name in names:
    path = root / "art/sheets" / name
    if not path.is_file():
        missing.append(name)
        continue
    fault = problem(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if not fault and digest in seen:
        fault = "same file as " + seen[digest]
    seen.setdefault(digest, name)
    (bad.append(f"{name}: {fault}") if fault else good.append(name))

print(f"{len(good)} of {len(names)} images are done.")
for title, rows in (("Missing", missing), ("Needs a redo", bad)):
    if rows:
        print(f"{title}:")
        print("\n".join("  " + r for r in rows))
extra = [p.name for p in sorted((root / "art/sheets").glob("*.png")) if p.name not in names]
if extra:
    print("Not on the list:\n" + "\n".join("  " + e for e in extra))
sys.exit(0 if len(good) == len(names) else 1)
