#!/usr/bin/env python3
"""Compress the highlight end of toon palette textures (*.dyt.emb) for a matte look.

usage: patch_palette.py SRC_DATA_DIR OUT_DATA_DIR KNEE STRENGTH CHARA PREFIX
Works directly on DXT1 endpoint colours, so no texture re-encoding is needed.
Luminance above KNEE (0-1) is scaled by STRENGTH (0 = flat, 1 = unchanged).
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xvlib


def rgb565(c):
    return ((c >> 11) & 31) / 31, ((c >> 5) & 63) / 63, (c & 31) / 31


def pack565(r, g, b):
    q = lambda v, n: max(0, min(n, round(v * n)))
    return (q(r, 31) << 11) | (q(g, 63) << 5) | q(b, 31)


def squash(c, knee, k):
    r, g, b = rgb565(c)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    if lum <= knee:
        return c
    s = (knee + (lum - knee) * k) / lum
    return pack565(r * s, g * s, b * s)


def patch_dyt(buf, knee, k):
    out = bytearray(buf)
    for i, (off, size) in enumerate(xvlib.emb_files(buf)):
        o = 0x20 + 8 * i + off
        assert out[o:o + 4] == b"DDS " and out[o + 84:o + 88] == b"DXT1", "unexpected texture"
        for p in range(o + 128, o + size, 8):
            c0, c1 = struct.unpack_from("<HH", out, p)
            n0, n1 = squash(c0, knee, k), squash(c1, knee, k)
            if (c0 > c1) != (n0 > n1):  # keep the DXT1 block mode
                if c0 > c1:
                    n0 = min(n1 + 1, 0xFFFF)
                else:
                    n0 = max(n1 - 1, 0) if n1 else 0
                    n1 = max(n0, n1) if n0 == n1 else n1
            struct.pack_into("<HH", out, p, n0, n1)
    return bytes(out)


def main(src, dst, knee, k, chara, prefix):
    d = os.path.join(src, "chara", chara)
    o = os.path.join(dst, "chara", chara)
    os.makedirs(o, exist_ok=True)
    for f in sorted(os.listdir(d)):
        if f.startswith(prefix) and f.endswith(".dyt.emb"):
            data = xvlib.crilayla_decompress(open(os.path.join(d, f), "rb").read())
            open(os.path.join(o, f), "wb").write(patch_dyt(data, float(knee), float(k)))
            print("patched", f)


if __name__ == "__main__":
    main(*sys.argv[1:7])
