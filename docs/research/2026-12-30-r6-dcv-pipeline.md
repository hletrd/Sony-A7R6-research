# A7R VI 1.02 DCV deconvolution: pipeline placement, ARW scope, custom kernels

Date: 2026-12-30

## Question

When is DCV applied, does it touch ARW raw pixel data, and could a
user load custom deconvolution kernels (e.g. per-copy astigmatic
PSFs) into the A7R VI?

Inputs: fw 1.02 extraction and string dumps in this directory;
`dcv-psf-tables.md` (7×7 int16 DC-removed kernels, still axis
f/9.0–12.5 inferred, field grid byte-identical, generic isotropic);
`FINDINGS-2026-12-30.md`; hletrd repo findings (RSA-3072 update
signing, SENSER v2 RSA-4096, OP-TEE, inline eMMC crypto).

## 1. Pipeline placement

Direct observations (cpapp-b strings):

- CAM0/CAM1 hardware block order in the SGC table list:
  `CTRL-L0, HEAD, CTRL-L1, ARC DMS, ARC IDMS, CAS, DCV, DCV PSF,
  NRV, CTRL-L2, NRS, SIG, DEV, DEV PFR`. CLV0/CLV1 (live view)
  lists are identical minus `DCV`/`DCV PSF`/`NRV` — DCV exists only
  in the capture/movie (CAM) pipeline, not live view.
- Capture sequence names: `Sequence_Capture_PREPAREDEV_NONE`,
  `..._PREPARE_DCV_MBL_LSS_SPC`, `..._PREPARE_DCV_MBL`,
  `..._PREPARE_DCV`, `..._PREPARE_ADJ_YC_L_BAL`, `..._PREPARE_ADJ_YC`,
  `..._PREPARE_ADJ_RAW`. DCV preparation is part of *develop*
  preparation (PREPAREDEV), grouped with MBL/LSS/SPC (SPC = Spica
  detail/sharpening tap tables, `spica_cetus_*_y/c_tap_*.bin`,
  loaded by the same ODL mechanism), and is a distinct branch from
  `ADJ_RAW` (raw adjustment) and `ADJ_YC` (YC adjustment).
- `Stage_PrepareDeconv` errors: PSF table allocation, binary-data
  address, ParamSet, `api_DCVP_Start`, release — the table is
  loaded and the DCVP block started during capture preparation,
  before readout completes (inference from PREPAREDEV placement).
- IQC parameter jobs: `job_IQC_GetDcvpParam` /
  `sjob_IQC_PsfSearchSync` call `dig_dcvp_psf_search`. Neighbouring
  IQC jobs cover NR (`CAMNRS`), shading (`SHD`, `Wvi`), LSS, MBL,
  demosaic (`SuperDemosaic`), and developing-main parameter sets.

Inference: DCV sits after demosaic-class blocks (ARC DMS/IDMS) and
CAS, before NRV/NRS noise reduction, SIG, and DEV (develop to YC).
The A,B,B kernel block pattern (one luma-like, two chroma-like,
per dcv-psf-tables.md) and the Y/C split of the sibling Spica tap
tables indicate operation in a Y/C-like domain, post-demosaic,
pre- or inter-NR, as part of the detail/sharpening stage of
in-camera development — not on Bayer data. Acronym expansions
(DMS/IDMS/CAS/NRV/NRS/SIG) are inferred from names and ordering,
not documented; the ordering itself is direct observation.

## 2. Output scope: JPEG/movie/HDMI vs ARW

Direct observations:

- Table variants: still, still_macro (referenced, absent), movie
  2k/3k/4k/6k/8k, movie_hdmiraw (referenced, absent). Load errors
  name `PSF STILL`, `PSF STILL_MACRO`, `PSF DUAL_REC` (dual
  recording). So DCV is provisioned for stills development, movie
  at every raster, HDMI RAW output, and dual-record — i.e. every
  *developed* output, including the HDMI "RAW" feed (which is
  therefore not untouched sensor data at small apertures, if the
  hdmiraw table is actually populated on retail units; the file is
  absent from this package, so that is unverified).
- The raw-side parameter set is separate: IQC has
  `RawAdditionalRawMain` parameter jobs for exactly Cas, Clp, and
  Shd (shading) — the corrections baked into ARW — while
  `DevelopingMain` jobs cover CompRaw, Cas, Clp, Itp, Nr, Shd,
  SuperDemosaic, Yap. No Dcv/Psf job appears in either list; DCV
  parameter fetch (`job_IQC_GetDcvpParam`) is its own path tied to
  PREPAREDEV. Absence control: the same grep finds the DCV strings
  and the RawAdditional strings readily; there is simply no
  RawAdditional-Dcv entry.
- `Load_RawFile` / `Stage_DevLater` show in-camera ARW development
  exists; DCV would apply there as part of development (inference).

