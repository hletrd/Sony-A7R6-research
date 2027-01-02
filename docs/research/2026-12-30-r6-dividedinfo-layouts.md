# DividedInfo block layouts (A7R VI fw 1.02, cpapp-b)

Question: binary layouts of the lens→body DividedInfo blocks
(CamCurveData, BreathingCorrectionData, EclipseData, ColorShading2GData,
FnoCorrectAbility, IrisDrivabilityData, SteadyShotInfo): sizes, record
structure, axis dimensions, data types/scales, caching.

Inputs: `cpapp-b.bin` (19,746,528 B, sha256 `f1dc9fc5…1ef0`), Thumb-2,
load base `0x0ae00000` (verified in prior DCV work; re-verified here by
movw/movt string references resolving to exact string starts).
Method: RTTI typeinfo → vtable recovery, disassembly (capstone) of
Callback_1st/2nd, constructors, dispatch, and consumer/storage code.
All offsets below are file offsets unless stated.

## Transport layer (all blocks) — Direct observation

- Classes `Camera::Lens::DividedInfo{SteadyShotInfo,
  BreathingCorrectionData, CamcurveData, ColorShading2GData,
  EclipseCom, FnoCorrectAbility, IrisDrivabilityData}`; vtables at
  `0xcfd748…0xcfd850`, 6 virtuals each: `[0]` common stub, `[1]` init/
  state, `[2]` Callback_1st, `[3]` Callback_2nd, `[4]`/`[5]` 1st/2nd
  buffer-pool free-list pop. Static objects at `0x11a3fe8…0x11a40cc`.
- Dispatch table at `0x11a40ec`, 18 entries (`0x11a4134` = 0x12),
  indexed by data-type ID: 0–7 Eclipse (default/fallback), 8 SteadyShot,
  **9 Camcurve, 11 IrisDrivability, 12 FnoCorrect, 13 Breathing,
  14 IrisDrivability, 15 SteadyShot, 16 Camcurve, 17 ColorShading2G**.
  Type IDs confirmed in constructors (`bl 0x8b7aea` capability check
  with the ID: Camcurve 9, Iris 11, Fno 12, Breathing 13,
  ColorShading 17). IDs 8/15 (SteadyShot) and 10 (Eclipse) take a
  separate path in `MakeDividedInfoCmd` (`0x8b77b6`): mask
  `0x30007e01` selects the generic two-part path; 8/15 are special.
- Two-part transfer: command **0x3a** = 1st (header), **0x3b** = 2nd
  (payload), checked identically in every Callback_1st/2nd
  (`cmp r1,#0x3a/#0x3b` on packet byte `+0x10`).
- Packet header (Callback_1st, e.g. Camcurve `0x8b829a`): byte `+0xc`
  status (nonzero = error), byte `+0x10` command ID, byte `+0x11`
  must be 0, **u32 data size at `+0x12`** (two u16 halves), **u16 at
  `+0x16`** stored to object `+0xc` (packet/segment count, Inference).
  Data size is checked against object `+0x14` max
  (`datasize is over [%d] < [%d]`), then a 2nd-part request is issued
  (`bl 0x69104c`, args 5 / 0x38 for Camcurve).
- Callback_2nd validates size equality with the 1st-part declaration
  (`receive[%d] request[%d]`) and hands the payload buffer to the
  storage class; no per-field parsing in the callback itself.
- Object layout (generic): `+0` vtable, `+4` data size, `+8` u16
  received flag/count, `+0xc` u16 at `+0x16` from header, `+0x10`
  payload buffer ptr (Fno/Iris), `+0x14` max size (Fno) or second
  field, `+0x1c` state enum (0 init, 1 ready, 2/3/4/5 error/standby
  variants per class). Eclipse object is larger: state at `+0x28`,
  buffer/size at `+0x10/+0x14` of a sub-object (`0x8b9300`).

## CamCurveData (type 9) — layout: medium-high confidence

Consumer/storage object at VA `0xbf35c00` (shared with breathing cache,
see below), parser `0x86d78a`, lookup `0x86dcec`, inverse lookup
`0x86e100`, fc_pitch use `0x86dedc`.

