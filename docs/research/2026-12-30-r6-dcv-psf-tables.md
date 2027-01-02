# A7R VI 1.02 DCV deconvolution PSF tables

Date: 2026-12-30

## Question

What do the shipped `dcv_psf_table_*.bin` deconvolution tables contain:
format, indexing axes (aperture / focal length / focus / field / lens /
channel), and whether the kernels are generic diffraction models or
lens-specific PSFs encoding astigmatism/asymmetry?

## Inputs

| File | Size | SHA-256 (first 16) |
| --- | ---: | --- |
| `dcv_psf_table_still.bin` | 63,608 B | `77e7f1c7750b8de0` |
| `dcv_psf_table_movie_2k.bin` | 33,408 B | `587256e310cb8d96` |
| `dcv_psf_table_movie_3k.bin` | 33,408 B | `d1b611c028e053bf` |
| `dcv_psf_table_movie_4k.bin` | 33,408 B | `9a65241302a37b51` |
| `dcv_psf_table_movie_6k.bin` | 33,408 B | `7639a07e28d09d51` |
| `dcv_psf_table_movie_8k.bin` | 33,408 B | `0fb6d4e61bc3d18e` |

From the extracted official 1.02 package (see FINDINGS-2026-12-30.md).
`cpapp-b.bin` also references `dcv_psf_table_still_macro.bin` and
`dcv_psf_table_movie_hdmiraw.bin`, which are **not present** in the
extracted tree (direct observation; absence control: the six files
above are found by the same glob).

## Format (direct observation)

- Header: three 16-byte ASCII fields — `imager_test`, `lens_test_5`,
  and a date/version string (`20190411_2017051` still,
  `20190403_2017051` movie) — then u32 file size, u32 zero.
  The `*_test` names indicate generic placeholder calibration, not
  per-lens measured data (inference, strongly supported below).
- Then seven u16 pairs: still `(5,0) (5,5) (5,4) (21,13) (7,11)
  (11,13) (7,7)`; movie `(5,1) (4,4) (9,7) (21,13) (7,11) (11,13)
  (7,7)`.
- Then u32 block sizes ×3 (still 1760, movie 5544 — int16 counts),
  u32 counts `1, N, 1, 0` (N=6 still, 1 movie), an axis-value array
  (still only, see below), zero padding, block offset table, and
  header-size repeats. Header totals 248 B (still) / 144 B (movie).
- Body: records of **88 int16 = 176 B**. Still: 360 records =
  6 groups × 3 blocks × 20 records. Movie: 189 = 1 × 3 × 63.
  The 20 = 5×4 and 63 = 9×7 match header pairs `(5,4)` / `(9,7)`:
  a field-position grid (inference).
- Each record is one kernel: **7×7 taps in an 11-wide stride**
  (rows 0–6, last row padding). Two kernel types alternate by block:
  type B is a clean symmetric 7×7 at columns 2–8, peak at record
  index 38; type A peaks at index 42 with tap order scrambled
  relative to a plain raster (hardware/Bayer-phase order, inference;
  value multiplicities are symmetric). Blocks per group are A,B,B —
  consistent with one luma-like and two chroma-like channels
  (inference).
- **Every record within a block is byte-identical.** Still has only
  12 unique records (6 groups × A/B), movie only 2. The field grid
  therefore carries **no field variation** in the shipped tables.
- Kernel sums are ≈0 (range −50…+21 against peaks 1304–4077):
  these are DC-removed deconvolution/detail kernels, not PSFs
  themselves; identity must be added by hardware. Fixed-point scale
  is not stated in the file (1024 or 2048 both plausible; unverified).

## Indexing axes

- **Group axis (still, 6 values):** header axis array
  `4608, 5369, 5632, 5867, 6144, 6379`. Units unknown. As f-number×512
  these read 9.0, 10.5, 11.0, 11.5, 12.0, 12.5 — plausible aperture
  steps in the diffraction-limited regime where correction matters,
  but the mapping is **unverified**. Kernel strength (type-B second
  moment magnitude) mostly increases along the axis
  (−1446, −1270, −1592, −1754, −1950, −2304), consistent with
  stronger correction at smaller aperture (inference).
- **Movie tables have a single group** — no aperture axis; instead
  one table per output raster (2k/3k/4k/6k/8k), kernel peak rising
  with resolution (B peak 2182 → 2463 → 3136 → 3634 → 4077).
