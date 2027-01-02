# 12-bit ARW 6.0 trigger and AF-C lens-cap source in A7R VI 1.02 (static half of open question #5)

Date: 2026-12-30. Static analysis only; no camera I/O. Addresses
hletrd open question #5: "12-bit ARW 6.0 and AF-C lens caps …
continuous-shooting electronic-shutter standard Compressed RAW
(12-bit per Sony docs) from R6 1.02 and the source of lens-specific
AF-C caps (e.g. SEL50F18F listed under both 20 and 15 fps) remain
open" (`docs/findings.md` at `72065bf`).

## Inputs

| Input | Size | SHA-256 |
| --- | ---: | --- |
| `BODYDATA.DAT` (official ILCE-7RM6 1.02) | 338,327,032 B | `831fa09a2839840cd0066fec2cc7ad68c0bb574ecd28ecd4305a64690eb454e9` |
| `cpapp-b.bin` | 19,746,528 B | `f1dc9fc587584dd8c0785dddfab80941508ac992beb034465dfad86a19bd1ef0` |
| `lensfile.bin` (`0800_appli/lens/`) | 262,592 B | `49a08398bd47b917bc54497f247ef19fcb77df593610aea15e4ae0c466e24824` |
| `appFw.so`, `av-cam.bin` | string dumps `appfw-strings.txt`, `av-cam-strings.txt` | — |

Method: string/RTTI mining of appFw/cpapp-b/av-cam, field-distribution
analysis of the IMX01D sensor-mode array at `0xc1cbac` (stride
`0x328`), lensfile header parse, cross-check against repo records
(`2026-12-26-settings-bursts-and-raw.md`,
`2026-12-29-pal-recording-and-settings.md`,
`2026-12-30-r6-r5-feature-gates-and-rasters.md`,
`2026-12-30-xr2-sensors-and-ui-diff.md`). No disassembly of the
consuming code; where a verdict needs it, that is stated.

## Correction to our earlier sensor-mode record (Direct observation)

Our `sensor-mode-struct.md` (2026-12-30) claimed 60 entries with a
zero terminator at entry 60. That is wrong, and the repo's count is
right: the array is **104 slots, 90 populated, 14 zero-dimension**
(entries 60–61, 71–72, 76–77, 84–85, 89–90, 94–95, 100–101, 104–105
are zero-geometry but otherwise populated records, not terminators).
All 104 records are byte-unique. Entries 58–105 are the stills
family: full-frame `9984×6656` and APS-C `6528×4352` in repeating
blocks, plus `4980×3320` at 102–103. This matters for bit depth:
the earlier record saw only the two `0x228=15` full-res entries and
missed the `0x228=12` full-res variants that are the likely 12-bit
burst readout (below).

## 1. ARW bit depth

### What Sony documents (External report, via repo records)

14-bit still RAW generally; **12-bit only for continuous shooting +
standard Compressed RAW + electronic shutter together** on R6
(Compressed (HQ) listed separately, i.e. stays 14-bit). At the
20 fps setting, Lossless Comp and Compressed (HQ) are capped at
15 fps. This is the condition to explain, not firmware evidence.

### Firmware evidence (Direct observation)

- appFw raw-format enums: `STILL_RAW_FORMAT_{COMPRESS,LLC,
  UNCOMPRESS,XOCN,NONE,UNDEFINE}`, `STILL_RAW_TYPE_{COMPRESS,
  LOSSLESS,UNCOMPRESS,XOCN,INVALID}`, and the XOCN sub-enum
  **`STILL_XOCN_{NONE,HQ,CONT_SHOOTING,UNDEFINE}`**. The existence of
  a distinct `CONT_SHOOTING` XOCN variant — separate from `HQ` — is
  the firmware-side counterpart of Sony's documented split:
  standard Compressed in continuous shooting is a different encoder
  configuration from Compressed (HQ), not merely a rate cap.
  (Inference: `CONT_SHOOTING` = the 12-bit path; the enum name alone
  does not state bit depth.)
- cpapp-b carries `FW: XOCN_TYPE[%d]` and per-slot
  `stl_Rec_ParamRaw{1,2}.uc_StillRawFormat` parameter checks — raw
  format is selected per card slot in the capture sequencer.