- Payload header (Direct): u16 `@0`, u8 `@2`, u16 `@4`, u16 `@6`,
  u16 `@8`, u16 `@0xa`, u16 `@0xc`; then table A at `+0xe`, table B at
  `+0x110`. Header u16 `@0xa` is **fc_pitch** (null-check string
  `fc_pitch is null. Mount_FcZm_CamCurveData.cpp` at `0x86df20` when
  `@0xa`==0; used as multiplicative scale `result = grid_value *
  fc_pitch >> 16` at `0x86dfd6`, and in 64-bit form at `0x86df00`).
  Inference: fc_pitch = encoder counts per unit focus travel, Q16-ish
  scaling unverified.
- Table A (`+0xe`, size `0x102` = 258 B): 129 u16 entries (Direct:
  `0x110-0xe`, and the row-count loop bound 0x81 in the breathing
  parser sharing this layout). Table B (`+0x110`): 129×15 u16 grid
  (Direct: memcpy size `0xf1e` = 3870 B at `0x86d70a`; row stride
  0x1e, 15 columns, 129 rows; per-row nonzero-count scan).
  Total payload ≈ `0x110 + 0xf1e` = 4142 B (Inference: exact declared
  size is lens-supplied; max-size constant not located).
- Lookup (`0x86dcec`, Direct): two axis arrays of **u32** values with
  counts in the first two words, binary search on each axis, then
  **bilinear interpolation over a u16 grid** with Q7 fractional
  weights (`lsr #7`, `and #0x7f`). One axis is indexed by a value
  pre-scaled `>>7` (`0x86dd6a`), the other raw. Inference: axes are
  zoom position (zm) and subject-distance/focus reference; grid values
  are focus position (fc) in encoder units, scaled by fc_pitch on
  output. Axis identity assignment is Inference from the patent model
  (US2020/0174342), not from strings.
- Extrapolation (Direct): out-of-range on the distance axis takes
  OVERINF / OVERMOD branches (`0x86e242`, `0x86e2c8`) that linearly
  extrapolate from the two end grid points and clamp the result to
  `0xfffe`; in-range is bilinear. So beyond-infinity and
  beyond-minimum-focus behavior is computed, not tabled.
- Confidence: header fields, table sizes/strides, u16 grid + u32 axes,
  bilinear+extrapolation — Direct. Which header u16s are axis counts
  vs version/flags, and zm/fc axis assignment — Inference/Unverified.

## BreathingCorrectionData (type 13) — layout: medium confidence

- Same storage object and parser shape as CamCurve (`0x86d78a` is the
  breathing access-data parser; string
  `BreathingCorrectionDataAccessDataComStrage.cpp` at `0x86d7fc`).
  **The two blocks share the 129×15 u16 grid + 129-entry u16 table +
  14-byte header layout** (Direct). Inference: breathing table values
  are AOV/crop correction factors over (focus × zoom) with 129 focus
  steps × 15 zoom steps; the 129-entry table is the per-focus-step
  axis or a 1-D fallback. Representation (crop ratio vs focal-length
  ratio, fixed-point scale) is Unverified — no scale constant isolated
  in the time box.
- Caching (Direct): `CacheFlashBreathingCorrectionData` (`0x86da1e`)
  is a flash-cache lookup keyed by lens identity: 5 cache slots
  (stride 0x30 at VA `0xbaf51d4`, searched over 0x31 entries in the
  alternate path), identity match compares 9 header bytes against the
  attached-lens record (bytes `+0x54…+0x5b`, `+0x67/+0x68` of the lens
  global at `0xc757920`; `0x86db52`). Cached record size `0x2770`
  (10096 B) with trailing checksum byte (`0x86dbf2`) and a second
  checksum/validation pass (`0x86dc00` area, per-byte fields `@2..@6`).
  Special-case: lens IDs `0x8135–0x8137` / `0x803d` get a flag byte
  `0x53` at record `+0x20` (Direct; meaning Unverified).
  So breathing data persists in body flash per lens model/identity and
  is re-used without re-transfer when identity matches.
- Confidence: grid geometry + cache structure Direct; value semantics
  and scale Unverified.

## EclipseData (type 10, fallback 0–7) — layout: low-medium confidence

- Callback pair identical in shape (`0x8b931e`/`0x8b952c`, cmd
  0x3a/0x3b, same header). Object state at `+0x28` (larger derived
  object); a setter (`0x8b9300`) stores buffer ptr `+0x10`, size
  `+0x14`, state=2 into a sub-object reached via `0x8b7b50`.
