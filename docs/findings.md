# Findings: where the "oily" look comes from

Game: Dragon Ball Xenoverse 1 (Steam app 323470). The install only holds CPK archives:
`data.cpk`, `data2.cpk`, `datap1-3.cpk`. Later archives win: `datap3 > datap2 > datap1 > data2 > data`.
DLC characters (e.g. `GGK`, `GVG`, `GKG`) live inside the datap archives.

## Tooling
- **CPKPack** (Parax, shipped in [LibXenoverse](https://github.com/DarioSamo/LibXenoverse)) extracts and
  repacks the CPKs. It is a Win32 exe; it runs fine under Wine.
  Extract with `-d` (keep files compressed) and repack the tree; mixing a few uncompressed
  patched files into a repack of compressed ones works.
- Extracted files are CRILAYLA-compressed. `scripts/xvlib.py` decompresses them and reads EMM/EMB.
- `scripts/dx9dis.py` is a small D3D9 shader disassembler used to read the toon pixel shaders.

## How characters are shaded
Character materials (`.emm`) use toon shaders (`TOON_UNIF_STAIN2_DFD`, ...), compiled in
`adam_shader/shader_age_ps.emz`. Reading `TOON_UNIF_STAIN2_DFD_PS` shows the final colour is
built from lookups into per-character palette textures (`*.dyt.emb`, 128x128 DXT1):

- 8 lines of 16px per texture (`MatScale1X` picks the line). Inside a line:
  - rows 0-3: base shading ramp, indexed by a view-dependent term (facing the camera = right end)
  - rows 4-7: rim ramp, indexed by how edge-on the surface is to the camera
  - rows 8-11: specular ramp (black for the characters we checked)
- A shared global ramp, `lighting/cmn.emb`, exists but editing it had no visible effect on characters.

The oily look comes from the base ramp's bright end (a smooth bright gradient where a surface faces the
camera) and from the rim ramp (bright edges at grazing angles).

## Things that did NOT help
- `Glare` flag in the `.emm` (set to 0): no visible change.
- Editing `lighting/cmn.dyt` (XML) or `lighting/cmn.emb`: no visible change.
- Darkening palette highlights: only makes characters darker.
- Blanking the rim ramp alone: no change while the base ramp still has its gradient.

## What works (v1)
`scripts/patch_base_ramp.py` flattens the bright end of the base ramp (pixel >= 88) to the colour at
pixel 116 and blanks the rim ramp, working directly on DXT1 blocks (no re-encoding).
Ramps are not uniform across models:
- some keep a highlight on the left side (`GGK`, blue Goku): those get a softer pull toward the lit
  colour (`AGGRESSIVE` in `scripts/build_matte.py`);
- applying that rule everywhere dimmed others (Vegeta), so it is opt-in per character.

## Known limits
- Some characters still look glossy; they probably need per-character tuning.
- Palettes that are not 128x128 DXT1 (about 45 files: some ears, hair and tops, NMC variants) are skipped.
- Only the `chara/*` palettes are touched; effects, stages and the post-processing glow are not.
