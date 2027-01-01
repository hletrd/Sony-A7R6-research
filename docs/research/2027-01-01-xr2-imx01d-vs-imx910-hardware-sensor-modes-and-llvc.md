# BIONZ XR2 (`CXD90201`) `IMX01D` vs `IMX910` hardware sensor drive modes, readout timing, Dual Gain, and LLVC gating

Date: 2027-01-01  
Scope: Complete hardware sensor drive-mode extraction and Thumb-2/AArch64 disassembly of `ImagerDrvParam_IMX01D` (A7R VI `1.02`, 72 modes), `ImagerDrvParam_IMX910` (A7 V `2.00`, 50 modes), `CamCore TargetInfo` (808-byte ISP geometry table), `av-cam.bin` (`enc/llvc_enc_state.cpp`), and `libmpr.so` (`_ZN3mpr16g_videoParamCombE`).  
Structured dataset: [2027-01-01-xr2-sensor-timing-and-modes.json](../../data/2027-01-01-xr2-sensor-timing-and-modes.json)

## Question

1. What are the exact per-mode ADC bit depths (11/12/14/16-bit), Dual Gain flags, H/V binning ratios, parallel readout rows, rolling-shutter readout times (ms), and maximum NTSC/PAL frame rates of A7R VI's `IMX01D` (66.8 MP fully-stacked) vs A7 V's `IMX910` (32.7 MP partially-stacked)?
2. What is the exact role of the 808-byte table previously located at `0xc1cbac` (now pinned to `0xc1cba8`), and how do `av-cam.bin` and `libmpr.so` gate X-OCN/LLVC and 3:2 Open Gate video modes?

## Inputs and environment

- **Environment**: macOS host, Python `3.14.2` (`uv`), `capstone==5.0.9`, `pyelftools==0.33`. Strictly read-only static inspection.
- **Unmodified official firmware binaries**:
  - A7R VI (`ILCE-7RM6` `1.02`): `nflasha8/cpapp-b.bin` (`19,746,528` B, SHA-256 `f1dc9fc587584dd8...`, CP link base `0x0ae00000`), `nflasha3/av-cam.bin` (`15,368,224` B, `ORIL` v5 base `0xffffff8001000000`), `nflasha15/.../libmpr.so`.
  - A7 V (`ILCE-7M5` `2.00`): `nflasha8/cpapp-b.bin` (`19,292,760` B, SHA-256 `c9d3a351f761ca1e...`, CP link base `0x0ae00000`), `nflasha3/av-cam.bin` (`15,298,360` B), `nflasha15/.../libmpr.so`.

## Observations

### 1. Sony's hardware sensor timing formula (`ImagerDrvParam`) and external lab validation

**Direct observation.** Disassembling `ImagerDrvParam_IMX01D` constructor (`0x0b5629ee`, called at `0x0b55f2ee` with `r1 = 0x48` = **72** hardware modes) and `ImagerDrvParam_IMX910` constructor (`0x0b51c4c2`, called at `0x0b519474` with `r1 = 0x32` = **50** hardware modes) exposes all per-mode hardware arrays: mode IDs (`u32`), `CSDrvParam` (`24 B`), `CamcoreDrvParam` (`24 B`), Dual Gain/mode config (`28 B`), NTSC (`60 Hz`) and PAL (`50 Hz`) timing tables (`32 B` each), `CamcoreDrvFrameParam` (`38 B`, 19 `u16`s: active width at `+8`, active height at `+26`), `CamcoreDrvFrameZafParam` (`38 B`), and SLVS-EC / lane configs (`14 B`). Both sensors share a **`72 MHz` master clock (`INCK = 72`)**.

Disassembling `0x0b5658a0` (`ECDrvParam` timing calculator) establishes the exact double-precision hardware readout math:

- **Horizontal period (µs)**: `H_us = h_ticks / 72.0` (with optional fractional H-period dithering via `[r6+8]`, `[r6+0xa]`, `[r6+0xc]`).
- **Maximum frame rate (fps)**: `FPS = 1,000,000 / (H_us × v_periods)`.
- **Active rolling-shutter readout time (ms)**: `Readout_ms = (active_height / parallel_rows_per_h) × H_us / 1,000.0`, where `parallel_rows_per_h` (`tot_v / v_periods`, also stored in `sp08[14]`) is **6** on `IMX01D` (4 in 8.2K and 3×6/3×9 live-view) vs **4** across all modes on `IMX910`.

Cross-checking these static binary formulas against independent physical-camera lab measurements (CineD, **External report**) validates the model to within `0.02–0.12 ms`:

| A7R VI 4K Full-Frame Video Mode (`4980×2800`, 2×2 binned) | Hardware Mode ID | ADC / Dual Gain | Static Binary Calculation (**Direct observation**) | CineD Lab Measurement (**External report**) | Delta |
| --- | --- | --- | --- | --- | --- |
| Full-Frame 4K (Dual Gain OFF) | `0x0740` / `0x0780` | 14-bit (`dg=0`) | **`7.22 ms`** (`H=15.472 µs`, 6 rows/H) | `7.2 ms` | `+0.02 ms` (`0.3%`) |
| Full-Frame 4K (Dual Gain ON) | `0x07aa` / `0x07ea` | 16-bit (`dg=7`) | **`15.72 ms`** (`H=33.694 µs`, 6 rows/H) | `15.6 ms` | `+0.12 ms` (`0.7%`) |

### 2. Selected `IMX01D` (A7R VI, 72 modes) vs `IMX910` (A7 V, 50 modes) hardware capabilities

**Direct observation.** The full 72-mode `IMX01D` and 50-mode `IMX910` tables are published in [2027-01-01-xr2-sensor-timing-and-modes.json](../../data/2027-01-01-xr2-sensor-timing-and-modes.json). Key architectural contrasts:

| Mode Category | A7R VI (`IMX01D` 72 modes) | A7 V (`IMX910` 50 modes) |
| --- | --- | --- |
| Parallel ADC rows / H-period | Up to **6 rows/H** (`sp08[14]=6`) | Maximum **4 rows/H** (`sp08[14]=4`) |
| Full-Res Stills — 12-bit High-Speed Burst | `0x8801/8802` `9984×6656` (66.45 MP), **12-bit** (`dg=3`), **`14.05 ms`**, **`59.94 fps`** NTSC / `50.01 fps` PAL | No 12-bit full-res stills mode; `0x8001/8002` `7008×4672` (32.74 MP) runs **14-bit**, `15.05 ms`, `59.96 fps` |
| Full-Res Stills — 14-bit Fast E-Shutter | `0x8000` `9984×6656`, **14-bit**, **`19.63 ms`**, **`44.71 fps`** max (`0x8001` locked `29.98 / 25.01 fps`) | `0x8000` `7008×4672`, **14-bit**, **`15.77 ms`**, **`54.51 fps`** max |
| Full-Res Stills — 14-bit Single-Shot / Silent | `0x8080` `9984×6656`, **14-bit**, **`30.32 ms`**, `28.94 fps` | `0x8080` `7008×4672`, **14-bit**, **`28.10 ms`**, `30.59 fps` |
| Full-Res Stills — 16-bit Dual Gain (`dg=7`) | `0x8100` `9984×6656` (66.45 MP), **16-bit**, **`37.32 ms`**, **`23.52 fps`** (**1.30× faster than A7 V despite 2.03× pixels**) | `0x8100` `7008×4672` (32.74 MP), **16-bit**, **`48.63 ms`**, **`17.67 fps`** |
| APS-C Stills (12/14/16-bit DG) | `6528×4352` (28.4 MP): `9.71 ms` (12-bit `0x8c01`, `59.94 fps`), `11.22 ms` (14-bit `0x8400`, `70.41 fps`), `24.40 ms` (16-bit DG `0x8500`, `33.78 fps`) | `4608×3072` (14.2 MP): `10.37 ms` (14-bit `0x8400`, `80.08 fps`), `21.38 ms` (14-bit `0x8480`), `31.98 ms` (16-bit DG `0x8500`, `25.96 fps`) |
| 8.2K / 7K Oversampled 16:9 Video | `0x2140/01a0/01e0` **`8192×4608`**, **12-bit**, **`13.66 ms`**, hardware-capable up to **`59.96 fps` NTSC / `50.01 fps` PAL** (stock R6 records 8K up to 30p) | `0x2740/07a0` `7008×3942`, **14-bit**, `13.30 ms`, `59.98 fps` (`0x0740` `6000×3378`, `14.74 ms`) |
| Full-Frame 4K 120p / 4.5K 120p | `0x2700` `4980×2800` (2×2 bin, 12-bit): **`6.18 ms`**, `119.99 fps`; `0x0700` `4552×2560` (2×2 bin): `5.65 ms`, `119.99 fps`; `0x0710` `4552×2560` (1×1 crop, 12-bit): **`5.06 ms`**, `119.93 fps` | `0x2710` `4608×2590` (1×1 crop, 12-bit): `7.00 ms`, `120.03 fps`; `0x0710` `3916×2204`: `7.06 ms`, `119.96 fps` |
| 6.3K Super-35 16:9 Video | `0x0750/0790` `6308×3548` (12-bit): **`7.72 ms`**, `59.98 fps`; `0x07ba/07fa` (16-bit DG): **`19.92 ms`**, `59.96 fps` | `0x0750/07f0` `4608×2590` (14-bit): `13.95 ms`, `59.98 fps` |
| **16-bit Dual Gain (`dg=7`) Video Modes** | **6 dedicated video/3:2 modes**: `0x0baa/0bea` (`4980×3320`, `18.64 ms`), `0x07aa/07ea` (`4980×2800`, `15.72 ms`), `0x07ba/07fa` (`6308×3548`, `19.92 ms`) — **8 total incl. stills** | **ZERO video Dual Gain modes** (`dg=7` exists only in stills `0x8100` and `0x8500` — **2 total**) |
| **3:2 Open Gate Video Modes** | `0x0b40/0b80` **`4980×3320`** (2×2 bin, 14-bit): **`8.56 ms`**, **`59.96 / 50.02 fps`**; `0x0baa/0bea` (16-bit DG): **`18.64 ms`**, **`59.96 / 50.01 fps`**; `0xc202`: **`94.08 fps`** | **ZERO** `0x0b40..0x0bea` video-class 3:2 Open Gate modes |
| High-Speed AF / Live-View Scan | `0xa000` `3328×1108` (`250.64 fps`, `2.94 ms`), `0xa300` `2176×724` (`285.16 fps`, `2.14 ms`), `0xc000` ZAF-only `5048×548` (`186.96 fps`) | `0xa000/6400` `2334×778` (`239.80 fps`, `2.64 ms`), `0xa300` `1532×510` (`339.26 fps` NTSC / `374.00 fps` PAL, `1.47 ms`) |