- No consumer-side field parsing located in the time box; pupil
  geometry fields (center offset, radius, field dependence) remain
  Unverified. Eclipse is also the dispatch fallback for unknown type
  IDs 0–7, suggesting it is the oldest/default block.
- Confidence: transport Direct; payload layout Unverified.

## ColorShading2GData (type 17) — layout: low-medium confidence

- Callback pair `0x8b899a`/`0x8b8b84`; uniquely, Callback_1st/2nd also
  validate a payload header (`pReceiveCbData_header is error` strings,
  absent in other classes) — Direct: this block carries an inner
  header the others don't, or validates it more strictly.
- Constructor (`0x8b895c`) registers a global (`0xc757cc8`) via
  `bl 0x8b14c6`; the v[1] function (`0x8b9014`, 778 B) is the
  NotifyLensAttach/unsupported-number handler, reading payload bytes
  at offsets up to `+0x15a` (346) — payload is at least ~350 B and
  byte-oriented in the attach path (Direct). Grid dimensions/channel
  layout Unverified in the time box.
- Confidence: inner-header existence + minimum size Direct; shading
  grid geometry Unverified.

## FnoCorrectAbility (type 12) — layout: medium confidence

- Max payload **0x590 = 1424 B** (Direct: constructor `0x8b9a04`
  stores `0x590` to object `+0x14`, buffer ptr to `+0x10`).
- RTTI template names leak the in-memory array type (Direct):
  `alloc_array<array<short,1>,2,12>`, nested inside
  `array<alloc_array<…>,3,9>`-shaped instantiations
  (`N6Camera4Lens17FnoCorrectAbility…`). Reading: short (i16) values,
  dimensions involving 2, 12, 3, 9 — Inference: correction table over
  aperture steps (12) × zoom/focus groups (3×9?) × 2 (e.g. T-stop
  numerator/denominator or ±). Exact axis assignment Unverified.
  1424 B max is consistent with a few hundred i16 values plus header.
- Confidence: max size + i16 element + dimension constants Direct;
  axis semantics Inference.

## IrisDrivabilityData (types 11/14) — layout: medium confidence

- Buffer **0x2000 B**, max payload `0x1ffc` (Direct: allocator
  `0x8a8534`, string `IrisDrivabilityData_MemoryAlloc`; getter
  `0x8a865a` returns size `0x1ffc`, payload at buffer+4).
- Payload header (Direct): byte `@0` valid flag (must be 1), u16 `@2`
  size/count; payload follows at `+4`. Manager object at `0xc4376d8`
  mirrors flag/size at `+0x12/+0x10`.
- Two type IDs (11 and 14) dispatch to the same class — Inference:
  two iris-data variants (e.g. still/movie or drive-mode) sharing the
  parser. Record structure inside the payload Unverified in time box.
- Confidence: buffer/header Direct; records Unverified.

## SteadyShotInfo (types 8/15) — effectively stubbed

- Vtable virtuals are 2–4 byte stubs (`bx lr` / return-constant)
  except v[3] (66 B, state setter). Two static objects (types 8 and
  15) take the special MakeDividedInfoCmd path, not the generic
  two-part path. Direct: on this body/firmware, SteadyShotInfo
  DividedInfo transfer is present in dispatch but its callbacks do
  nothing — Inference: OSS data arrives via another channel (lens
  status loop / gyro callbacks) or the block is legacy. No payload
  layout to recover from cpapp-b.
- Confidence: stubbed callbacks Direct; reason Inference.

## Limitations / next checks

- Max-size constants located only for FnoCorrect (0x590) and
  IrisDrivability (0x1ffc); CamCurve/Breathing payload size inferred
  from table geometry (~4142 B), Eclipse/ColorShading unknown.
- Axis semantics (which axis is zoom vs focus/distance; breathing
  value scale; eclipse geometry; color-shading grid) need consumer
  traces beyond the time box or a captured transfer from a real lens.
- Per-copy vs per-model: nothing here settles it; the breathing flash
  cache keys on lens identity bytes, which is consistent with either.
- Next: trace breathing value consumption in the crop/scale path for
  scale; find Eclipse/ColorShading consumers via the storage globals;
  confirm CamCurve header u16 roles from the axis-count words.
