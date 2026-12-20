#!/usr/bin/env python3
"""Build the full matte mod: patch every character toon palette.

Inputs are CPKPack extractions (kept compressed, `-d`) of data, data2, datap1-3.
Files that exist in a datapN archive are patched there (datap overrides data2/data); every
other palette is added to data2's tree. Writes ready-to-pack trees:
    OUT/data2/   OUT/datap1/  OUT/datap2/  OUT/datap3/
usage: build_matte.py WORK_DIR OUT_DIR [X0 XC]
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xvlib
from patch_base_ramp import patch_dyt


def dyts(root):
    base = os.path.join(root, "data")
    for dp, _, fs in os.walk(base):
        for f in fs:
            if f.endswith(".dyt.emb"):
                full = os.path.join(dp, f)
                yield os.path.relpath(full, base), full


# characters whose ramps keep highlights on the left side; the broad rule dims others (Vegeta)
AGGRESSIVE = {"GGK"}


def main(work, out, x0=88, xc=116):
    roots = {"data": "data_raw", "data2": "data2_raw", "datap1": "datap1_raw", "datap2": "datap2_raw", "datap3": "datap3_raw"}
    seen = {}  # rel path -> highest-priority archive holding it
    for arc in ("data", "data2", "datap1", "datap2", "datap3"):  # later wins
        for rel, full in dyts(os.path.join(work, roots[arc])):
            seen[rel] = (arc, full)
    n = {}
    for rel, (arc, full) in seen.items():
        target = arc if arc.startswith("datap") else "data2"
        data = xvlib.crilayla_decompress(open(full, "rb").read())
        new = patch_dyt(data, x0, xc, rel.split(os.sep)[1] in AGGRESSIVE)
        dst = os.path.join(out, target, "data", rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(new)
        n[target] = n.get(target, 0) + 1
    print(n)


if __name__ == "__main__":
    a = sys.argv
    main(a[1], a[2], *(int(v) for v in a[3:5]))
