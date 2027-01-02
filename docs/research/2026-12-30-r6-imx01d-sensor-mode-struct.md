# IMX01D sensor-mode struct array in A7R VI 1.02 cpapp-b.bin

Date: 2026-12-30 (corrected same day; see Correction). Static analysis
only; no camera I/O. Addresses hletrd open question #3 (808-byte
struct at `0xc1cbac`, stride `0x328`).

## Correction (2026-12-30)

The first version of this record claimed 60 entries ending in a zero
terminator. That was wrong; the repo's populated count (90) is right.
Entry 60 is zero-dimension only in its first 0x20 bytes — the rest of
the record (window sub-structs, class fields, timing, pointer tail) is
fully populated, and populated stills entries resume at 62. The error
was treating a zero-headed record as a terminator without checking
whether records beyond it resumed the pattern; the "terminator
control" cited originally only proved entry 60's head was zero, not
that the array ended. Independently re-scanned: the array is **106
slots (0–105), 90 populated, 16 zero-dimension** (60–61, 71–72,
76–77, 84–85, 89–90, 94–95, 100–101, 104–105), all 106 byte-unique,
ending at `0xc31a3c`, where a structurally different table begins
(scalar values 255/256/5008-class, no stride-0x328 geometry pattern).
Note: an intermediate note said "104 slots, 14 zero-dimension"; the
verified figures are 106/16 (90 populated either way).

Conclusions changed by the correction: (1) full-res stills exist in
both `0x228=15` and `0x228=12` variants — the 12-class variants are
the candidate 12-bit burst readout (see arw-depth record); (2) the
`0xac`–`0xdc` extra-window block is not unique to entries 58/59, it
is populated on every `0x228=15` stills entry, so the original
"58/59 = single- vs dual-gain pair" reading is withdrawn — the block
tracks the 15-class, and what the 0/1 pair members differ in (15
bytes) is Unverified; (3) APS-C 6528×4352 stills entries exist
(69–91). Conclusions unchanged: geometry field identification, entry
46 = 4992×3328 binned, A/B pairing, 36–43 strip tiling, no literal
bit-depth field, pointer-tail reading, PDAF absence.

## Inputs

| Input | Size | SHA-256 |
| --- | ---: | --- |
| `cpapp-b.bin` (from official ILCE-7RM6 1.02 `BODYDATA.DAT`, 338,327,032 B, sha256 `831fa09a…e9`) | 19,746,528 B | `f1dc9fc587584dd8c0785dddfab80941508ac992beb034465dfad86a19bd1ef0` |

Method: field-distribution analysis over all 106 slots (u16/u32 value
sets per offset), pairwise entry diffs, geometry correlation against
known R6 readout modes, string/RTTI context. No disassembly xref yet;
load base is inferred, not proven (see Limitations).

## Observations

### Array bounds (Direct observation)

- 106 slots at `0xc1cbac`, stride `0x328`, ending `0xc31a3c`, followed
  by a different table. 90 populated, 16 zero-dimension (listed
  above); zero-dimension records are otherwise populated (class
  fields `0x228=15/0x22c=15/0x230=2`, timing matching the preceding
  stills block, live pointer tail) — Inference: placeholder/disabled
  variants of the stills family, not terminators. All 106 records
  byte-unique.
- Layout: 0–35 video, 36–43 strip/AF variants of 8K/5K, 44–57 LV/AF
  windows + binned stills, 58–105 stills family (full-frame
  9984×6656, APS-C 6528×4352, 4980×3320 at 102–103, LV windows
  repeated at 92–93).

### Geometry fields (Direct observation + Inference)