- av-cam LLVC still encoder (`sfmc_still_llvc_enc`) logs
  `llvc encode : compress(%s) bit_depth(%s) picture_quality([%d])`
  and its bit-depth enum strings are `BIT_DEPTH_{8,10,14,16,
  UNKNOWN}` — **no `BIT_DEPTH_12`**. Fixed-point formats named are
  `14bit(u.10.4)` and `16bit(u.11.5)`. Inference: the LLVC encoder
  input is carried in a 14-bit (or 16-bit container) domain even for
  the 12-bit mode; the 12-bit reduction happens upstream (sensor
  readout / capture pipeline), and the encoder is told the effective
  depth via `bit_depth`/`picture_quality` parameters whose values
  need disassembly or a sample file to pin down. Absence control:
  `BIT_DEPTH_14` and `BIT_DEPTH_16` are found readily in the same
  dump; `VIDEO_BIT_LENGTH_12BIT` exists for video, so "12BIT" as a
  token is not invisible to the method.
- No menu key selects bit depth directly: appFw has
  `BKID_APP_SETTING_STILL_RAW_FILE_TYPE[_SLOT1/2]` and
  `BKID_APP_EXTERN_MENU_STILL_RAW_COMPRESS_MODE`, drive-mode and
  silent/electronic-shutter BKIDs, but no 12/14-bit setting.
  Bit depth is a derived consequence of (drive mode × raw type ×
  shutter type), consistent with Sony's documentation. (Direct
  observation of the key set; the derivation rule itself is in code,
  not strings.)

### Sensor readout side (Direct observation + Inference)

Full-frame stills entries come in both `0x228=15` and `0x228=12`
variants (9984×6656: entries 58–59, 63–64, 66–67, 82–83, 96–99 at
15; entries 62, 65, 68, 86 at 12; APS-C 6528×4352 likewise, 12 at
entries 73, 78, 81, 91). The `0x228=12` variants also differ in
`0x21c` (=2 vs 0/1), `0x22c` (=4 vs 15), `0x230` (=1 vs 2), feature
flags, window sub-structs, and register-table pointers — they are a
genuinely different readout mode, not a flag flip. Timing fields
`0x308`/`0x30c` are identical between the 15 and 12 variants of the
same geometry, so the difference is not frame-rate timing in this
struct.

Reading of `0x228` across all 104 slots: 4 = all video entries
(0–35), 12 = LV/AF windows + binned 4992×3328 + the burst stills
variants, 13 = entries 54–56 only (3328×2216 / 2176×1448), 15 =
stills pairs and zero-dimension slots. No field anywhere takes
literal 12/14/16 in the right pattern (control: literal rasters
9984/8192/4992 are found readily). Inference, bounded: `0x228` is a
mode-class/depth code whose ordering (stills-15 > 13 > 12 > video-4)
matches expected ADC-depth ordering, and the 15-vs-12 full-res pair
is the natural candidate for 14-bit vs 12-bit readout. The mapping
(15→14-bit? 12→12-bit literal? 13→?) is **Unverified** without the
consuming code or register tables. Note 12 could be literal 12-bit
while 15 is an enum for 14-bit-in-16-bit-container; the values do
not have to share a scheme.

Dual gain: entries 58/59 (and their repeats) remain the only
full-res entries with the populated `0xac`–`0xdc` extra-window block;
the `0x228=12` variants lack it. Inference: dual-gain readout is
tied to the `0x228=15` (presumed 14-bit) stills path, not the burst
path. Which of each 0/1 pair is dual-gain remains Unverified, as
does whether `BKID_APP_SETTING_DUAL_GAIN_SHOOTING` selects between
the pair members or a register-level toggle within one mode.
cpapp-b strings `DualGainHcLcCorrect`, `MCONV_HI is invalid in
DualGain mode` confirm a distinct dual-gain correction path.

### 16-bit path (Direct observation, bounded)

`BIT_DEPTH_16` and `16bit(u.11.5)` exist in av-cam, and pixel-shift
composite RAW is a documented R6 feature, but nothing found ties a
16-bit *sensor readout* to a stills mode: no sensor entry is
distinguishable as 16-bit, and Sony documents 14-bit maximum for
single-shot RAW. Inference: 16-bit is an internal/container and
composite-processing width, not an ADC depth. Unverified for
pixel-shift intermediate frames specifically.

### Verdict — bit depth

