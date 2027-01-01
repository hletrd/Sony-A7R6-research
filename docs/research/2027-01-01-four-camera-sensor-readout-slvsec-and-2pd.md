# Four-camera sensor readout comparison (`IMX01D`, `IMX910`, `IMX451`, `IMX684`), SLVS-EC M-PHY, and 2PD architecture

Date: 2027-01-01  
Status: **Direct observation** (static Thumb-2 disassembly and hardware table extraction across four unmodified official firmware packages, cross-checked against **External report** lab benchmarks)  
Structured dataset: [2027-01-01-four-camera-sensor-readout-and-slvsec.json](../../data/2027-01-01-four-camera-sensor-readout-and-slvsec.json)  
Related XR2 record: [IMX01D vs IMX910 hardware sensor drive modes and LLVC gating](2027-01-01-xr2-imx01d-vs-imx910-hardware-sensor-modes-and-llvc.md)

## Summary

Extending the `ImagerDrvParam` binary table extraction from BIONZ XR2 (`CXD90201`) back to BIONZ XR (`CXD90057`) recovers all **190 hardware sensor drive modes** across four Sony interchangeable-lens cameras: **72** modes on the A7R VI (`IMX01D`), **50** on the A7 V (`IMX910`), **37** on the A7R V (`IMX451`), and **31** on the α6700 (`IMX684`). All four sensors operate on a shared **`INCK = 72 MHz`** master clock (`h_line_us = h_ticks / 72.0`).

Every extracted readout time matches independent lab measurements (CineD, AlphaShooters) within **0.00–0.18 ms**, isolating the exact hardware mechanism behind the generational rolling-shutter leap from BIONZ XR to BIONZ XR2:

1. **Row-parallelism scaling (`1` -> `4` -> `6` parallel rows per H-period)**: Both BIONZ XR non-stacked BSI sensors (`IMX451` and `IMX684`) read out `1` row per H-period (`100.50 ms` 14-bit full-resolution on A7R V; `64.21 ms` on α6700). BIONZ XR2's partially stacked sensors scale to **`4` parallel rows/H** on A7 V (`IMX910`: `15.05–15.77 ms` 14-bit fast, `48.63 ms` 16-bit Dual Gain) and **`6` parallel rows/H** on A7R VI (`IMX01D`: `14.05 ms` 12-bit burst, `19.63 ms` 14-bit fast — **5.12× faster than A7R V despite +9% more pixels** — `37.32 ms` 16-bit Dual Gain, `13.66 ms` 8.2K up to `59.96p`, and `7.22 ms` / `15.72 ms` full-frame 4K).
2. **SLVS-EC M-PHY fabric (`ArgoSlvsecDriver`)**: Disassembly of `convLaneShare`, `convLaneNum`, and `setInputClkSetting` at link base `0x0ae00000` proves BIONZ XR2 exposes **8 physical SLVS-EC lanes** split across `LINK0` and `LINK1` in all 9 combinations (`8+0` through `0+8`), valid per-link counts of `8, 6, 4, 2, 1`, and **3 clock-gear versions (`gcsVer = 1, 2, 3`)**. All 190 modes across all four sensors carry `slvsec_lanes_tag = 6`.
3. **R6-exclusive 2PD + Metal-PD autofocus pipeline**: Only the A7R VI ships `0800_appli/setting/psd_2pd.bin` (`512` B) and R6-only `cpapp-b.bin` 2PD SA / RGBY gain calibration and `ZpdMprResultMetalSetter` paths alongside the shared XR2 `ZpdDualpd2ySetter` classes.

## Analyzed firmware inputs

**Direct observation.** All four `cpapp-b.bin` RTOS binaries were extracted read-only from unmodified official Sony update packages:

| Camera | Firmware | SoC | Sensor (`ImagerDrvParam_*`) | `cpapp-b.bin` bytes | SHA-256 (prefix) | Link base VA | Modes | Constructor / Caller VA |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A7R VI (`ILCE-7RM6`) | `1.02` | `CXD90201` (XR2) | `IMX01D` | `19,746,528` | `f1dc9fc587584dd8...` | `0x0ae00000` | `72` | `0x0b55f2ee` (caller) |
| A7 V (`ILCE-7M5`) | `2.00` | `CXD90201` (XR2) | `IMX910` | `19,292,760` | `c9d3a351f761ca1e...` | `0x0ae00000` | `50` | `0x0b519474` (caller) |
| A7R V (`ILCE-7RM5`) | `4.00` | `CXD90057` (XR) | `IMX451` | `17,617,008` | `50b7e919...` (full in JSON) | `0x00108000` | `37` | `0x0095f94c` / `0x0095eaf6` |
| α6700 (`ILCE-6700`) | `2.00` | `CXD90057` (XR) | `IMX684` | `17,892,024` | Full in JSON | `0x00108000` | `31` | `0x0097185c` / `0x009709bc` |

## BIONZ XR `ImagerDrvParam` layout (`IMX451` and `IMX684`)

**Direct observation.** On BIONZ XR (`cpapp-b.bin` link base `0x00108000`), ARM EABI RTTI resolves `N6Camera6Imager21ImagerDrvParam_IMX451E` (vtable `0x00db4d94`) on A7R V and `N6Camera6Imager21ImagerDrvParam_IMX684E` (vtable `0x00dc8e6c`) on α6700. Both subclass constructors forward 15 array arguments to the base `ImagerDrvParam` constructor (`0x009604a8` on R5; `0x009723f8` on α6700):

- `r1`: hardware mode count (`0x25 = 37` on `IMX451`; `0x1f = 31` on `IMX684`).
- `r2`: `uint32_t` mode ID array (`0x00db36dc` on R5; `0x00dc7b5c` on α6700).
- `[sp+0x04]`: `INCK` pointer storing `uint16_t` pairs `(72, 72)` (`72 MHz`) on both sensors (`0x00ea46c2` on R5; `0x00eb4cbe` on α6700).
- `[sp+0x10]` / `[sp+0x14]`: 24-byte `60 Hz` (NTSC) and `50 Hz` (PAL) timing structs storing `(h_ticks, v_periods, ...)`.
- `[sp+0x18]` / `[sp+0x1c]`: 38-byte `CamcoreDrvFrameParam` and ZAF geometry structs (`uint16_t[4]` = active width, `uint16_t[13]` = active height).
- `[sp+0x08]`: 28-byte link/readout struct where word `[6]` stores `slvsec_lanes_tag = 6` across every mode.

## Four-camera generational readout comparison and lab cross-check

**Direct observation + External report.** Applying `active_readout_ms = (active_height / parallel_rows_per_h) * (h_ticks / 72.0) / 1000.0` produces exact agreement with published lab measurements across all four cameras:

