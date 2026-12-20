#!/usr/bin/env python3
"""Merge the top toon light band into the one below it in lighting/cmn.dyt.

usage: patch_toon_bands.py SRC_cmn.dyt OUT_cmn.dyt
Every <line> keeps its colours, but its brightest tone gets the previous tone's colour, so the
hard bright "highlight" patch disappears.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xvlib


def patch(text: str) -> str:
    def fix_line(m):
        body = m.group(0)
        cols = re.findall(r"<color>[^<]*</color>", body)
        if len(cols) < 2:
            return body
        last = body.rfind(cols[-1])
        return body[:last] + cols[-2] + body[last + len(cols[-1]):]
    return re.sub(r"<line\d>.*?</line\d>", fix_line, text, flags=re.S)


if __name__ == "__main__":
    t = xvlib.crilayla_decompress(open(sys.argv[1], "rb").read()).decode("latin1")
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[2])), exist_ok=True)
    open(sys.argv[2], "wb").write(patch(t).encode("latin1"))