The 12-bit condition is **derived, not user-selected**: continuous
drive + standard Compressed (the `STILL_XOCN_CONT_SHOOTING` encoder
variant) + electronic shutter, per Sony documentation, with
firmware structure (distinct CONT_SHOOTING XOCN type, per-slot raw
format in cpapp, a separate `0x228=12` full-res sensor readout mode)
consistent with that rule at every point checked. Mechanical-shutter
continuous, single-shot, Lossless, Uncompressed, and Compressed
(HQ) remain on the 14-bit path (documented; firmware-consistent).
Silent mode as such is not the trigger — electronic shutter is;
silent merely forces it. Burst *rate* (30/20/15/10/5 selection) does
not appear in the documented condition; whether selecting 5 fps
continuous still drops to 12-bit is Unverified statically.

## 2. AF-C lens caps

### What needs explaining (External report, via repo records)

Sony's lens table groups lenses by maximum electronic-shutter AF-C
tracking rate (30/20/15 fps examples in repo record; SEL50F18F
listed in both 20 and 15 groups in US/CA/JP tables). Lens firmware
version, AF priority, and aperture also matter per Sony.

### Ruled out (Direct observation, confirming repo)

- `lensfile.bin` is not the cap table: header count 57 entries
  keyed by `VXxxxx` codes (16-byte name records; some codes carry
  `8924`/`8925` suffix variants, e.g. `VX89138924`), SHA-256 matches
  the repo's, and the repo established byte-identity across R5/A7 V/
  R6 — a body-independent optical-metadata file cannot encode
  R6-specific 30/20/15 caps. (Minor repo discrepancy: findings.md
  says "32 `VX89xx` codes"; the file has 57 entries total across
  VX89xx/VX91xx/VX92xx. The ruling-out argument is unaffected.)
- `AdamSequencer` is NPU job cadence, not lens caps (repo-verified;
  strings agree).
- No per-model cap table by name: neither appFw nor cpapp-b strings
  contain any `SEL…` lens model code (absence control: `VX9109`,
  `VX8001` and 40 distinct VX codes are found readily in cpapp-b).
  A body-side table keyed by numeric lens ID cannot be excluded by
  strings alone, but there is no named-model table.

### Positive evidence for a computed, lens-reported limit (Direct observation + Inference)

- cpapp-b computes the continuous interval at runtime:
  `FW: CalcCaptureContIntervalTime %d[ms]`, `GetBurstFps`, and the
  log line `isCapFirst:%d … FirstInterval[us]:%d ContInterval[us]:%d`.
  The repo verified the burst-interval switch (8/16/33/50/66/100/200
  ms → 120/60/30/20/15/10/5) in disassembly. A computed interval
  with a `GetBurstFps` accessor is consistent with caps emerging
  from per-frame budget terms rather than a lookup of fps by lens.
- The lens reports drive capability to the body: DividedInfo
  modules include **`IrisDrivabilityData`** (lens→body, two-part
  transfer, `Mount_DividedInfo_IrisDrivabilityData.cpp`) alongside
  cam-curve, breathing, color-shading, eclipse, f-no correction and
  SteadyShot. cpapp-b also has `CapRaw Calc Iris Last Drive Time:%d`
  — iris drive time is measured/computed per capture — plus
  `af_drive_speed` / `SET_AF_DRIVE_SPEED[%d]`, `uc_IrisDriveSpeed`,
  `sl_IrisDriveSum`, and appFw's
  `SILENT_DETAIL_SETTING_APERTURE_DRIVE_IN_AF`. Inference: the
  per-frame budget includes AF drive + iris drive terms parameterized
  by lens-reported drivability and current aperture, which is
  exactly the dependence Sony documents (lens version, aperture,
  AF priority). A lens whose focus/iris actuators cannot complete
  the cycle in 33 ms caps at 20 or 15 fps with tracking; the
  published table is then a tested-maxima summary, not the mechanism.
- Body-side special cases do exist but are narrow: `LC: WorldFastest
  NG because of VX9109,VX8001 or DSC Lens`, `…because of is_afc`,
  `…because of Not SCANLESS` — specific VX codes gate a "WorldFastest"
  AF mode. This proves the body does hard-code *some* per-lens-code
  AF behavior, so a hybrid (computed budget + hard-coded exceptions)
  cannot be excluded. It is not, on its face, a 30/20/15 fps table.
