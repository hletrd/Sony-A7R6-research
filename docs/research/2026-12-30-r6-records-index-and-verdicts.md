# R6 static-analysis records: index and verdicts (2026-12-30)

Index for the eleven records in this contribution, mapped to
`docs/findings.md` open questions, with the specific verdict each
record reaches. Inputs for all: ILCE-7RM6 firmware 1.02
`BODYDATA.DAT` sha256 `831fa09a…454e9`, `cpapp-b.bin`
sha256 `f1dc9fc5…` (Thumb-2, load base `0x0ae00000` verified by
18,623 literal pointers landing on string starts). Evidence labels
follow repo convention: Direct observation / Inference / Unverified.

## Open question 2 — Lattice MachXO3L FPGA (`pwm_fpga.bit`)

Record: `2026-12-30-r6-pwm-fpga-role.md`

- Direct: plain Diamond bitstream, `LCMXO3L-1300E-5WLCSP36`,
  design `hermes_impl1`, compressed, `Security: Off`, CRC-16 only.
- Direct (Trellis decode, two independent decompressors agree):
  5× `OUTPUT_MIPI` pads (4 data + clock), 13 LVTTL inputs,
  2 differential input pairs, one PLL, no BRAM, 1,228/1,280 LUTs.
- **Corrected 2027-01-01:** upstream `366b734` identifies the FPGA
  as the IBIS (TC) stabilizer PWM FPGA with a software loader
  (`tc_fpga_job_GetSramData`, BK4 `0x00fa02c6` staging, 42-state
  SPI programming state machine). This record's no-loader /
  MIPI-bridge conclusions are retracted in the record itself; the
  Trellis bitstream decode stands. Loader references the image by
  BK4/staging address, not filename — filename greps were the
  wrong absence test.

## Open question 3 — IMX01D sensor-mode struct (`0xc1cbac`, stride `0x328`)

Record: `2026-12-30-r6-imx01d-sensor-mode-struct.md`

- Direct: 106 slots, 90 populated, 16 zero-head placeholders
  (class/timing/pointer fields populated — not terminators).
  Geometry at `0x0`/`0x2`/`0x4` (width/height/total line width).
- Direct: entry 46 = 4992×3328 2×2-binned 3:2, unique in array;
  entries 36–43 tile 8192-wide readout into 960-wide strips.
- Direct: stills family 58–105 — full-frame 9984×6656 (16),
  APS-C 6528×4352 (12); 15-class entries paired, 12-class
  singletons differing in class fields/flags/windows/register
  pointers; extra-window block `0xac`–`0xdc` tracks 15-class only.
- Inference: 12-class = candidate 12-bit burst readout; no literal
  12/14/16 ADC field exists (absence control: literal rasters
  found readily); `0x228` class code is the depth candidate.
- Correction included: initial 60-entry count was a misread of a
  zero-head placeholder as terminator; repo's 90-populated count
  was correct.

## Open question 5 — 12-bit ARW 6.0 and AF-C lens caps (static half)

Record: `2026-12-30-r6-arw-depth-and-afc-caps.md`

- Direct: no 12/14-bit menu key; av-cam encoder enum
  `BIT_DEPTH_{8,10,14,16}` has no 12 — reduction is upstream of
  the encoder, carried in a 14/16-bit container; distinct
  `STILL_XOCN_CONT_SHOOTING` encoder variant exists.
- Direct (disassembly): AF-C interval is table selection + upward
  quantization, not an additive budget; `GetBurstFps` maps
  8/16/33/50/66/100/200 ms → 120/60/30/20/15/10/5 fps.
- Inference: caps are lens-reported (`IrisDrivabilityData`) +
  computed interval, not a body per-model table (no `SEL…`
  strings; lensfile contains no fps fields — see lensfile record).
- Unverified: whether 5 fps continuous still drops to 12-bit;
  sample ARWs from a retail 1.02 body settle it.

## Areas not previously claimed in findings.md

- `2026-12-30-r6-af-ibis-lens-telemetry.md` — ZPD computes
  per-zone signed defocus + BlurCircle internally, none exported;
  `astig` zero hits in cpapp-b/appFw (absence control passes);
  full IBIS gyro/Hall/PID telemetry internal only; lens
  DividedInfo block inventory.
- `2026-12-30-r6-zpd-grid-and-pd-type.md` — defocus grid
  33×23 = 759 zones (row stride 66 B direct); per-zone int16
  defocus + uint8 validity + uint16 score; BlurCircle derived
  `|defocus|×100/A/B`; IMX01D DualPD/2PD inference
  moderate-strong; subcpu2 = Cortex-A7 RTOS ZPD/IBIS offload.
- `2026-12-30-r6-dividedinfo-layouts.md` — 18-entry dispatch by
  data-type ID; cam curve 14 B header (fc_pitch at `+0xa`) +
  129-entry table + 129×15 u16 grid, bilinear, OVERINF/OVERMOD
  extrapolation; breathing shares grid layout, flash-cached
  5 slots; Fno max 1424 B, Iris max 0x1ffc, SteadyShot inert.
- `2026-12-30-r6-dcv-psf-tables.md` +
  `2026-12-30-r6-dcv-pipeline.md` — deconvolution detail kernels
  decoded: type-A 13×13 quincunx (85 taps, exact D4/isotropic),
  type-B 7×7, A,B,B channel pattern; still axis f/9.0–12.5
  (×512), Q15 bilinear interpolation, clamp outside axis, no
  caller gating and no stage gate — DCV always-on at every
  aperture when mode predicate passes; post-demosaic Y/C domain;
  ARW not deconvoluted (high-confidence inference, decisive
  tripod test specified); field grid format-supported but shipped
  byte-identical; no lens/focal/focus axis, no astigmatism.
- `2026-12-30-r6-lensfile-decode.md` — 57 entries, `LF`
  container, ED/CS/LC sub-blocks; CS axes finer than ARW knot
  tables (ARW is a reduction); 11 base+suffix variants
  (teleconverter inference); no AF-cap fields.
- `2026-12-30-xr2-parser-surface.md` — defensive inventory:
  PTP dominant control plane (1,239 strings, `libptp.so`), SD
  settings imports integrity-not-authentication, update path
  RSA-3072 + OP-TEE, SENSER v2 closes XR service-mode class,
  `sbin/sshd` ships with listen conditions Unverified;
  reachability ranking included.

## Remaining open after this contribution

Q1 CFexpress `LnkSta`, Q4 Wi-Fi 6E chainmask, Q6 code
execution/language/open gate, Q7 Camset definition (needs retail
body diffs), Q8 clocks/cache/LPDDR — all require hardware or a
retail body; static analysis on Q2/Q3/Q5 is exhausted as far as
the 1.02 package allows.
