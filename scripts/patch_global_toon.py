#!/usr/bin/env python3
"""Soften the global toon ramp (lighting/cmn.emb, uncompressed 128x32 RGBA).

The toon shaders (TOON_*_PS) multiply albedo by this ramp: 4 steps, grey 0/80/150/200.
usage: patch_global_toon.py SRC_cmn.emb OUT_cmn.emb [OLD=NEW ...]
Each grey step OLD (0/80/150/200) is replaced by NEW. Default: 200=150 (top band merges with
the one below it).
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xvlib


def main(src, dst, mapping):
    b = bytearray(xvlib.crilayla_decompress(open(src, "rb").read()))
    (off, size), = xvlib.emb_files(bytes(b))
    o = 0x20 + off
    hdr = struct.unpack_from("<I", b, o + 8)[0]  # header size sanity
    px = o + 128
    assert b[o:o + 4] == b"DDS " and size == 128 + 128 * 32 * 4
    n = 0
    for p in range(px, o + size, 4):
        if b[p] == b[p + 1] == b[p + 2] and b[p] in mapping and mapping[b[p]] != b[p]:
            b[p] = b[p + 1] = b[p + 2] = mapping[b[p]]
            n += 1
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    open(dst, "wb").write(bytes(b))
    print("replaced", n, "pixels")


if __name__ == "__main__":
    m = dict(map(int, a.split("=")) for a in sys.argv[3:]) or {200: 150}
    main(sys.argv[1], sys.argv[2], m)