- `0x0` u16 = readout width, `0x2` u16 = readout height. Exact known
  rasters: 9984×6656 (16 entries), 6528×4352 APS-C (12), 8192×4608
  8K (6), 4992×3328 2×2-binned 3:2 (entry 46 only), 4980×3320 (8;
  video 22–27 plus stills-class 102–103), 4980×2800 (10), 6308×3548
  (6), 4552×2560 (8), 3312×1860/3144×1768 (4 each), small LV/AF
  windows (3328×1108, 2176×724, 3264×2176, 3328×738, 2176×482,
  3328×2216, 2176×1448, 2048×1364).
- `0x4` u16 = total/line width incl. blanking (10092/10088 full
  frame, 6624 APS-C, 8728 8K, 5046/6624/3364/3316/2212 binned/crop).
- `0x6` u16 small (8–132) = vertical blanking/offset (Inference).
- `0x8`–`0x1ac`: repeated window sub-structs; `0x1d4`–`0x21a`
  output-window geometry, `0x1d8` u16 downstream raster width
  (3840/2176/2160/2048/1984/1920/1664/1280/1088/1072/960/0).
  `0x1d4` x-offset tiles entries 36–43 into 960-wide strips
  (Inference: split readout / PDAF strip windows) — unchanged.
- Near-duplicate pairs differing in window offsets and `0x21c`
  (0/1; 2/3 in 36–43; singleton 2 for 12-class stills): Inference —
  phase/variant index. A/B pairing conclusion unchanged; note
  12-class stills entries are singletons (`0x21c=2`, no pair).

### Scalar fields at 0x21c–0x253 (Direct observation)

| Offset | Values | Reading |
| --- | --- | --- |
| `0x21c` u32 | 0,1,2,3 | variant/phase index (Inference) |
| `0x220` u32 | always 1 | constant |
| `0x224` u32 | always 0 | constant |
| `0x228` u32 | 4 (0–35 video), 12 (LV/AF, binned, burst stills), 13 (54–56), 15 (stills + zero slots); counts 36/29/3/38 | mode-class / bit-depth code |
| `0x22c` u32 | 0, 4 (12-class), 15 (15-class) | secondary class code |
| `0x230` u32 | 2 (video, 15-class), 4 (36–43), 1 (12/13-class) | binning/skip or tap count (Inference) |
| `0x234`–`0x250` | eight u32 flags (+`0x24c` bit16) | pattern by class: 15-stills `11000100`, 12-stills `01110100`, video `01011111` |

### Stills 15-class vs 12-class (Direct observation + Inference)

- Full-frame: 15-class pairs at 58–59, 63–64, 66–67, 82–83, 96–99;
  12-class singletons at 62, 65, 68, 86. APS-C: 15-class pairs
  69–70, 74–75, 79–80, 87–88; 12-class singletons 73, 78, 81, 91.
- 12-class differs from 15-class in `0x21c` (2 vs 0/1), `0x22c`
  (4 vs 15), `0x230` (1 vs 2), flag pattern, output width (1984/2048
  vs 0), window sub-structs, register pointers (~305 differing bytes
  vs entry 58) — a genuinely different readout mode, not a flag flip.
- Timing `0x308`/`0x30c` identical between classes at same geometry
  (123/6639 full-frame, 147/4491 and 135/4479 APS-C variants,
  135/6651 at 82–86): the class difference is not frame-rate timing
  in this struct.
- `0xac`–`0xdc` extra-window block: populated on all 22 populated
  15-class stills entries (and zero slots 94–95), absent from every
  12-class entry. Inference: tied to the 15-class (presumed 14-bit,
  dual-gain-capable) path; absent from the candidate 12-bit burst
  path. Original single-vs-dual-gain pair reading withdrawn.
- No literal 12/14/16 depth field (control: literal rasters found
  readily). `0x228` ordering 15 > 13 > 12 > 4 matches expected ADC
  depth ordering; 15-vs-12 full-res pair is the natural 14-bit vs
  12-bit candidate. Mapping Unverified without consuming code.
- No literal fps field; `0x308`/`0x30c` scale with readout size
  (timing denominators, Inference). Exact fps Unverified.

