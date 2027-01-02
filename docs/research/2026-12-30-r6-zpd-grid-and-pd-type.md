# R6 ZPD defocus grid sizing and DualPD vs MetalPD (fw 1.02)

Date: 2026-12-30. Static analysis only; no camera was operated.

## Question

What are the dimensions and per-zone record of the ZPD defocus grid in
cpapp-b, how does it relate to the Focus Map grid and the marketed AF
point count, which phase-detection type (DualPD / 2PD vs MetalPD) is
active for the IMX01D sensor, and what is subcpu2's role in the ZPD
pipeline?

## Inputs

- `cpapp-b.bin`, 19,746,528 B, sha256
  `f1dc9fc587584dd8c0785dddfab80941508ac992beb034465dfad86a19bd1ef0`,
  Thumb-2, load base `0x0ae00000` (verified in prior DCV work).
- `subcpu2.bin`, 510,108 B, sha256
  `acf7c6f6b8ffc537a7a549b282a19c3d2df856bf3c7148a8eb2acdd5c5bbe307`.
- `psd_2pd.bin`, 512 B, sha256
  `1b4dd7eebe0d21925a3fe164110cad5c247eff5026ec1b8d80e07ac85ed2cad8`,
  from `0800_appli/setting/`.
- Prior records: `FINDINGS-2026-12-30.md`, `sensor-mode-struct.md`
  (106 slots), `entry-table.md`, `dcv-psf-tables.md` (addressing method).
- Sony published specification (external): 759 phase-detection points,
  ~94% coverage, up to 60 AF/AE calculations per second.

## Method

String/RTTI survey of cpapp-b; movw/movt string-xref scan (encoding
validated against the known DCV function at fileoff `0x6d468c`);
Capstone Thumb-2 disassembly of the `CalcZpdData` BlurCircle function
(~`0x627e00`–`0x628180`) and the `SetSyncZAFDrive` logging site
(~`0x942b80`–`0x942d40`); vtable/RTTI inspection for the two sequencer
classes; byte-level parse of `psd_2pd.bin` and `subcpu2.bin` header.

## Observations

### Defocus grid is 33 wide; 33 x 23 = 759 (direct + inference)

- Direct observation: in the BlurCircle/defocus scan loop, the
  defocus and score row pointers advance by `0x42` = 66 bytes per row
  (`adds r4, #0x42` / `adds r3, #0x42` at `0x628040`), and the
  validity row pointer advances by `0x21` = 33 bytes
  (`adds r5, #0x21` at `0x62803c`; same strides at `0x627eac`).
  Defocus and score are therefore int16/uint16 arrays with a
  **33-element row stride**; validity is a uint8 array, also 33 wide.
- Direct observation: Sony's published AF point count for this body
  is 759. 759 = 33 x 23 exactly.
- Inference (strong): the ZPD defocus grid is **33 x 23 zones**, i.e.
  one defocus record per marketed phase-detection point. Row count 23
  is not read from a literal in the traced code (loop bounds come from
  a parameter struct: x/y start/end fields at +0x28..+0x34), so the
  height rests on the stride x spec factorization.
- Direct observation: sub-rectangle scans exist — the loop takes
  start/end bounds, and `DefocusInfoTranslator` has
  `getMinDefocusAbsForSingleRect` / `...ForMultiRect`,
  `isWholeMarioDetect`, and an assert against
  `LC::MAX_ZPD_AREA_COUNT` with a `zpd_area_num` variable. So
  consumers can scan the whole grid ("Mario" whole-area detect) or
  selected rectangles; `MAX_ZPD_AREA_COUNT` is a compile-time cap
  whose value was not recovered (assert sites at `0x4dc696`,
  `0x4ffbdc` are logging paths, constant not adjacent).

### Per-zone record (direct observation)

Three parallel arrays, not an interleaved struct:

- `defocus[]`: int16, signed. Sign extracted via `asr #15` idiom;
  magnitude via abs. A sentinel comparison (`cmp r5, r2; beq skip`)
  marks invalid entries in-band as well.
- `valid_df[]`: uint8 per zone; zero skips the zone. A separate
  output byte array is set to `0xff` for zones passing validity +
  defocus-present checks.
- `score_table[]`: uint16 per zone (phase-correlation score;
  `phsScore1fDiff[R/G/B]` strings exist elsewhere in cpapp-b).