- No focal-length, focus-distance, lens-model, or ISO axis exists in
  the shipped files (direct observation of the format; the only axes
  are group × channel-block × field-grid, and field is constant).

## Diffraction-only or lens-specific? Astigmatism?

- Type-B kernels are **exactly isotropic**: Mxx = Myy and Mxy = 0 for
  every still group and movie 2k–6k (movie 8k: −12376 vs −12466,
  0.7% off). Example still group 0 B kernel center row:
  `13 −55 −200 1837 −200 −55 13`.
- Combined with `imager_test` / `lens_test_5` header names, identical
  field-grid repeats, and no lens axis, the verdict is: **generic
  diffraction-style correction kernels, not lens-specific PSFs.**
  They encode no astigmatism, coma, decentering, or field dependence
  — by construction they cannot help recover copy-specific blur.
  Their value is as Sony's reference for how much isotropic
  deconvolution it applies per aperture/resolution class.
- Kernel width does not obviously scale as λN in tap space; the 7×7
  support is fixed and strength, not width, varies (direct
  observation). A λN check needs the axis-unit mapping first.

## Runtime selection (strings only)

`cpapp-b.bin` contains `dig_dcvp_psf_search`, `job_IQC_GetDcvpParam`,
`sjob_IQC_PsfSearchSync`, `Stage_PrepareDeconv`, `CAM0/CAM1 DCV PSF
SGC`, and load errors `PSF STILL / STILL_MACRO / DUAL_REC
ODL_GetBinaryData Error` — so tables are loaded as binary data and
searched at capture preparation. Search parameters are not visible
from strings (unverified; disassembly would be needed). No
diffraction/DCV menu key exists in `appfw-strings.txt` (absence
control: the same grep finds the cpapp strings readily), consistent
with an always-on internal correction rather than a user feature.

## Kernel statistics

| Table | Group | A peak | A sum | B peak | B sum | B Mxx=Myy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| still | 0 | 1706 | 6 | 1837 | 1 | −1446 |
| still | 1 | 1521 | 13 | 1530 | 2 | −1270 |
| still | 2 | 1642 | −2 | 1828 | 8 | −1592 |
| still | 3 | 1625 | −11 | 1917 | 5 | −1754 |
| still | 4 | 1503 | 3 | 1922 | 2 | −1950 |
| still | 5 | 1304 | −8 | 1866 | −10 | −2304 |
| movie_2k | 0 | 1917 | 21 | 2182 | 6 | −1760 |
| movie_3k | 0 | 1971 | 3 | 2463 | 11 | −1992 |
| movie_4k | 0 | 2503 | −17 | 3136 | 12 | −2578 |
| movie_6k | 0 | 2922 | −50 | 3634 | −2 | −4862 |
| movie_8k | 0 | 3297 | −33 | 4077 | −23 | ≈−12421 |

Decoded arrays saved alongside: `dcv-psf-kernels.npz` (raw 88-tap
records + type-B 7×7 kernels), `dcv-psf-kernel-stats.csv`.

## Limitations

Type-A tap ordering not unscrambled; fixed-point scale and axis units
unverified; runtime search parameters from strings only; macro and
hdmiraw tables referenced but absent from this package, so their
contents are unknown.

## Next checks

- Unscramble type-A tap order (compare value multisets against a
  symmetric 7×7; likely Bayer-phase or 4-pixel-parallel order).
- Disassemble `dig_dcvp_psf_search` callers for selection parameters
  (aperture? lens ID? focus?) and the fixed-point scale.
- Check whether other Sony bodies ship non-`_test` tables with real
  field/lens variation.

## Type-A unscramble + search disassembly (2026-12-30, follow-up)

### Type-A is a 13×13 quincunx kernel, not scrambled (direct observation)