### Pointer tail 0x254–0x327 (Direct observation + Inference)

- ~50 u32 pointers into `0x0ba3xxxx`–`0x0ba4xxxx` (load base
  ≈`0x0ba00000` inferred); several constant across entries, rest vary
  per mode — Inference: per-mode sensor register-write tables.
- `0x324` packs two u16 timing/blanking values (Inference).

### PDAF relevance (Inference)

- No PD-type flag identifiable in the struct (absence control: ZPD/
  DualPD/MetalPD strings found readily in same binary). LV/AF windows
  and strip tiling consistent with AF readout; DualPD vs MetalPD not
  settleable from this array. Unchanged by correction.

### Side finding (Direct observation)

- DCV deconvolution tables ship in firmware
  (`sabin/dcv_psf_table_*.bin`); decoded separately
  (dcv-psf-tables.md): generic isotropic diffraction-correction
  kernels, still axis f/9.0–12.5 inferred, field grid byte-identical.

## Per-entry table

`entry-table.md` alongside (generated, all 106 slots). Confidence:
geometry high for 8K, 4992×3328, full/APS-C stills; medium for
5K/6.3K/4.5K video families (exact product-mode assignment
Unverified); low for LV/AF windows.

## Limitations

- No disassembly: consuming code not located, load base inferred,
  field semantics beyond geometry are Inference.
- Zero-dimension slots' purpose (disabled variant vs second-sensor
  placeholder) Unverified.
- Register tables behind pointer tail not decoded; ADC depth, PD
  configuration, exact timing likely literal there.

## Next checks

1. Disassemble consumer of `0x228`/`0x230` (capstone; load base
   ~`0x0ba00000`) and the array-index computation to confirm 106.
2. Decode tail register tables for a 15-class vs 12-class pair
   (58 vs 62) to settle depth/dual-gain assignment.
3. Sample ARWs (continuous + e-shutter + standard Compressed) to tie
   12-class readout to documented 12-bit mode.

## Appendix: per-entry fields

