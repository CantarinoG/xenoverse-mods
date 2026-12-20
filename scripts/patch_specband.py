#!/usr/bin/env python3
"""Blank the secondary ramp (suspected shine layer) of toon palette textures (*.dyt.emb).

Each 128x128 DXT1 palette has 4 lines of 16px; within a line, rows 0-3 hold the base shading
ramp and rows 4-7 a lighter ramp. This zeroes rows 4-7 of every line (block row 4*L+1).

usage: patch_specband.py SRC_DATA_DIR OUT_DATA_DIR CHARA PREFIX
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xvlib

BLOCKS_PER_ROW = 32  # 128px / 4


def patch_dyt(buf):
    out = bytearray(buf)
    for i, (off, size) in enumerate(xvlib.emb_files(buf)):
        o = 0x20 + 8 * i + off
        assert out[o:o + 4] == b"DDS " and out[o + 84:o + 88] == b"DXT1"
        assert size == 128 + 128 * 128 // 2
        for line in range(4):
            by = 4 * line + 1
            for bx in range(BLOCKS_PER_ROW):
                p = o + 128 + (by * BLOCKS_PER_ROW + bx) * 8
                struct.pack_into("<HHI", out, p, 0, 0, 0)
    return bytes(out)


def main(src, dst, chara, prefix):
    d = os.path.join(src, "chara", chara)
    o = os.path.join(dst, "chara", chara)
    os.makedirs(o, exist_ok=True)
    for f in sorted(os.listdir(d)):
        if f.startswith(prefix) and f.endswith(".dyt.emb"):
            data = xvlib.crilayla_decompress(open(os.path.join(d, f), "rb").read())
            open(os.path.join(o, f), "wb").write(patch_dyt(data))
            print("patched", f)


if __name__ == "__main__":
    main(*sys.argv[1:5])