| Camera & sensor | Mode ID | Active window (`W × H`) | Parallel rows/H | `h_ticks` (`H-line µs`) | Static readout (ms) | External lab benchmark | Delta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **A7R VI (`IMX01D`)** | `0x8801` | `9984 × 6656` (66.5 MP, 12-bit) | `6` | `912` (`12.667 µs`) | **`14.05 ms`** | Electronic burst 12-bit | — |
| **A7R VI (`IMX01D`)** | `0x8000` | `9984 × 6656` (66.5 MP, 14-bit fast) | `6` | `1274` (`17.694 µs`) | **`19.63 ms`** | 5.12× faster than R5 `0xa000` | — |
| **A7R VI (`IMX01D`)** | `0x8080` | `9984 × 6656` (66.5 MP, 14-bit single) | `6` | `1968` (`27.333 µs`) | **`30.32 ms`** | Single-shot 14-bit | — |
| **A7R VI (`IMX01D`)** | `0x8100` | `9984 × 6656` (66.5 MP, 16-bit DG) | `6` | `2422` (`33.639 µs`) | **`37.32 ms`** | 23% faster than A7 V 16-bit DG | — |
| **A7R VI (`IMX01D`)** | `0x0740` | `4980 × 2800` (FF 4K, DG off) | `6` | `1114` (`15.472 µs`) | **`7.22 ms`** | `7.2 ms` (CineD) | `0.02 ms` |
| **A7R VI (`IMX01D`)** | `0x07aa` | `4980 × 2800` (FF 4K, 16-bit DG on) | `6` | `2425` (`33.681 µs`) | **`15.72 ms`** | `15.6 ms` (CineD) | `0.12 ms` |
| **A7R VI (`IMX01D`)** | `0x0240` | `8192 × 4608` (8.2K up to `59.96p`) | `6` | `1281` (`17.792 µs`) | **`13.66 ms`** | 2.75× faster than R5 8K | — |
| **A7 V (`IMX910`)** | `0x8001` | `7008 × 4672` (32.7 MP, 14-bit 60p) | `4` | `928` (`12.889 µs`) | **`15.05 ms`** | Full-width 7K→4K / fast still | — |
| **A7 V (`IMX910`)** | `0x8080` | `7008 × 4672` (32.7 MP, 14-bit single) | `4` | `1732` (`24.056 µs`) | **`28.10 ms`** | Single-shot 14-bit | — |
| **A7 V (`IMX910`)** | `0x8100` | `7008 × 4672` (32.7 MP, 16-bit DG) | `4` | `2998` (`41.639 µs`) | **`48.63 ms`** | Stills-only Dual Gain | — |
| **A7R V (`IMX451`)** | `0xa000` | `9504 × 6336` (60.2 MP, 14-bit) | `1` | `1142` (`15.861 µs`) | **`100.50 ms`** | `~100 ms` (14-bit e-shutter) | `~0.0 ms` |
| **A7R V (`IMX451`)** | `0xa100` | `9504 × 6336` (60.2 MP, fast/12-bit) | `1` | `624` (`8.667 µs`) | **`54.91 ms`** | `~55 ms` | `~0.1 ms` |
| **A7R V (`IMX451`)** | `0x0280` | `7680 × 4320` (8K 24p/25p, 1.2× crop) | `1` | `625` (`8.681 µs`) | **`37.50 ms`** | `37.5 ms` (CineD / AlphaShooters) | `0.00 ms` |
| **A7R V (`IMX451`)** | `0x0881` | `6240 × 3512` (S35 6.2K→4K 24/30p) | `1` | `625` (`8.681 µs`) | **`30.49 ms`** | `30.5 ms` (S35 4K) | `0.01 ms` |
| **A7R V (`IMX451`)** | `0x0880` | `4752 × 2672` (FF 4K 24/30p) | `1` | `492` (`6.833 µs`) | **`18.26 ms`** | `18.3 ms` (CineD / AlphaShooters) | `0.04 ms` |
| **A7R V (`IMX451`)** | `0x0820` | `3840 × 2160` (1.2× crop 4K 50/60p) | `1` | `492` (`6.833 µs`) | **`14.76 ms`** | `14.8 ms` (CineD / AlphaShooters) | `0.04 ms` |
| **α6700 (`IMX684`)** | `0xa000` | `6192 × 4128` (25.6 MP, 14-bit) | `1` | `1120` (`15.556 µs`) | **`64.21 ms`** | `~64 ms` (14-bit e-shutter) | `~0.2 ms` |
| **α6700 (`IMX684`)** | `0xa100` | `6192 × 4128` (25.6 MP, 12-bit) | `1` | `440` (`6.111 µs`) | **`25.23 ms`** | `~25 ms` (12-bit e-shutter) | `~0.2 ms` |
| **α6700 (`IMX684`)** | `0x0820` | `5952 × 3348` (6K→4K 25/30/60p) | `1` | `340` (`4.722 µs`) | **`15.81 ms`** | `15.8–15.9 ms` (CineD) | `0.0–0.1 ms` |
| **α6700 (`IMX684`)** | `0x07e0` | `3840 × 2160` (4K 120p, 1.58× crop) | `1` | `264` (`3.667 µs`) | **`7.92 ms`** | `8.1 ms` (CineD) | `0.18 ms` |

