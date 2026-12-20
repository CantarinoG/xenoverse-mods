#!/usr/bin/env python3
"""Flatten the bright parts of the base shading ramp in toon palettes (*.dyt.emb).

The base ramp is rows 0-3 of each 16px line (the rim layer in rows 4-7 is blanked too) of a 128x128 DXT1 palette. From pixel X0 to the
right end, it is replaced with one flat colour sampled at pixel XC. This removes the smooth
bright "oily" gradient while keeping the shadow part of the ramp untouched.

usage: patch_base_ramp.py SRC_DATA_DIR OUT_DATA_DIR CHARA PREFIX X0 XC
"""
import io, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xvlib
from PIL import Image


BLANK_RIM = True


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def p565(r, g, b):
    return ((r * 31 + 127) // 255 << 11) | ((g * 63 + 127) // 255 << 5) | ((b * 31 + 127) // 255)


SOFT = 0.4  # aggressive mode: keep this fraction of a bright block's difference from the lit colour


def _unpack565(c):
    return [((c >> 11) & 31) * 255 / 31, ((c >> 5) & 63) * 255 / 63, (c & 31) * 255 / 31]


def _soften(buf, p, target, k):
    """Pull a DXT1 block's endpoint colours toward `target` (indices stay valid)."""
    c0, c1, idx = struct.unpack_from("<HHI", buf, p)
    n = [p565(*[round(t + (v - t) * k) for v, t in zip(_unpack565(c), target)]) for c in (c0, c1)]
    if (c0 > c1) != (n[0] > n[1]):
        # endpoint order decides the block mode; swap and remap the 2-bit indices
        n.reverse()
        remap = {0: 1, 1: 0, 2: 3, 3: 2} if c0 > c1 else {0: 1, 1: 0, 2: 2, 3: 3}
        idx = sum(remap[(idx >> (2 * i)) & 3] << (2 * i) for i in range(16))
    if n[0] == n[1] and c0 != c1:
        n[0] = min(n[1] + 1, 0xFFFF) if c0 > c1 else n[0]
    struct.pack_into("<HHI", buf, p, n[0], n[1], idx)


def patch_dyt(buf, x0, xc, aggressive=False):
    out = bytearray(buf)
    for i, (off, size) in enumerate(xvlib.emb_files(buf)):
        o = 0x20 + 8 * i + off
        if not (out[o:o + 4] == b"DDS " and out[o + 84:o + 88] == b"DXT1" and size == 128 + 128 * 128 // 2):
            continue  # only the standard 128x128 DXT1 palettes are patched
        im = Image.open(io.BytesIO(bytes(out[o:o + size]))).convert("RGB")
        for line in range(8):
            target = im.getpixel((xc, 16 * line + 2))
            col = p565(*target)
            lt = lum(target) * 1.02
            for bx in range(32):
                # flatten the bright end; in aggressive mode also any block brighter than the
                # lit colour (some ramps, e.g. GGK, keep a highlight on the left side)
                bright = max(lum(im.getpixel((4 * bx + k, 16 * line + 2))) for k in range(4))
                if bx < x0 // 4:
                    if aggressive and bright > lt:
                        _soften(out, o + 128 + (4 * line * 32 + bx) * 8, target, SOFT)
                    continue
                struct.pack_into("<HHI", out, o + 128 + (4 * line * 32 + bx) * 8, col, col, 0)
            if BLANK_RIM:  # rows 4-7: view-angle (rim) layer, the "oily at extreme angles" highlight
                for bx in range(32):
                    struct.pack_into("<HHI", out, o + 128 + ((4 * line + 1) * 32 + bx) * 8, 0, 0, 0)
    return bytes(out)


def main(src, dst, chara, prefix, x0, xc):
    d = os.path.join(src, "chara", chara)
    o = os.path.join(dst, "chara", chara)
    os.makedirs(o, exist_ok=True)
    for f in sorted(os.listdir(d)):
        if f.startswith(prefix) and f.endswith(".dyt.emb"):
            data = xvlib.crilayla_decompress(open(os.path.join(d, f), "rb").read())
            open(os.path.join(o, f), "wb").write(patch_dyt(data, int(x0), int(xc)))
            print("patched", f)


if __name__ == "__main__":
    main(*sys.argv[1:7])