- Third-party/unknown lenses: `LensContrastAFSupport`,
  `PhaseAFSupported` exclusion factors in appFw show capability is
  negotiated from lens-reported information (`lens_information`
  amount/type), again pointing away from a body-side model list as
  the primary mechanism.

### Verdict — AF-C caps

**Primarily lens-reported capability + computed frame budget, not a
body-side per-model fps table.** `lensfile.bin` and `AdamSequencer`
are ruled out (agreeing with repo); no SEL-named table exists in
either binary; the interval is computed (`CalcCaptureContIntervalTime`)
from terms that include lens-reported iris drivability and AF drive
speed, matching Sony's documented dependencies (lens firmware
version, aperture, AF priority). Hard-coded per-VX-code AF gating
exists for at least the WorldFastest mode, so body-side exceptions
layered on the computed budget remain possible. The SEL50F18F 20-vs-15
ambiguity is consistent with a documentation error in a
tested-maxima table; firmware gives no way to resolve which number
Sony measured. Confidence: moderate — the budget-term composition
needs disassembly of `CalcCaptureContIntervalTime` callers to confirm
which lens-reported fields enter it.

## 3. Cross-check against repo claims

- **Agree:** ARW 6.0 = LLVC/XOCN still path (`STILL_RAW_FORMAT_XOCN`,
  `STILL_XOCN_HQ`, `HLG_LLVC`, `PBL_AIC_PORT_G7_LLVC` all present);
  12-bit condition as documented; lensfile/AdamSequencer ruled out;
  sensor array at `0xc1cbac` stride `0x328`, 90 populated modes
  (repo right, our earlier 60-entry record wrong — corrected above).
- **New:** `STILL_XOCN_CONT_SHOOTING` as the distinct encoder variant
  for the 12-bit condition; no `BIT_DEPTH_12` in the LLVC encoder
  enum (12-bit reduction is upstream of the encoder); `0x228=12`
  full-res/APS-C readout variants as the candidate 12-bit sensor
  mode; dual-gain window block absent from those variants;
  `CalcCaptureContIntervalTime` + `IrisDrivabilityData` +
  `CapRaw Calc Iris Last Drive Time` as the cap mechanism evidence;
  WorldFastest VX-code gating as proof of narrow body-side per-lens
  AF exceptions.
- **Minor discrepancy:** repo "32 `VX89xx` codes" in lensfile vs
  57 total entries observed. No effect on conclusions.

## Limitations

String/struct analysis only. The `0x228` depth-code mapping, the
`STILL_XOCN_CONT_SHOOTING` = 12-bit identification, encoder
`bit_depth` parameter values, and the `CalcCaptureContIntervalTime`
budget composition all need disassembly (Thumb-2 cpapp-b; load base
~`0x0ba00000` inferred) or sample files. Nothing here was measured
on a physical body.

## Next checks

1. **Sample ARWs from a retail R6 1.02** (the decisive test for the
   static half): continuous + e-shutter + standard Compressed at
   30/20/15/10/5 fps selections, plus mechanical-shutter and HQ
   controls. Check TIFF BitsPerSample / LLVC stream header bit-depth
   fields and decoded value quantization (12-bit data in a 14-bit
   container shows values ≡ 0 mod 4 after black-level handling).
   This settles whether rate selection matters, whether HQ truly
   stays 14-bit in continuous, and what the encoder writes.
2. Disassemble `CalcCaptureContIntervalTime` and `GetBurstFps`
   callers; enumerate budget terms and which DividedInfo fields feed
   them. Likewise the `0x228` consumer in the imager driver and the
   register tables the mode entries point to.
3. AF-C cap empirics: SEL50F18F (or any 15/20-group lens) on a
   retail body, AF-C e-shutter Hi+, measure frame intervals from
   EXIF timestamps / audio; repeat across apertures to test the
   iris-drive term. A lens-firmware-version pair for the same model
   would test the lens-reported-capability verdict directly.
4. Dual-gain: single-shot stills with Dual Gain Shooting on/off —
   compare readout noise/rolling shutter against the entry-pair
   hypothesis; check whether dual gain is available in continuous
   standard Compressed (predicted no, if tied to `0x228=15` path).

## Addendum 2026-12-30: CalcCaptureContIntervalTime traced (disassembly)