- Alignment assert string: defocus/valid_df/score_table base pointers
  must be 32-byte aligned (`& 0x1F` check) — DMA/cache-line friendly
  layout, consistent with hardware (ZPD core) production.
- `BlurCircle[]`: uint16 array at a fixed global offset
  (`+0x2f7a` from a state block), one entry per *valid* zone
  (compacted, count stored back to state). Computed as
  `|defocus| * 100 / A / B` with two uint16 divisors from state
  (pupil/f-number-class quantities; `GetPupilInfo` exists in the
  subsystem), each division skipped if its divisor is zero, result
  capped at `0xffff`. Invalid BlurCircle entries log
  `CalcZpdData Invalid BlurCircle[%d]` (xref `0x628090`) and fall
  back to a default path. BlurCircle is therefore a derived
  quantity from defocus, not an independent measurement.
- The same function tracks min/max |defocus| over the scan and
  stores summary fields (valid count, min/max, indices) into the
  state block — a per-frame defocus summary for AF control.

### Focus Map grid vs AF grid (inference / unverified)

- Direct observation: cpapp RTTI `modelInfo<FocusMapInfo, 30, 32, int>`
  and `cpActFocusMap` / `cpActFocusMapWidgetService` classes; appFw
  has `notify_focus_map` and a `view_mp_focus_map` view. The 30/32
  template parameters are candidates for a display-grid dimension or
  buffer geometry, but their meaning was not verified.
- Inference: Focus Map is a display resampling of the 33x23 defocus
  grid (or of a denser internal result), not a separate measurement.
  No string or code evidence of a second, finer defocus grid was
  found. Unverified: exact Focus Map cell count and interpolation.

### Update rate (external + inference)

- External: Sony specifies up to 60 AF/AE calculations per second.
- Inference: the ZPD result is refreshed per AF calculation cycle in
  live view / AF-C (the `updateZpdResultInfoCommon` log carries
  image_id and shutter-cycle type, and results are double-buffered
  by image_id: normal vs ZAF). No literal Hz constant was recovered
  from the traced code. Unverified: whether every 60 Hz cycle gets a
  fresh sensor PD readout vs reuse during bursts.

### DualPD vs MetalPD: both compiled; 2PD evidence is live (inference)

- Direct observation: both classes are fully linked with vtables and
  RTTI — `Camera::ZPD::Control::SyncSequencerDualPd` (RTTI ref
  `0xdc0280`) and `SyncSequencerMetal` (RTTI ref `0xdc02cc`) — each
  with a parallel family of ZPDCore register setters
  (`ZpdMpr*DualPdSetter` / `ZpdMpr*MetalSetter`, EbcSram, Adrc,
  Result, ModeSync, VSyncClt/Scc, LocalPlace). This is shared
  multi-model code; presence alone proves nothing about IMX01D.
- Direct observation: only one sensor driver family is present in
  RTTI (`ImagerDrvParam_IMX01D`, `C_ImagerCtrl_IMX01D`,
  `CaptureSequence_Emount_IMX01DE`, `ModeInfoIMX01D`); no IMX910 /
  IMX451 strings. The package is single-sensor, so whichever path is
  dead is dead weight carried from the shared codebase.
- Direct observation: `SetSyncZAFDrive` logs both parameter sets in
  one line — `Metal:add=%u,thin=%u/%u, 2PD:outtype=%u,thin=%u/%u,add=%u`
  (xref `0x942ce0`) — and a companion log prints the 2PD frame
  geometry (`2PD_frame=(%u,%u)(%u,%u,%u,%u)(%u,%u,%u,%u`). The drive
  struct carries both Metal and 2PD fields populated from the same
  config object; the log site does not reveal which add/thin values
  are nonzero at runtime.
- Direct observation: ZAF (the AF readout path) hard-requires 2PD:
  `ZAF: not available && 2PD available is NG` (xref `0x941b1e`),
  `LC::SetSyncZAFReadDualPd`, `setZafExposureDualpd`,
  `SetRead_DualPD`, `SetExposure_DualPD`, `DUALPD_EMBEDDED` readout
  type, `ZpdPre::getDualpdCrop/setDualpdAdd`, dual-PD defect
  correction (`DualPdDefectCorrection_main`, `DualPdSA_Execute`).
  No `SetSyncZAFReadMetal` counterpart string exists.