Verdict (inference, high confidence but not proof): **DCV applies
to developed outputs (JPEG/HEIF, movie, HDMI incl. HDMI RAW,
in-camera RAW development) and is not baked into ARW pixel data.**
This matches Sony's known split — shading compensation baked into
RAW, distortion/CA JPEG-only — with DCV on the JPEG/development
side. Strings alone cannot prove a negative about the ARW write
path.

Decisive test (user's body, no exploit): tripod, static
high-frequency target, RAW+JPEG pairs at f/5.6 vs f/11 vs f/16,
same focus/exposure-normalized. In ARW, compare (a) edge overshoot
profile and (b) noise power spectrum shape between apertures after
accounting for diffraction MTF: a baked 7×7 detail kernel leaves a
characteristic high-frequency shelf/overshoot that pure diffraction
does not. JPEGs serve as positive control (DCV signature should
appear at f/11). If ARW spectra scale as pure diffraction predicts,
ARW is clean.

## 3. Aperture gating

- Still axis has only 6 groups, inferred f/9.0–12.5 in 0.5-stop
  steps (axis-unit mapping unverified). No strings mention
  interpolation between groups, strength scaling, or ISO-dependent
  regularization; `dig_dcvp_psf_search` parameters are not visible
  from strings. Absence control: interpolation strings exist
  elsewhere in cpapp (`bicubic_alpha ... interpolate_table`), just
  none tied to DCV.
- Inference: below the axis range the search presumably returns no
  correction or the weakest kernel; above f/12.5 it presumably
  clamps to the strongest group (diffraction keeps worsening to
  f/22, so clamping under-corrects rather than disables — but this
  is unverified). Movie tables have a single group per raster: no
  aperture axis at all, so movie DCV strength is fixed per raster
  (or scaled by a runtime gain invisible in strings).
- No ISO axis exists in the format, so any noise-aware strength
  scaling would have to be a runtime gain applied to the kernel;
  no string evidence for or against.

## 4. Custom kernel loading routes

(a) **Modified BODYDATA.DAT update — blocked.** Tables live in the
nflasha15 `/usr/sabin/` tree inside the signed update package.
Update signing is RSA-3072 (`libupdatersec.so`, per hletrd
findings); repacking/flashing modified firmware is blocked without
Sony's key. Direct observation via repo record; consistent with
no verified public code execution on R6 1.02.

(b) **ODL_GetBinaryData source — internal flash only, no user
channel found.** Tables load by absolute path `/usr/sabin/...`
through ODL (the same loader used for AF dictionaries and Spica
taps). No string suggests SD-card, USB, or settings-file override
paths for sabin data. Service-mode precedent: PMCA/OpenMemories
and SENSER gated adjustment channels on XR bodies; on XR2, SENSER
v2 is RSA-4096 challenge-response with no v1 fallback (repo
finding), so the historical service route is closed without Sony
keys. Whether a factory adjustment command can write sabin files
is unverified, but it would sit behind SENSER v2 authentication.

(c) **Lens firmware / DividedInfo — no PSF transfer.** Lens→body
DividedInfo modules are BreathingCorrectionData, CamCurveData,
ColorShading2GData, EclipseData, FnoCorrectAbility,
IrisDrivabilityData, SteadyShotInfo (FINDINGS-2026-12-30.md). No
PSF/DCV/deconvolution DividedInfo exists in cpapp strings (grep
`psf`: 24 hits, all DCV-block-internal; absence control passes).
The `lens_test_5` header is a table-class label in a body-side
file, not evidence lenses supply kernels. Body-side `lensfile.bin`
(57 per-model entries) likewise has no PSF structure named.
Lens firmware updates therefore cannot inject kernels through any
channel the body firmware exposes.

(d) **CAMSET.DAT / SD settings files — no.** CAMSET carries
settings/memory-set data; no string links it or any SD file to
binary table loading. ODL paths are absolute internal paths.

(e) **Runtime RAM patch — the only viable route, gated on code
execution.** The PSF table is loaded into allocated RAM
(`DECONV PSF AllocNewWait`, `cpt_PsfAddr`) and searched per
capture; the DCV block consumes kernel records from memory. Once
XR2 code execution exists (BootROM serial loader is the candidate
path; unverified on XR2 hardware), patching the in-RAM table —
or the search result — is straightforward in principle: same
format, user kernels, field grid populated. This is a RAM-only
patch in the Arcane Lantern sense; persistent replacement still
needs signed-flash write access.

## 5. Expressiveness if kernels were loadable

Format constraints (direct observation, dcv-psf-tables.md):

- 7×7 support, int16 fixed point (scale unverified, 1024/2048
  plausible), DC-removed detail kernels (identity added by
  hardware), A/B channel types (type-A tap order scrambled,
  Bayer/hardware order, not yet unscrambled).
- Field grid 5×4 (stills) / 9×7 (movie) is format-supported but
  shipped byte-identical; a custom table could populate real
  field variation — the single most valuable degree of freedom
  for astigmatism, whose orientation flips across the field.
- Only 6 aperture groups (stills), 1 per movie raster; no focal
  length, focus distance, lens, or ISO axis. A custom table is
  therefore per-body-state, not per-lens-state: kernels would be
  wrong whenever lens/zoom/focus changes unless the RAM patch
  also hooks the search to swap tables by lens state (possible
  with code execution, beyond table replacement alone).
- 7×7 support caps correction radius at 3 px: enough for
  diffraction-scale and mild aberration deconvolution at f/2-class
  blur circles of a few pixels, not for large defocus/coma tails.
  Post-demosaic Y/C domain means no Bayer-domain recovery and
  chroma kernels share the same small support. Fixed-point int16
  with DC removal is adequate precision for detail kernels.
- Net: expressible = field-varying, aperture-indexed, isotropic-
  or-anisotropic detail deconvolution of mild blur, applied to
  developed outputs only. Not expressible = per-copy/per-lens/
  per-focus PSF inversion baked into ARW, large-support Wiener
  deconvolution, or noise-adaptive regularization (unless runtime
  gain exists). For the user's deconvolution ambitions this is a
  JPEG/movie finishing stage, not a raw-data instrument; the
  ARW-side work still belongs in post, with DCV's value being
  (i) Sony's reference strength, (ii) a ready hardware slot if
  XR2 opens.

## Limitations

Strings/RTTI only; no disassembly of `dig_dcvp_psf_search`,
`Stage_PrepareDeconv`, or the ARW write path. Acronym expansions
inferred. Axis units, fixed-point scale, type-A tap order,
clamp/interpolate behavior, ISO gain, and hdmiraw/still_macro
table contents unverified. ARW verdict is high-confidence
inference, not proof; decisive test specified in §2.

## Next checks

- Disassemble `dig_dcvp_psf_search` callers: search key (aperture?
  lens? macro flag?), clamp/interpolate, runtime gain.
- Controlled f/5.6 vs f/11 vs f/16 RAW+JPEG test for ARW scope.
- Check whether still_macro/hdmiraw tables exist on retail units
  (absent from update package; may be generated or in another
  partition).

## Stage-enable trace (2026-12-30, follow-up)

Question: does capture sequencing / a hardware stage gate disable
DCV below f/9, despite no aperture gating in `GetDcvpParam` and
clamp behaviour in `dig_dcvp_psf_search` (dcv-psf-tables.md)?

Method: capstone Thumb-2 disassembly of cpapp-b.bin (base
0x0ae00000), movw/movt string-xref scan, BL-caller scan.

Direct observations:

- PREPAREDEV sequence state machines at fileoff 0x17e104
  (`..._PREPARE_DCV_MBL_LSS_SPC`), 0x17e1dc (`..._PREPARE_DCV_MBL`),
  0x17e274 (`..._PREPARE_DCV`), 0x17e32c (`..._PREPARE_ADJ_YC_L_BAL`)
  switch on a state byte `[obj+0x27]` and log START/END; no
  aperture/ISO comparison in these dispatchers. No BL callers and
  no absolute function pointers found — sequence selection is
  table/ID-registered (inference), so which sequence a given
  capture runs was not traced to a condition.
- `Stage_PrepareDeconv` is at 0x95d1dc. Its only early-exit guard
  (0x95d218) calls thunk 0x976a82 → 0x6d4584; on return 0 the stage
  returns success immediately (DCV skipped). The same guard is
  called at 0x96055a in pipeline/SGC configuration code, gating a
  config bit there too — one shared enable predicate.
- Guard 0x6d4584 returns the AND of exactly three byte conditions:
  (a) capture-context byte `[ctx+0x3eee] != 1`;
  (b) global byte `0xc63d064 != 0`;
  (c) capability byte `0xc629b84+0x20` bit0 set (same capability
  word whose bit1 selects still_macro table, bit2 overrides
  aperture axis). No aperture value, ISO, focal length, or focus
  input is read. `ctx+0x3eee` sits in a copied settings-byte block
  (0x3e98–0x3fxx, copy code at 0xabba80+) — a mode/format-class
  byte (inference; exact semantics unverified, value 1 plausibly
  a no-develop/RAW-only mode).
- Sibling predicate 0x6d4634 (macro-table selection) likewise
  reads only capability bit1 + context/global mode bytes.
- `writeCamDcvSgcTable` code (0x47c93a+) branches on CAM index
  (0/1/2) only.

Verdict: **no aperture (or ISO) stage gate exists in the traced
software path.** DCV enable is a mode/capability predicate:
context mode byte != 1, a global enable byte, and capability
bit0. When enabled, `Stage_PrepareDeconv` runs unconditionally
and the clamped end kernel applies below f/9 / above f/12.5 at
full strength, per the search trace. Remaining unverified:
exact semantics of `ctx+0x3eee == 1` and global `0xc63d064`
(which capture modes set them), PREPAREDEV sequence choice
condition, and any purely hardware-side enable inside the DCV
block not represented in cpapp-b (no evidence for one; the SGC
config path uses the same software predicate).

Limitations: sequence-selection registration not traced;
mode-byte semantics inferred from position, not named. Nothing
in clones/contrib modified.
