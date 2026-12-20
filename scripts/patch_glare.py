#!/usr/bin/env python3
"""Set the Glare flag to 0 on character materials (.emm).

usage: patch_glare.py SRC_DATA_DIR OUT_DATA_DIR CHARA [CHARA...]
SRC_DATA_DIR is an extracted `data` folder (compressed files are fine); patched files are
written *decompressed* under OUT_DATA_DIR/chara/<CHARA>/.
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xvlib


def patch(buf: bytes) -> tuple[bytes, int]:
    out = bytearray(buf)
    n = 0
    for m in xvlib.parse_emm(buf):
        for name, ptype, val, off in m["params"]:
            if name == "Glare" and val != 0:
                struct.pack_into("<I", out, off, 0)
                n += 1
    return bytes(out), n


def main(src, dst, charas):
    total = 0
    for c in charas:
        d = os.path.join(src, "chara", c)
        for f in sorted(os.listdir(d)):
            if not f.lower().endswith(".emm"):
                continue
            data = xvlib.crilayla_decompress(open(os.path.join(d, f), "rb").read())
            new, n = patch(data)
            if n:
                o = os.path.join(dst, "chara", c)
                os.makedirs(o, exist_ok=True)
                open(os.path.join(o, f), "wb").write(new)
                total += n
    print(f"patched {total} Glare flags")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