| # | W×H (0x0/0x2) | total W (0x4) | 0x6 | out (0x1d8) | 0x228 | 0x22c | 0x230 | 0x21c | 0x308 | 0x30c | DG |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 8192×4608 | 8728 | 24 | 3840 | 4 | 0 | 2 | 0 | 33 | 4629 | no |
| 1 | 8192×4608 | 8728 | 24 | 3840 | 4 | 0 | 2 | 1 | 33 | 4629 | no |
| 2 | 4552×2560 | 5046 | 28 | 1920 | 4 | 0 | 2 | 0 | 39 | 2595 | no |
| 3 | 4552×2560 | 5046 | 28 | 1920 | 4 | 0 | 2 | 1 | 39 | 2595 | no |
| 4 | 4552×2560 | 5046 | 28 | 1920 | 4 | 0 | 2 | 0 | 39 | 2595 | no |
| 5 | 4552×2560 | 5046 | 28 | 1920 | 4 | 0 | 2 | 1 | 39 | 2595 | no |
| 6 | 4552×2560 | 6624 | 40 | 1920 | 4 | 0 | 2 | 0 | 57 | 2601 | no |
| 7 | 4552×2560 | 6624 | 40 | 1920 | 4 | 0 | 2 | 1 | 57 | 2601 | no |
| 8 | 4552×2560 | 6624 | 40 | 1920 | 4 | 0 | 2 | 0 | 57 | 2601 | no |
| 9 | 4552×2560 | 6624 | 40 | 1920 | 4 | 0 | 2 | 1 | 57 | 2601 | no |
| 10 | 4980×2800 | 5046 | 16 | 2176 | 4 | 0 | 2 | 0 | 27 | 2823 | no |
| 11 | 4980×2800 | 5046 | 16 | 2160 | 4 | 0 | 2 | 1 | 27 | 2823 | no |
| 12 | 6308×3548 | 6624 | 50 | 2176 | 4 | 0 | 2 | 0 | 69 | 3597 | no |
| 13 | 6308×3548 | 6624 | 50 | 2160 | 4 | 0 | 2 | 1 | 69 | 3597 | no |
| 14 | 4980×2800 | 5046 | 16 | 2176 | 4 | 0 | 2 | 0 | 27 | 2823 | no |
| 15 | 4980×2800 | 5046 | 16 | 2160 | 4 | 0 | 2 | 1 | 27 | 2823 | no |
| 16 | 6308×3548 | 6624 | 50 | 2176 | 4 | 0 | 2 | 0 | 69 | 3597 | no |
| 17 | 6308×3548 | 6624 | 50 | 2160 | 4 | 0 | 2 | 1 | 69 | 3597 | no |
| 18 | 4980×2800 | 5046 | 16 | 2176 | 4 | 0 | 2 | 0 | 27 | 2823 | no |
| 19 | 4980×2800 | 5046 | 16 | 2160 | 4 | 0 | 2 | 1 | 27 | 2823 | no |
| 20 | 6308×3548 | 6624 | 50 | 2176 | 4 | 0 | 2 | 0 | 69 | 3597 | no |
| 21 | 6308×3548 | 6624 | 50 | 2160 | 4 | 0 | 2 | 1 | 69 | 3597 | no |
| 22 | 4980×3320 | 5046 | 8 | 1920 | 4 | 0 | 2 | 0 | 45 | 3303 | no |
| 23 | 4980×3320 | 5046 | 8 | 1920 | 4 | 0 | 2 | 1 | 45 | 3303 | no |
| 24 | 4980×3320 | 5046 | 8 | 1920 | 4 | 0 | 2 | 0 | 45 | 3303 | no |
| 25 | 4980×3320 | 5046 | 8 | 1920 | 4 | 0 | 2 | 1 | 45 | 3303 | no |
| 26 | 4980×3320 | 5046 | 8 | 1920 | 4 | 0 | 2 | 0 | 45 | 3303 | no |
| 27 | 4980×3320 | 5046 | 8 | 1920 | 4 | 0 | 2 | 1 | 45 | 3303 | no |
| 28 | 3312×1860 | 3364 | 14 | 960 | 4 | 0 | 2 | 0 | 0 | 0 | no |
| 29 | 3312×1860 | 3364 | 14 | 960 | 4 | 0 | 2 | 1 | 0 | 0 | no |
| 30 | 3144×1768 | 3316 | 28 | 960 | 4 | 0 | 2 | 0 | 39 | 1803 | no |
| 31 | 3144×1768 | 3316 | 28 | 960 | 4 | 0 | 2 | 1 | 39 | 1803 | no |
| 32 | 3312×1860 | 3364 | 14 | 1088 | 4 | 0 | 2 | 0 | 0 | 0 | no |
| 33 | 3312×1860 | 3364 | 14 | 1072 | 4 | 0 | 2 | 1 | 0 | 0 | no |
| 34 | 3144×1768 | 3316 | 28 | 1088 | 4 | 0 | 2 | 0 | 39 | 1803 | no |
| 35 | 3144×1768 | 3316 | 28 | 1072 | 4 | 0 | 2 | 1 | 39 | 1803 | no |
| 36 | 8192×4608 | 8728 | 24 | 960 | 12 | 0 | 4 | 2 | 33 | 4629 | no |
| 37 | 8192×4608 | 8728 | 24 | 960 | 12 | 0 | 4 | 3 | 33 | 4629 | no |
| 38 | 8192×4608 | 8728 | 24 | 960 | 12 | 0 | 4 | 0 | 33 | 4629 | no |
| 39 | 8192×4608 | 8728 | 24 | 960 | 12 | 0 | 4 | 1 | 33 | 4629 | no |
| 40 | 4980×2800 | 5046 | 16 | 960 | 12 | 0 | 4 | 2 | 27 | 2823 | no |
| 41 | 4980×2800 | 5046 | 16 | 960 | 12 | 0 | 4 | 3 | 27 | 2823 | no |
| 42 | 4980×2800 | 5046 | 16 | 960 | 12 | 0 | 4 | 0 | 27 | 2823 | no |
| 43 | 4980×2800 | 5046 | 16 | 960 | 12 | 0 | 4 | 1 | 27 | 2823 | no |
| 44 | 3328×1108 | 3364 | 8 | 1664 | 12 | 4 | 1 | 2 | 0 | 0 | no |
| 45 | 3328×1108 | 3364 | 8 | 1664 | 12 | 4 | 1 | 2 | 0 | 0 | no |
| 46 | 4992×3328 | 5046 | 8 | 1664 | 12 | 4 | 1 | 2 | 45 | 3303 | no |
| 47 | 2176×724 | 2212 | 18 | 2048 | 12 | 4 | 1 | 2 | 0 | 0 | no |
| 48 | 2176×724 | 2212 | 18 | 2048 | 12 | 4 | 1 | 2 | 0 | 0 | no |
| 49 | 3264×2176 | 3316 | 42 | 1088 | 12 | 4 | 1 | 2 | 51 | 2223 | no |
| 50 | 3328×738 | 3364 | 8 | 1664 | 12 | 4 | 1 | 2 | 0 | 0 | no |
| 51 | 3328×738 | 3364 | 8 | 1664 | 12 | 4 | 1 | 2 | 0 | 0 | no |
| 52 | 2176×482 | 2212 | 8 | 2048 | 12 | 4 | 1 | 2 | 0 | 0 | no |
| 53 | 2176×482 | 2212 | 8 | 2048 | 12 | 4 | 1 | 2 | 0 | 0 | no |
| 54 | 3328×2216 | 3364 | 8 | 1664 | 13 | 0 | 1 | 2 | 0 | 0 | no |
| 55 | 2176×1448 | 2212 | 28 | 2048 | 13 | 0 | 1 | 2 | 0 | 0 | no |
| 56 | 2176×1448 | 2212 | 28 | 1920 | 13 | 0 | 1 | 2 | 0 | 0 | no |
| 57 | 2048×1364 | 10092 | 78 | 2048 | 12 | 4 | 1 | 2 | 81 | 6597 | no |
| 58 | 9984×6656 | 10092 | 50 | 0 | 15 | 15 | 2 | 0 | 123 | 6639 | yes |
| 59 | 9984×6656 | 10092 | 50 | 0 | 15 | 15 | 2 | 1 | 123 | 6639 | yes |
| 60 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 0 | 123 | 6639 | no |
| 61 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 1 | 123 | 6639 | no |
| 62 | 9984×6656 | 10092 | 50 | 1984 | 12 | 4 | 1 | 2 | 123 | 6639 | no |
| 63 | 9984×6656 | 10092 | 50 | 0 | 15 | 15 | 2 | 0 | 123 | 6639 | yes |
| 64 | 9984×6656 | 10092 | 50 | 0 | 15 | 15 | 2 | 1 | 123 | 6639 | yes |
| 65 | 9984×6656 | 10092 | 50 | 1984 | 12 | 4 | 1 | 2 | 123 | 6639 | no |
| 66 | 9984×6656 | 10092 | 50 | 0 | 15 | 15 | 2 | 0 | 123 | 6639 | yes |
| 67 | 9984×6656 | 10092 | 50 | 0 | 15 | 15 | 2 | 1 | 123 | 6639 | yes |
| 68 | 9984×6656 | 10092 | 50 | 1984 | 12 | 4 | 1 | 2 | 123 | 6639 | no |
| 69 | 6528×4352 | 6624 | 132 | 0 | 15 | 15 | 2 | 0 | 147 | 4491 | yes |
| 70 | 6528×4352 | 6624 | 132 | 0 | 15 | 15 | 2 | 1 | 147 | 4491 | yes |
| 71 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 0 | 147 | 4491 | no |
| 72 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 1 | 147 | 4491 | no |
| 73 | 6528×4352 | 6624 | 132 | 2048 | 12 | 4 | 1 | 2 | 147 | 4491 | no |
| 74 | 6528×4352 | 6624 | 120 | 0 | 15 | 15 | 2 | 0 | 135 | 4479 | yes |
| 75 | 6528×4352 | 6624 | 120 | 0 | 15 | 15 | 2 | 1 | 135 | 4479 | yes |
| 76 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 0 | 135 | 4479 | no |
| 77 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 1 | 135 | 4479 | no |
| 78 | 6528×4352 | 6624 | 120 | 2048 | 12 | 4 | 1 | 2 | 135 | 4479 | no |
| 79 | 6528×4352 | 6624 | 120 | 0 | 15 | 15 | 2 | 0 | 135 | 4479 | yes |
| 80 | 6528×4352 | 6624 | 120 | 0 | 15 | 15 | 2 | 1 | 135 | 4479 | yes |
| 81 | 6528×4352 | 6624 | 120 | 2048 | 12 | 4 | 1 | 2 | 135 | 4479 | no |
| 82 | 9984×6656 | 10088 | 62 | 0 | 15 | 15 | 2 | 0 | 135 | 6651 | yes |
| 83 | 9984×6656 | 10088 | 62 | 0 | 15 | 15 | 2 | 1 | 135 | 6651 | yes |
| 84 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 0 | 135 | 6651 | no |
| 85 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 1 | 135 | 6651 | no |
| 86 | 9984×6656 | 10088 | 62 | 1984 | 12 | 4 | 1 | 2 | 135 | 6651 | no |
| 87 | 6528×4352 | 6624 | 132 | 0 | 15 | 15 | 2 | 0 | 147 | 4491 | yes |
| 88 | 6528×4352 | 6624 | 132 | 0 | 15 | 15 | 2 | 1 | 147 | 4491 | yes |
| 89 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 0 | 147 | 4491 | no |
| 90 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 1 | 147 | 4491 | no |
| 91 | 6528×4352 | 6624 | 132 | 2048 | 12 | 4 | 1 | 2 | 147 | 4491 | no |
| 92 | 3328×1108 | 3364 | 8 | 1280 | 12 | 4 | 1 | 2 | 0 | 0 | no |
| 93 | 2176×724 | 2212 | 18 | 1280 | 12 | 4 | 1 | 2 | 0 | 0 | no |
| 94 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 0 | 0 | 0 | yes |
| 95 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 1 | 0 | 0 | yes |
| 96 | 9984×6656 | 10092 | 50 | 0 | 15 | 15 | 2 | 0 | 123 | 6639 | yes |
| 97 | 9984×6656 | 10092 | 50 | 0 | 15 | 15 | 2 | 1 | 123 | 6639 | yes |
| 98 | 9984×6656 | 10092 | 94 | 0 | 15 | 15 | 2 | 0 | 0 | 0 | yes |
| 99 | 9984×6656 | 10092 | 94 | 0 | 15 | 15 | 2 | 1 | 0 | 0 | yes |
| 100 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 0 | 0 | 0 | no |
| 101 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 1 | 0 | 0 | no |
| 102 | 4980×3320 | 5046 | 8 | 0 | 15 | 15 | 2 | 0 | 45 | 3303 | yes |
| 103 | 4980×3320 | 5046 | 8 | 0 | 15 | 15 | 2 | 1 | 45 | 3303 | yes |
| 104 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 0 | 45 | 3303 | no |
| 105 | 0×0 | 0 | 0 | 0 | 15 | 15 | 2 | 1 | 45 | 3303 | no |
