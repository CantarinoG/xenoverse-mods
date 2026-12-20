# Workflow notes

Game: DB Xenoverse 1 (Steam app 323470). Install holds only CPKs (`data.cpk`, `data2.cpk`, `datap1-3.cpk`).

## Approach (from LibXenoverse docs)
- Override files from `data.cpk` by shipping a `data/` folder inside a repacked `data2.cpk`
  (small, fast to repack).
- Use CPKPack (Parax) to extract/repack: `CPKPack -x data2.cpk -d -o out` (keep compressed),
  `CPKPack -r folder out.cpk`. Repacking *uncompressed* data2 reportedly crashes the game,
  so extract with `-d` (compressed) and only replace files we modify.
- CPKPack.exe is Win32; run it with Wine on Linux.
- `emmxml.exe` (LibXenoverse) converts `.emm` <-> XML.

## Steps
1. Extract data2.cpk (compressed) into `work/` (gitignored).
2. Convert character `.emm` to XML, find the specular/gloss parameters.
3. Script the edit (`scripts/`), repack, test in game.
4. Package only modified files for release.

## Findings so far
- CPKPack works under Wine (`wine CPKPack.exe -x data2.cpk -d -o data2_raw`): 2030 files, 99 `.emm`.
- Extracted-compressed files are CRILAYLA; `scripts/xvlib.py` decompresses them and parses EMM.
- Character materials use toon shaders (`TOON_UNIF_STAIN2_DFD`, ...). There is no specular param.
  Params: `MatCol0-3 RGBA`, `MatScale0/1 XYZW`, `Glare` (int flag), rarely `ReflectCoeff`.
  Shininess is likely driven by `Glare` and the toon/colour palette lookup (`MatScale1X` = palette line).
- Next: extract data.cpk (most characters), then test `Glare=0` and palette tweaks in game.
