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
