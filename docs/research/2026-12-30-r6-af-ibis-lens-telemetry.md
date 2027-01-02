# A7R VI 1.02 AF, IBIS, and lens telemetry structures

Date: 2026-12-30

## Question

What blur/defocus, sensor-shift/gyro, and lens-calibration data does the
A7R VI firmware compute or receive internally, beyond what is written to
ARW files? This record is static analysis only; no camera was written to
or rebooted.

## Inputs

| Input | Size | SHA-256 |
| --- | ---: | --- |
| `BODYDATA.DAT` (ILCE-7RM6 1.02, official download) | 338,327,032 B | `831fa09a2839840cd0066fec2cc7ad68c0bb574ecd28ecd4305a64690eb454e9` |

The hash matches `data/firmware-manifest.json`. Extraction used
`DavidBuchanan314/fwtool.py` branch `a7iv` (`CXD90201_k0` crypter).
Binaries inspected by string/RTTI mining: `cpapp-b.bin` (19,746,528 B),
`appFw.so`, `av-cam.bin`, `subcpu2.bin` (510,108 B, ARM32, essentially no
strings), `lensfile.bin` (262,592 B).

## Observations (direct observation)

### Defocus / PDAF (cpapp-b.bin)

- ZPD subsystem computes signed defocus with validity and score:
  `DefocusValueNotify`, `defocus` / `valid_df` / `score_table` arrays,
  `DefocusInfoBuffer` / `DefocusInfoGenerator` / `DefocusInfoConverter`
  RTTI, `CalcZpdData` with a `BlurCircle[]` quantity, `GetPupilInfo`,
  A/B eye-pattern offsets, and defect-position correction
  (`ZpdDcSetter`).
- Both `SyncSequencerDualPd` and `SyncSequencerMetal` are present, with
  DualPD embedded-readout paths (`SetRead_DualPD`, `DUALPD_EMBEDDED`).
  Imager driver RTTI is `IMX01D`. Which PD type the sensor physically
  implements is not established by strings; the code may be shared
  across models (inference).
- Absence control: the same search finds defocus/BlurCircle readily;
  `astig` has zero hits in `cpapp-b.bin` and `appFw.so`, and no
  horizontal/vertical phase split was found (`H_phase` is genlock).
  No astigmatism-specific quantity is named in the firmware.

### IBIS / gyro state (cpapp-b.bin)

- Embedded IBIS telemetry CSV headers name, per axis: `KDGyro_AD`,
  `KTGyro_AD`, `Hall_AD`, `FIT_OUT`, `FusionOUT`, `GyroPOS`,
  `HallPIDOUT`, `GyroPIDOUT`, `AllPIDOUT`, `PWMOUT`, plus pitch/yaw
  target-calculation data and still/pan-tilt flags.
- `ACTSENS_R_I` log format carries raw gyro x/y/z and accel x/y/z.
- Lens gyro sharing exists: `LC->LENS GyroStart` / `GyroStop` with
  callbacks, so an OSS lens gyro feeds the body.

### Lens-reported data (DividedInfo transfers)

`Mount_DividedInfo_*` modules in `cpapp-b.bin` receive two-part data
blocks from the lens at mount:

- `BreathingCorrectionData` (also `CacheFlashBreathingCorrectionData`)
- `CamCurveData` (`Mount_FcZm_CamCurveData.cpp`, `fc_pitch`,
  `[OVERINF]` / `[OVERMOD]` error states)
- `ColorShading2GData`
- `EclipseData`
- `FnoCorrectAbility` / `FnoCorrectAbilityInfo`
- `IrisDrivabilityData`
- `SteadyShotInfo`

Plus `lens_distortion_data` / `lens_shading_data` parameters.
Body-side `lensfile.bin` holds 57 entries keyed by `VXxxxx` lens model
codes (`fixed_lensfile`), a per-model body database.

### Focus state

Firmware fields include `ActualFocalLength`, `FocusPosition`,
`FocusDistanceFromImagePlane`, `FocusRingPosition`, `ZoomRingPosition`,
and `normalizedFocusPosition_0/1/2` — finer than the exported EXIF
`FocusPosition2` byte.

## Conclusions

- Signed per-zone defocus with confidence, a blur-circle quantity,
  full IBIS pose/control state, and eight lens-supplied data tables
  exist internally on 1.02 (direct observation of the structures;
  runtime values unverified).
- Whether lens-supplied tables are per-copy factory-measured or
  per-model design values cannot be determined from body firmware
  (unverified). A two-copy comparison of ARW correction tables at
  identical zoom/focus/aperture would decide the ARW subset.
- No astigmatism/PSF/decentering data structure is named anywhere in
  the inspected binaries (direct observation, bounded by string
  mining).

## Limitations

String/RTTI mining only; no disassembly of the relevant functions, no
runtime observation, no camera I/O. Presence of a structure does not
establish that the R6 exercises it (DualPD vs MetalPD especially).

## Next checks

- Disassemble ZPD result layout to size the defocus grid.
- Determine which PD sequencer the IMX01D driver selects.
- Two-copy ARW table comparison for per-copy vs per-model tables.