**Additional R6-only AF sensor stream observation (Direct observation).** Alongside `CamcoreDrvFrameParam` and `CamcoreDrvFrameZafParam` (Metal-shielded PDAF, `5004×136` / `3280×88`), R6 `cpapp-b.bin` uniquely includes `CamcoreDrvFrameDualpdParam`, `ECDualpdDrvParam`, `LCDualpdDrvParam`, and `SetSyncZAFDrive:(%04X) Metal:add=%u,thin=%u/%u, 2PD:outtype=%u,thin=%u/%u,add=%u`, confirming `IMX01D` outputs **both Metal-PDAF and Dual-Photodiode (2PD)** phase-detection streams (paired with R6's exclusive `5 MiB` `\psd_2pd.bin` calibration file).

### 3. `CamCore TargetInfo` (808-byte struct) and `av-cam.bin` LLVC / `libmpr.so` gating chain

**Direct observation.**
- **808-byte struct resolved as `CamCore TargetInfo`**: The 808-byte table starts 4 bytes earlier than previously noted (`0x0ba1cba8`, file offset `0xc1cba8` on R6; `0x0ba0aa94`, file offset `0xc0aa94` on A7 V). Lookup function `0x0b2b22e4` (45 direct `bl` callers in `0x0b24d73c..0x0b24e7c4` logging `CamCore: TargetInfo: No Table[%x][%x] Flow` inside `ddl/ddl_cap_controller.cpp`, `ddl_cdet_controller.cpp`, and `ddl_compdecomp_controller.cpp`) accesses 61 distinct offsets: `+0x004..+0x007` active W×H (`u16`), `+0x020..+0x178` multi-stage ISP/DFE/FOPD crop windows (`u16`), `+0x1d8..+0x1ee` AF/OPB windows (`u16`), `+0x22c` pipeline mode flag (`u8`), and `+0x258..+0x324` `.rodata` sub-table pointers.
- **`av-cam.bin` LLVC/X-OCN encoder (`enc/llvc_enc_state.cpp`)**: Function `0xffffff80012defb0` (called from `0xffffff80012dcf3c`, `0xffffff80012ddb54`, and `0xffffff80012dee8c` in `enc/llvc_enc_state.cpp`) scans the 29-entry LLVC/X-OCN table (`0x436b84` on R6, byte-identical at `0x43533c` on A7 V; `29 × 0x18 = 0x2b8` B, matching profile `115..118` and `width × height` including `4992×3328` 3:2) and returns `-0xffff` if no entry matches.
- **`libmpr.so` `_ZN3mpr16g_videoParamCombE` gate**: Exported `.dynsym` symbol `_ZN3mpr16g_videoParamCombE` at `0x36f248` (`size = 528 B`, `22 × 24 B` entries) defines every Linux-side video recording combination consumed by `mpr::GetVideoParamComb` / `GetVideoResolution` / `ConvertVPCToLevel` — listing only 16:9/DCI/4:3 rasters (`7680×4320`, `4096×2160`, `3840×2160`, `1920×1080`, `1440×1080`, `1280×720`) with **zero 3:2 Open Gate entries**.

## Conclusion and limitations

- **Direct observation** proves `IMX01D` physically defines hardware readout modes for **8.2K up to 59.96p (`13.66 ms`)**, **5K 3:2 Open Gate up to 59.96p (`8.56 ms` 14-bit / `18.64 ms` 16-bit Dual Gain)**, and **66.45 MP 12-bit bursts at `14.05 ms` (`59.94 fps`)**, while stock recording profiles are gated at the Linux/application layer (`libmpr.so` `_ZN3mpr16g_videoParamCombE` + `appFw.so`).
- Because firmware signing (`libupdatersec.so` RSA-3072) and SENSER v2 (RSA-4096) prevent unauthenticated modification, runtime invocation of ungated `IMX01D` modes (such as 8.2K 60p or 5K 3:2 Open Gate) on retail A7R VI `1.02` hardware remains **Unverified**.
