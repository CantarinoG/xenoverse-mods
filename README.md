# xenoverse-mods

Mods for Dragon Ball Xenoverse 1 (PC/Steam).

## Matte Characters (v1)

Removes the glossy, "oily" sheen from character models for a flatter, early-PS2 look. It patches the
toon palette textures (`*.dyt.emb`) of every character; colours and line art stay as they are.
See [docs/findings.md](docs/findings.md) for how it works and what did not.

**No game data is stored in this repo.** The mod is a set of scripts you run on your own copy of the
game; repacked CPKs contain the game's data and must not be redistributed.

### Requirements
- Steam copy of DB Xenoverse 1, Python 3 with Pillow, Wine (for CPKPack on Linux; run it directly on Windows)
- `CPKPack.exe` from [LibXenoverse](https://github.com/DarioSamo/LibXenoverse)

### Build and install
Work on copies and **back up your originals first** (`data2.cpk`, `datap1-3.cpk`).

```bash
G="$HOME/.local/share/Steam/steamapps/common/DB Xenoverse"   # your install
W=work/cpk; mkdir -p $W && cd $W && cp /path/to/CPKPack.exe .
for a in data data2 datap1 datap2 datap3; do
  cp "$G/$a.cpk" . && wine CPKPack.exe -x $a.cpk -d -o ${a}_raw && rm $a.cpk   # keep compressed
done
cd ../..
python3 scripts/build_matte.py work/cpk work/matte        # writes patched trees per archive
cd work/cpk
for a in data2 datap1 datap2 datap3; do
  cp -r ${a}_raw pack_$a && cp -r ../matte/$a/data pack_$a/
  wine CPKPack.exe -r pack_$a ${a}_matte.cpk && cp ${a}_matte.cpk "$G/$a.cpk"
done
```

Restart the game. To undo, restore your backups (or use Steam's "Verify integrity of game files").
Steam updates may overwrite the archives; re-run the install afterwards.

### Layout
- `scripts/build_matte.py`: patches every character palette, routing each file to the archive that wins
- `scripts/patch_base_ramp.py`: the actual palette edit (flatten bright ramp end, blank rim ramp)
- `scripts/xvlib.py`: CRILAYLA decompression, EMM and EMB readers
- `scripts/dx9dis.py`: small D3D9 shader disassembler (research tool)
- `docs/findings.md`: what controls the shine and what we tried

### Status
First version: most characters look matte, a few still look glossy and need per-character tuning
(add them to `AGGRESSIVE` in `build_matte.py` or tune `patch_base_ramp.py`).
