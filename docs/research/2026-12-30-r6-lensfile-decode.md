# lensfile.bin full decode (A7R VI firmware 1.02)

Date: 2026-12-30. Static analysis only.

## Inputs

- `extracted/firmware.tar_unpacked/0800_appli/lens/lensfile.bin`, 262,592 B,
  sha256 `49a08398bd47b917bc54497f247ef19fcb77df593610aea15e4ae0c466e24824`.
- Prior note in `FINDINGS-2026-12-30.md`: 57 VXxxxx entries, per-model blocks.
- cpapp-b strings contain the VX codes and `fixed_lensfile` (control: codes
  found readily; no `SEL…` model-name strings in cpapp-b/appFw).

## Container format (Direct observation)

- `u32` count = 57 at offset 0.
- 57 name records, 16 B each, NUL-padded ASCII, at offset 4.
- 57 `u32` sizes at offset 916; 57 `u32` absolute offsets at offset 1144;
  4 B zero pad; data begins at 1376. Offsets are cumulative
  (offset[i+1] = offset[i] + size[i]); last block ends 4 B before EOF with a
  zero trailer. No checksum field found in the container.
- Codes: 32× `VX89xx`, 18× `VX91xx`, 7× `VX92xx`. Eleven entries carry a
  concatenated suffix (`VX89058924`, `VX89138925`, …): base code + `8924` or
  `8925`, each appearing alongside the plain base entry — variant entries
  keyed by a second code (Inference: teleconverter/adapter combinations;
  which accessory each suffix denotes is Unverified).
- No human-readable lens names anywhere in the file (Direct observation:
  only VX codes are ASCII). Mapping VX codes to retail lens models is not
  in this file.

## Per-entry structure (Direct observation)

Every entry is an `LF` container: magic `LF`, u16 header length 16, u32
payload size (entry size − 16), u16 version (11 in 52 entries; 12 in 3;
14 in 1; 1 in 1), u16 zero, u32 numeric code (e.g. `0x8900` for VX8900;
suffix variants pack both codes, e.g. `0x89058924` read little-endian).
Payload is exactly three sub-blocks, each `magic(2) + u16(8) + u32 payload
size`, plus a 4 B zero trailer:

1. `ED` — the bulk (1,132–12,964 B).
2. `CS` — small (36–192 B), axis definitions (below).
3. `LC` — fixed 12 B payload: u16 flag (0 in 23 entries, 1 in 34), two
   multiples-of-16 values (432–2,480 and 528–5,312), two further u16
   (≈250–1,560 and ≈3,080–3,713), u16 zero. Field identities Unverified;
   magnitudes are consistent with geometry/crop parameters (Inference),
   not with AF caps (no small fps-like integers; absence control: the
   fps-scale values one would expect for AF-C caps do not appear).

## CS block: axes and radial knots (Direct observation)

CS payload is u16: three dims `A, B, C`, then A axis values, B axis values,
then C radial knot positions (optional zero pad to 4 B alignment accounts
for every size exactly).

- A = 1 for prime-like entries (single value, e.g. 48, 56, 68) and up to
  58 samples spanning up to 128 for zoom-like entries (Inference: zoom /
  focal axis). B = 1–25 samples (Inference: focus or aperture axis; B
  axis frequently terminates at 255 or 1792 sentinel-like maxima).
- C = radial knot count, 11–26 (mode 20). Knot positions start at 0 with
  ≈85-unit spacing (2048/24) and maxima 1536–2816 depending on entry.
- Comparison with ARW-embedded tables (16 distortion / 16 vignetting /
  32 CA knots full-frame): lensfile radial sampling is finer and
  entry-specific (up to 26 knots), so ARW tables are a resampling/
  reduction of richer body-side data, not a copy (Inference).

## ED block: correction data (partial decode)

- ED payload begins u16 `6, A, B, C, D, E, 0, …` with A/B/C identical to
  the CS dims in all 57 entries (Direct observation). D/E are small
  (1–10 / 1–7) sub-grid dims.
- Body is a sequence of records with small-integer headers
  (e.g. `[1,2,0,0,7]` followed by 12 u16 values ≈280–1,470 in VX8900;
  `[1,2,0,0,1]` + 12 values, 60 records at stride 17 u16, in VX8916).
  Values are smooth radial-profile-like sequences, often paired
  (two near-identical rows), consistent with per-(zoom, focus/aperture)
  radial correction profiles for multiple channels (Inference:
  distortion/shading/CA-class data; exact channel assignment and record
  grammar for multi-sample A/B entries are Unverified — record length
  varies with header fields).
- ED size does not factor as A×B×C; it scales with the number of
  populated (A,B) grid points actually stored (Inference: sparse grid).

## Coverage and AF caps

- 57 model/variant entries is far fewer than the E-mount catalog: this is
  a fallback/fixed database (`fixed_lensfile`), not the primary correction
  source — modern lenses supply DividedInfo tables at mount (see
  telemetry record). Which retail lenses the VX codes denote, and the
  FF vs APS-C split of the VX89/91/92 groups, are Unverified from this
  file alone; group sizes (32/18/7) and axis patterns suggest distinct
  lens families (Inference).
- No AF-C fps cap table: no per-entry small-integer fps fields in LC, and
  ED/CS contain only axis/profile data (Direct observation within this
  file; consistent with the earlier verdict that AF-C caps are
  lens-reported + computed, not body-table-driven).

## Limitations / next checks

- ED record grammar and channel semantics need cpapp-b disassembly of the
  lensfile consumer (search `fixed_lensfile` xref) or correlation against
  a known lens's ARW tables.
- VX-code → model mapping likely lives in appFw resources or lens
  DividedInfo IDs; correlating LC geometry fields against known image
  circles may identify entries.
- Suffix codes 8924/8925 identity Unverified.

## Artifacts

- `lensfile-entries.csv` alongside this report: all 57 entries with
  offset/size, LF version/code, axis dims and ranges, radial knot count/
  max, ED/CS sizes, LC fields.