Type-A records contain 85 active taps + 3 zero pad (indices 85–87),
peak at exact center index 42, perfect reversal symmetry in all 11
A records. 85 = number of even-parity (checkerboard/quincunx)
positions in a 13×13 grid. Laying taps in raster order over
positions with (dy+dx) even, dy,dx ∈ [−6,6], gives **exact D4
symmetry** (transpose/flip/rot90) for every still group and movie
2k–6k; movie 8k is near-symmetric (Mxx −50052 vs Myy −50300, Mxy 0),
mirroring type-B 8k. Moments are exactly isotropic (Mxx = Myy,
Mxy = 0) elsewhere, e.g. still g0 Mxx = Myy = −5212, g5 −9444 —
monotonically stronger along the group axis. So: **type A = large
13×13 quincunx (same-parity taps only) detail kernel, type B =
7×7 full kernel**; A,B,B block pattern is consistent with
luma + two chroma channels (inference). A gain (scale 2048 assumed)
peaks at lower frequency than B (still g0: 1.69× @0.25 Nyq, 2.11×
@0.5, 1.64× @Nyq; B g0: 1.21/1.69/2.26×). Unscrambled kernels
saved as `dcv-psf-typea-kernels.npz`. No astigmatism/asymmetry —
the earlier generic-isotropic verdict stands, strengthened.

### dig_dcvp_psf_search located and read (direct observation)

cpapp-b main code is Thumb-2 (entry stub ARM), load base
`0x0ae00000` (verified: 18,623 literal pointers land on string
starts at delta 0). String xrefs via movw/movt:
`job_IQC_GetDcvpParam` at fileoff `0x6d468c`, calling
`dig_dcvp_psf_search` at `0x6d9ea2` with (params, out1, out2).
Params struct: three u32 selection values (two pre-shifted <<14 by
caller, one raw) + table pointer at +0xc (`cpt_PsfAddr`). Search
parses/copies the table header (`0x6d9fd2`, validates `0x6da0d4`,
computes block pointers from header counts), then delegates to
library code at `0xfbed4` (weight/index computation) and `0xfc18c`
(output struct fill: kernel pointers, dims, strides).

- **Interpolation exists** (contrary to strings-only absence):
  axis-search helper `0x6da3ba` finds bracketing axis entries and
  computes a Q15 linear weight; `0xfbed4` forms bilinear weight
  products (`(0x8000−w)·w >> 15` style, four corners), i.e. kernels
  are interpolated across axis grid points, with a normalization
  fixup forcing weights to sum to 0x8000.
- **Clamp, not disable, at axis ends**: below first axis value →
  index (0,0), weight 0; above last → (last,last), weight 0. So
  outside f/9–f/12.5 (if axis mapping holds) the nearest end kernel
  applies at full strength; any aperture gating/disable must happen
  in the caller, not the search (caller gating unverified).
- Header field at +0x3c (still 5, movie 4) switches which params
  feed which axes (cases 1–7) — table-format-driven axis semantics.
  Exact param identities (aperture/focal/focus) not pinned:
  caller derives them from capture state via helpers `0x6d4af0` /
  `0x6d4b8a` and a global at `0xc629b84`; naming them needs those
  helpers traced (unverified).
- **Fixed-point kernel scale still unverified**: search outputs
  pointers + Q15 interpolation weights only; kernel consumption is
  in the DCV hardware block, no 1024/2048 shift in this code path.

### still_macro / hdmiraw fallback (direct observation)

Table loader at `0x948a7e` loads up to three tables (path slots at
0x60 stride, filled by `0x6d45d4`: still path if capability bit0,
still_macro if bit1 of global `0xc629b84+0x20`) sequentially into
one allocation via ODL. Empty path slot → skipped silently. But if
the macro flag is set and `ODL_GetBinaryData` fails (file absent,
as in this package), it logs `PSF STILL_MACRO ODL_GetBinaryData
Error`, runs cleanup, and **aborts the whole load — no fallback to
the still table**. Same pattern for STILL and DUAL_REC. hdmiraw
path is referenced at `0x6d6856` in a separate movie-side selector;
its error handling not traced (unverified).

Limitations: param identities and caller aperture gating untraced;
kernel scale in hardware; hdmiraw error path unread. Nothing in
the research clone or contrib/ was modified.

## Caller helpers traced: parameter identities + gating (2026-12-30, follow-up 2)

Method: capstone Thumb-2 disassembly of `job_IQC_GetDcvpParam`
(0x6d468c), helpers 0x6d4af0/0x6d4b8a, library 0xfbed4 switch,
axis search 0x6da3ba, movie path selector ~0x6d6800. BL-target scan
for callers.

### Three selection values = three table axes (direct observation)