Method: Thumb-2 disassembly (capstone) of cpapp-b.bin, load base
`0x0ae00000` (verified in DCV caller trace). String xref for
`FW: CalcCaptureContIntervalTime %d[ms]` at fileoff `0x182ddc`
(movw/movt construction; no literal-pool pointer). The logged value
is `r6`, returned by the wrapper at fileoff `0x9c9838`, which packs
a parameter struct from its caller's context object and calls the
core at fileoff `0x1a35b0`. A second wrapper at `0x9c98ee` packs
the same struct from a different context layout (movie/other path).

### Core structure (Direct observation)

The core is a **max-of-terms table lookup, not a sum of budget
terms**. It dispatches on a mode field (struct `+0x4`, via a table
at VA `0xbb86e34` in a RAM segment not present in the file image):

- Mode class 1: returns 0 (no interval constraint).
- Mode class 2: `r5 = quantize_A(field+0x2c)`; if flag `+0x30`,
  `r5 = max(r5, quantize_B(field+0x2c))`; if flag `+0x31`,
  result `= max(r5, quantize_B(field+0x2c))`. If byte `+0x8` is
  clear, returns 100 ms (or falls through to table path if byte
  `+0x0` clear).
- Other path (`+0x24 == 0`): selects among four pointer tables
  (VA `0xbfaeb0c/eb2c/eb4c/eb6c`, RAM segment) indexed by
  `(field+0x28, field+0x2c)` returning a byte/halfword interval,
  or computes `1000 / field` (fps→ms) from one of four struct
  fields selected by mode `+0x10` ∈ 0..3, then passes through the
  same max-of-quantized-terms combination with flags
  `+0x30/+0x31/+0x32`.

The two quantizers (`0x97603c`, `0x976046`) are one function
(`0x975f8c`) with a flag: it reads two global bytes at
`0xc884f62+0xd8..0xdb` (mode/lens-class state, identity
Unverified), derives a row `lr ≤ 2` and column
`r5 = min(ip>>4, ip&0xf) ≤ 7`, and walks a table at VA
`0xbb834f0` (row stride 32 B, 8 u32 columns) for the first entry
≥ requested interval, returning it; default 200 ms on any
out-of-range/error path. So allowed intervals are a 3×8 table
quantized upward, indexed by global state — the table contents
live in a RAM segment absent from the file image and could not be
read statically (Unverified values; the 8/16/33/50/66/100/200 ms
ladder from GetBurstFps below is the plausible column set).

### GetBurstFps (Direct observation)

Function at fileoff `0x976050` maps interval→fps exactly:
8 ms→120, 16→60, 33→30, 50→20, 66→15, 100→10, 200→5; any other
interval logs `GetBurstFps` error and yields 5. A special case
(mode field == 4) maps interval ≤15→120, ≤33→60, ≤49→30 before
the exact-match ladder. This confirms caps are interval-first:
the fps a lens "gets" is whatever ladder rung the computed
interval quantizes to.

### Lens inputs (Inference, bounded)

No iris-drive-time or af_drive_speed value enters the core
arithmetically: the struct fields consumed are mode selectors,
flags, table indices, and an fps divisor. Lens influence must
therefore arrive pre-digested — the global bytes indexing the
quantizer table and the wrapper's context fields are set upstream
(where IrisDrivabilityData / af_drive_speed are consumed), and
the interval emerges from table selection + max() + upward
quantization, not from summing readout/AF/iris/shutter terms in
this function. Aperture dependence likewise enters via upstream
state, not arithmetic here. Which upstream writer sets the
quantizer index bytes from lens-reported drivability is the
remaining trace (Unverified).

### Hard-coded exceptions (Direct observation)

WorldFastest gating at fileoff `0x7a0124` is separate from the
interval core: three NG reasons logged (`Not SCANLESS`, `is_afc`,
`VX9109,VX8001 or DSC Lens`), each falling back to a default AF
mode call. It gates an AF mode, not an fps rung, confirming the
earlier reading: narrow per-lens-code exceptions exist beside,
not inside, the interval computation.

### Revised verdict

AF-C caps = **interval table selection + upward quantization to
the 8/16/33/50/66/100/200 ms ladder**, with lens/aperture
influence pre-digested into mode/index state upstream of
`CalcCaptureContIntervalTime`. No per-model fps table and no
additive budget in the traced code. Confidence raised to
moderate-high for the mechanism; table contents and the upstream
index writers remain Unverified (RAM-segment tables, further
caller trace needed).