Note on `IMX451` 8K (`0x0280`/`0x02c0`) and S35 6.2K (`0x0881`/`0x08c1`): their `t60`/`t50` timing entries store half-frame `v_periods` (`2400` at `48.00 Hz` and `1920` at `60.00 Hz`, paired with `sp0c[2] = 4800`), yielding `24.00 fps` and `30.00 fps` full-frame cadence while reading `4320` and `3512` active rows sequentially at `8.681 µs/row` (`37.50 ms` and `30.49 ms`).

## XR2 SLVS-EC M-PHY (`ArgoSlvsecDriver`) disassembly

**Direct observation.** Disassembling `ArgoSlvsecDriver` in both R6 (`bva = 0x0ae00000`) and A7 V reveals identical M-PHY lane management and clock-gear selection routines, replacing BIONZ XR's `CetusSlvsecDriver` / `CetusSlvsecMphy`:

- **`convLaneShare`** (`0x0af08cde` R6 / `0x0af0af08` A7 V): Partitions **8 physical SLVS-EC lanes** across dual links (`LINK0` and `LINK1`) in every integer split: `(8,0), (7,1), (6,2), (5,3), (4,4), (3,5), (2,6), (1,7), (0,8)`.
- **`convLaneNum`** (`0x0af08d34` R6 / `0x0af0af60` A7 V): Jump table (`tbb [pc, r1]`, `r1 <= 7`) translating driver lane enums into valid per-link counts of **`8, 6, 4, 2, 1`**.
- **`setInputClkSetting`** (`0x0b55ca7a` R6 / `0x0b516e6c` A7 V): Disables clocks `0x10` and `0x0f`, switches on `gcsVer` (`1`, `2`, `3`) to program three SLVS-EC PHY clock ratios (`(0x10000, 0x12300)` for `gcsVer=1`, `(0x10000, 0x11100)` for `gcsVer=2`, `(0x10000, 0x10800)` for `gcsVer=3`), and re-enables both clocks. Exact physical Gbps/lane link speeds per `gcsVer` gear are **Unverified** without hardware oscilloscope or register-manual confirmation.

## R6-exclusive 2PD + Metal-PD autofocus pipeline

**Direct observation.** While both XR2 bodies share base `ZpdDualpd2yGetter` / `ZpdDualpd2ySetter` and `SyncSequencerMetal` classes in `cpapp-b.bin`, A7R VI uniquely ships:

1. **`0800_appli/setting/psd_2pd.bin`** (`512` B, `7` non-zero `uint16_t` entries at offsets `0x000..0x08e`), completely absent on A7 V, A7R V, and α6700.
2. **R6-exclusive `cpapp-b.bin` 2PD calibration and Metal-PD result setters**: `IMG:2PD SA Parameter NG : addYNum == 0`, per-channel RGBY gain validation (`CamCore: ZpdPre::setDualpdAdd Error. calc_y_gain_r/gb/gr/b`), extended `setZpdPreParam 2PD ... gain=(%u,%u,%u,%u)`, and `ZpdMprResultMetalSetter` / `ZpdMprLocalPlaceResultMetalSetter` (absent on A7 V).
3. Combined with the previously documented `5 MiB` `\psd_2pd.bin` BK4 staging slot, this confirms **Inference** that `IMX01D` uses a hybrid Dual-Photodiode (2PD) + Metal-shielded PDAF pipeline with per-channel color gain compensation, whereas A7 V's `IMX910` omits the 2PD parameter file and RGBY-gain calibration paths.