Params struct built at sp+0xc0 in GetDcvpParam: p0 = helper1(ctx)<<14,
p1 = raw u32 (ctx+0x3fc0, or global 0xc629b84+0x54 when capability
byte bit1 set), p2 = helper2(ctx)<<14, +0xc = table pointer.
Header axis counts at +0x60/+0x64/+0x68: still (1,6,1), movie
(1,1,1); axis arrays follow at +0x6c (still axis1 = 4608, 5369,
5632, 5867, 6144, 6379). Library 0xfbed4 recovers helper2 as
p2>>14 and compares it **raw** against axis1 entries — so helper2's
u16 return is in axis units directly. The 5×4 / 9×7 field grids
(header +0x40/+0x42) are output dims, not selection axes.

- **helper2 (0x6d4b8a) = aperture axis (strong inference).** Returns
  u16 in the same units as the 4608–6379 axis (f-number×512 =
  f/9.0–12.5 reading stands). Inputs: ctx+0x16ce u16 (also logged
  to debug struct +6, shared with the 0x6d4c34 IQC function),
  ctx+0x1924 u16 as a floor (result = min(lookup, max(ctx+0x1924,
  global))), generic calibration lookup type 4 (0x494774/0x48e450)
  keyed by ctx+0x16ce, global override when capability bit2 set.
  Floor semantics fit a max-aperture / effective-aperture clamp
  (unverified which).
- **helper1 (0x6d4af0) = axis0, degenerate on this body.** Still and
  movie axis0 count = 1, so its value cannot affect kernel choice
  here. Inputs: u16s at ctx+0x3fba+0x22/+0x24/+0x26, lookup type 2;
  dead branch (feature check 0x6d4580 is stubbed `return 1`) would
  return ctx+0x3fba u16>>7. Identity (focal length? focus?) not
  pinned — irrelevant while axis0 has one entry (unverified).
- **p1 = axis2, unused by shipped tables.** Only case 7 consumes it;
  still/movie axis2 count = 1. Identity not pinned (unverified).

### Axis-semantics cases 1–7 (direct observation)

Header +0x3c selects which params feed (axis0, axis1, axis2):
1=(0,helper2,–), 2=(0,p1,–), 3=(0,0,0) trilinear path,
4=(p0,–,–) single-axis, 5=(p0,helper2,–) bilinear,
6=(p0,p1,–) bilinear, 7=(p0,p1,helper2) trilinear.
Still ships 5 (axis0 degenerate + aperture), movie ships 4
(axis0 only, count 1 → one fixed kernel per raster). Case 0 =
identity weights, no search. Validator (0x6da0d4) rejects case 3
in one branch and requires +0x3e == +0x3c, counts ≤100/≤10/≤10.

### Aperture gating: none in caller (direct observation + inference)

GetDcvpParam has exactly one BL caller (0x6eb1a2, thin wrapper);
neither it nor GetDcvpParam branches on aperture to skip the
search. Combined with search-side clamp (below first axis value →
first kernel at full weight; above last → last kernel), the
still kernel at f/9 strength applies at **all** apertures below
f/9, and f/12.5 strength above — unless the DCV hardware stage
itself is enabled/disabled elsewhere in capture sequencing
(unverified; stage enable not traced). Movie: single group,
no aperture axis, same fixed kernel at every aperture.
Correction to earlier framing: DCV is not "small-aperture only"
at the parameter level; any aperture dependence of the visible
effect comes from kernel strength vs actual blur, or an untraced
stage gate.

### hdmiraw selector (direct observation)

Movie path selector (~0x6d6800) picks table path by width
thresholds (0x1c00/0x1400/0xe00/0xa00 → 8k/6k/4k/3k/2k), each
gated by a flag bit; hdmiraw path (0x6d6856, string at
0x0bd8352a) is kept only if flag bit5 set AND mode word == 2 AND
global byte 0xc63bd64+0x4f == 1, else falls back to the normal
movie path. Selector only returns a path pointer; load-error
handling is the loader's (same abort pattern as still_macro,
inference — hdmiraw load site not separately traced).

Limitations: helper1/p1 physical identities unpinned (degenerate
axes on this body); DCV stage enable in capture sequencing not
traced, so a hardware-level aperture gate cannot be excluded;
f-number×512 unit reading remains inference from axis values +
u16 helper2 return. Nothing in clones/contrib modified.