- Direct observation: `psd_2pd.bin` ships in the settings partition.
  It is 512 B, almost entirely zero (10 nonzero bytes): header words
  include `0x4444`, `0x0090`, 352, 512, a `1` at +0x14, and three
  bytes at +0x8c (`45 2f 91`). It reads as a mostly-empty/default
  2PD adjustment (PSD) table — present and sized, but carrying no
  per-unit calibration payload in the update package (per-unit data
  presumably lives in body flash, written at factory/service).
  `convert2pdAdjCmdToZphAdjCmd` and mass-data PSD transfer strings
  (`cam_main_p2s_trans_mass_psd_data`) show an adjustment-command
  path for 2PD data.
- Direct observation: sensor-mode entries 44-57 include small
  AF-window readouts (3328x1108, 2176x724, 3328x738, 2176x482,
  3264x2176, 2048x1364) with class `0x228=12/13`, consistent with
  dedicated PD/AF readout modes; no PD-type flag was identified in
  the struct (prior record).
- Inference (moderate-strong): **IMX01D is a DualPD (2PD) sensor and
  the DualPd sequencer is the live path**; MetalPD code is shared
  legacy for other models. Grounds: ZAF requires 2PD availability,
  2PD adjustment file ships, dual-PD defect correction and embedded
  readout paths are wired to the only sensor driver present, and no
  Metal-specific readout/exposure entry points exist. Not proven:
  constructor selection was not traced (vtable references are via
  movw/movt in code not yet located), and a runtime log from a
  physical body (`SetSyncZAFDrive` line) would settle it directly —
  Metal add/thin should read zero if 2PD is live.

### subcpu2 role (direct + inference)

- Direct observation: `subcpu2.bin` is a raw ARM32 image (exception
  vector table at offset 0: `b` + `ldr pc, [pc, #0xa4]` stubs),
  510,108 B, entropy 3.77 bits/byte, essentially no strings — a
  stripped RTOS image for a secondary core. cpapp strings identify
  it as `SubCPU(CA7_2 Core1)` (Cortex-A7 cluster, core 1), booted via
  `src/subcpu2_boot.cpp` / `SubCPU2_Init`, communicating through
  shared SRAM (`ZpdCpuSramGetter/Setter`, `Sram S1 Size` check),
  DMA, and interrupts (`LIF_SUBCPU_INT`, `TC_SUBCPU_INT`), with a
  debug-log escape area (`GetSubCpuEscapeArea`,
  `SubCPUDebugLogMain`).
- Direct observation: cpapp-side ZPD sequencing that talks to it is
  named "Mario": `ZpdMarioSeqExecuteError`, `ZpdMarioSeqInvokeError`,
  `ZpdMarioSequenceData::SetRecognitionData`,
  `CheckZpdMarioSeqExecuteError`. Whole-area defocus detect is
  "Mario detect" in DefocusInfoTranslator.
- Inference: subcpu2 runs the real-time ZPD sequence control (and
  IBIS, per prior findings) offloaded from the main CP cores:
  cpapp configures parameters and consumes results via shared SRAM,
  subcpu2 executes the per-cycle sequencer (readout timing, result
  collection) at AF-cycle rate. The defocus/valid/score arrays'
  32-byte alignment and image_id double-buffering fit this
  producer/consumer split. Unverified: exact division (whether
  phase-correlation itself is hardware ZPD-core, subcpu2 software,
  or both).

## Limitations

- Grid height 23 is inferred from 33-wide stride x 759 spec points,
  not from a recovered literal; `MAX_ZPD_AREA_COUNT` value unknown.
- DualPD-live verdict is inference from wiring, not a traced
  constructor branch or a runtime log.
- Focus Map 30/32 template parameters uninterpreted.
- BlurCircle divisors identified only as state uint16s; pupil vs
  f-number assignment unverified.
- No physical-body logs, EXIF, or MakerNote (Mario debug data)
  samples were available; several verdicts are one log line away
  from direct proof.

## Next checks

1. Trace SyncSequencer constructor selection (find movw/movt refs to
   vtables at fileoff ~`0xdc027c` / `0xdc02c8`) for the model/sensor
   branch.
2. Recover `MAX_ZPD_AREA_COUNT` and the parameter-struct defaults
   (x/y bounds) to confirm 33x23 from code alone.
3. Interpret `FocusMapInfo<30,32>` and the Focus Map resampling.
4. MakerNote Mario debug data in a retail ARW: check for embedded
   defocus grid / area count.
5. Runtime `SetSyncZAFDrive` log capture if a debug channel opens.
