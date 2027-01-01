# Sony A7R V (`ILCE-7RM5` 4.00) static feature-portability feasibility matrix (A7R VI, A7 V, FX3, and A1 II reference platforms)

Date: 2027-01-02  
Classification: **Direct observation** (static firmware presence) + **External report** (cited third-party R5 tests) + **Unverified** (runtime activation where untested)  
Structured dataset: [2027-01-02-a7rv-feature-portability-static-matrix.json](../../data/2027-01-02-a7rv-feature-portability-static-matrix.json)

## Research question

Across `30` major stills, video, audio, display, AF, and security features from the A7R VI (`ILCE-7RM6` 1.02), A7 V (`ILCE-7M5` 2.00), FX3, and A1 II reference platforms, which ones already have static `appFw.so` / `BKID_APP_SETTING_*` / `libmpr.so` hooks in stock A7R V (`ILCE-7RM5` 4.00) firmware, which are partially present or format-constrained, and which are blocked by `CXD90057` / `IMX451` hardware or missing XR2 subsystems?

## Inputs and environment

- Local read-only static inspection using Python `3.14+` (`re`, `json`) against four unmodified unpacked firmware trees (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILCE-7RM5` `4.00`, `ILCE-6700` `2.00`), cross-referenced against verified hardware sensor tables ([4-camera sensor readout](2027-01-01-four-camera-sensor-readout-slvsec-and-2pd.md)), BKID records ([BKIDs & rasters](2026-12-30-r6-r5-feature-gates-and-rasters.md)), and public external A7R V community reports ([A7R V public status](2026-12-26-a7rv-public-feature-status.md), [PAL 50p record](2026-12-29-pal-recording-and-settings.md)).
- No camera was connected, written to, or rebooted. Static presence of a BKID or controller string in A7R V `4.00` does **not** prove runtime activation without hardware testing.

## Summary by portability tier

| Tier | Feature count | Meaning |
| --- | ---: | --- |
| **Tier 1 — Software/BKID hooks present in R5 `4.00`** | `14` | Verified `appFw.so`, `BKID_APP_SETTING_*`, or `libmpr.so` hooks compiled into R5 `4.00`; runtime behavior ranges from externally demonstrated (De-Squeeze, 17³ LUTs) to sensor-speed-limited or **Unverified** |
| **Tier 2 — Partial or hardware/format-constrained on R5 `4.00`** | `4` | UI enums or workaround paths exist, but native sensor modes, codec muxers (`libmpr.so`), or slot schemas are missing or constrained |
| **Tier 3 — Hardware or silicon-blocked on `CXD90057` / `IMX451`** | `12` | Absent from R5 `4.00` binaries and dependent on `CXD90201` silicon blocks (`HLG_LLVC`, `AUDIO_DSP2`, `OP-TEE`/XTS, `CA7_2`), `IMX01D` sensor silicon (DCG, 2PD, 14 ms readout), or R6 PCB hardware (MachXO3L FPGA, backlit buttons, Smart-Auth battery) |

## Tier 1 — Software / BKID hooks present in A7R V (`4.00`) (`14` features)

**Direct observation (static counts) + External report / Unverified (runtime).**

| Feature | Reference donors | Target binary | R6 / A7 V / R5 / α6700 hits | Static evidence & R5 portability status |
| --- | --- | --- | :---: | --- |
| **Shutter Angle** | FX3, R6, A7 V | `appFw.so` | `1 / 1 / 1 / 0` | `BKID_APP_SETTING_SHUTTER_ANGLE` (`R5 0x02cf0fda`); static hook present, runtime activation **Unverified** locally |
| **Anamorphic De-Squeeze** | FX3, R6, A7 V | `appFw.so` | `30 / 30 / 28 / 3` | `R5 0x02cf18a4`; **External report**: demonstrated working on R5 (Arcane Lantern) |
| **User LUTs (Display / PPLUT)** | FX3, R6, A7 V | `appFw.so` | `2 / 2 / 2 / 0` | `BKID_APP_SETTING_APPLY_LUT` / `EMBED_LUT_FILE` (`R5 0x02cf1312`, `/lut` 22 MiB); **External report**: 17³ user LUTs reported working (ArakiW 4.39) |
| **Base ISO / Cine EI** | FX3, R6, A7 V | `appFw.so` | `7 / 7 / 7 / 0` | `BKID_APP_SETTING_BASE_ISO` (`R5 0x02cf1308`); static hook present, IMX451 dual-base gain behavior **Unverified** |
| **Composite RAW NR Shooting** | A1 II, R6, A7 V | `appFw.so` | `1 / 1 / 1 / 0` | `BKID_APP_SETTING_COMPRAW_NR_SHOOT_MODE` (+ file type & shot count) present in R5 `4.00`; usable burst rate limited by `IMX451` `100.50 ms` 14-bit readout |
| **Composite RAW HDR Shooting** | A1 II, R6, A7 V | `appFw.so` | `3 / 3 / 3 / 0` | `BKID_APP_SETTING_COMPRAW_HDR_SHOOT_MODE` (+ DR set & shot count) present in R5 `4.00`; runtime alignment **Unverified** |
| **Step Crop Shooting** | R6, A7 V | `appFw.so` | `3 / 3 / 3 / 0` | `STEP_CROP` / `StepCrop` in `appFw.so` (R6 adds CP hooks); R5 CP crop path **Unverified** |
| **Pre-Capture / Speed Boost** | A1 II, R6, A7 V | `appFw.so` | `1 / 1 / 1 / 0` | `PRE_CAPTURE` / `SPEED_BOOST` present in `appFw.so`, but `IMX451` (`100.50 ms` 14-bit / `54.91 ms` 12-bit) physically caps e-shutter frame rate far below A1 II / R6 |
| **Bright Focus / Bright Monitoring** | R6, A7 V | `appFw.so` | `9 / 7 / 7 / 0` | `BKID_APP_SETTING_BRIGHT_MONITORING` present on R5 `4.00` (R6 adds `STILL_FINDER_LOW_BRIGHTNESS`) |
| **Focus Bracketing** | R5 (stock), R6 | `appFw.so` | `79 / 79 / 79 / 54` | Stock on R5 `4.00`; **External report**: in-camera focus stacking extension reported (ArakiW 4.39) |
| **Auto Framing** | R6, A7 V, ZV-E1 | `appFw.so` | `12 / 12 / 13 / 1` | Base `AUTO_FRAMING` hooks present in R5 `4.00`; R6's 8K 240Hz Auto Framing v2 requires XR2 |
| **SRT / RTMP Live Streaming** | FX3, R6, A7 V | `appFw.so` | `2 / 2 / 2 / 0` | `BKID_APP_SETTING_MOVIE_NETWORK_STREAMING_STREAMING` present in R5 `4.00`; runtime availability **Unverified** |
| **Electronic Shutter Flash Sync** | A1 II, R6, A7 V | `appFw.so` | `1 / 1 / 1 / 1` | `PRM_FEATURE_MANAGER_shutter_type_elec_strobe_flash` present, but `IMX451` `100.50 ms` scan restricts usable e-shutter flash sync to ~1/10 s |
| **C2PA Digital Signature (software)** | A1 II, R6, A7 V | `libmpr.so` | `46 / 46 / 44 / 5` | Software `C2PA`/`SSIG` muxing exists in R5 `libmpr.so`, but R5 lacks XR2's OP-TEE hardware TA (`6c7aaf8c`) and factory device certificate |

## Tier 2 — Partial or constrained on A7R V (`4.00`) (`4` features)

**Direct observation + External report.**
1. **3:2 Open Gate Video**: `IMX01D` defines native `4980×3320` 3:2 hardware modes (`8.56 ms`), whereas `IMX451` has **zero** native 3:2 video modes. **External report** (Arcane Lantern) demonstrates `3840×2560` 3:2 Open Gate on R5 `4.00` via binned `3168×2112` upscaling, but the raster exceeds HEVC Level 5.1/5.2 `MaxLumaPs` by `10.29%` with intermittent playback errors and PAL 50p vertical stretching.
2. **32-Bit Float Audio (`48/96 kHz` 4ch)**: R5 `appFw.so` contains the `AUDIO_FORMAT_{48,96}KHZ_32BITFLOAT_4CH` UI enums (`2` hits), **but R5 `libmpr.so` (`XAVC-M4@2.00.00`) has `0` `LPCM_FLOAT`/`FLOAT32` muxer support** and `CXD90057` lacks XR2's `AUDIO_DSP1`/`AUDIO_DSP2` hardware DSPs.
3. **40 Memory Recall Slots**: R6 expands `appFw.so` Memory Recall controllers to 40 slots vs 12 on R5 (`25` vs `16` symbols); requires BK4 schema and `appFw.so` controller backporting (**Unverified**).
4. **Composite RAW HDR Display**: Partial in R5 `appFw.so` (`5` hits vs `9` on XR2); display pipeline differs on `CXD90057`.

## Tier 3 — Hardware or silicon-blocked on `CXD90057` / `IMX451` (`12` features)

**Direct observation.** Every feature below registers `0` support in stock A7R V `4.00` binaries and depends on `CXD90201` silicon, `IMX01D` sensor hardware, or R6 board components absent from A7R V:

| Feature | Target binary | R6 / A7 V / R5 / α6700 hits | Blocking hardware / silicon dependency |
| --- | --- | :---: | --- |
| **Dual Gain (DCG) Video & Stills** | `cpapp-b.bin` | `3 / 2 / 0 / 0` | `IMX01D`/`IMX910` 16-bit DCG ADC (`dg=7`); `IMX451` has 0 DCG modes |
| **ARW 6.0 / X-OCN / LLVC RAW** | `av-cam.bin` | `5 / 5 / 0 / 0` | On-chip `CXD90201` `HLG_LLVC` (`PG_LLVC`) codec block |
| **XAVC-MXF / MPEG-HD422 / Binary LUT** | `libmpr.so` | `7 / 7 / 0 / 0` | XR2 `4.76 MiB` `libmpr.so` (`XAVC-M4@2.40.00`); R5 is `XAVC-M4@2.00.00` only |
| **False Color (VDF display overlay)** | `AVBB_SCN_START_PANELEVF.so` | `4 / 0 / 0 / 0` | R6-only VDF display service (`22` symbols total) |
| **Button Backlight Hardware Control** | `appFw.so` | `4 / 1 / 0 / 0` | Physical rear-button backlight LEDs absent on R5 chassis |
| **HDMI 8K 120Hz EDID & Output** | `cpapp-b.bin` | `16 / 16 / 0 / 0` | `CXD90201` HDMI TX PHY / VBB bandwidth |
| **120fps AF-C / AED Judger** | `cpapp-b.bin` | `4 / 0 / 0 / 0` | `IMX01D` `14.05 ms` readout + 6-core `CP_CA55` + on-die VIP NPU |
| **2PD Phase-Detect + `DNN_BIG_DF` FP16** | `cpapp-b.bin` | `1 / 0 / 0 / 0` | `IMX01D` 2PD photodiodes + `CA7_2` `subcpu2` + VIP `0x10000020` Slot 21 FP16 |
| **IBIS MachXO3L PWM FPGA** | `cpapp-b.bin` | `2 / 0 / 0 / 0` | Lattice `LCMXO3L-1300E` FPGA absent on R5 PCB |
| **10-Tier Thermal Power Load & AI/SA_BATT** | `upm.ko` | `2 / 0 / 0 / 0` | On-die NPU thermal diode & R6 SMBus PEC Smart-Auth battery hardware |
| **Bluetooth LE Audio (`LC3`) DSP** | `dsp2_txt.bin` | `1 / 1 / 0 / 0` | `Fusion F1` `AUDIO_DSP2` + QCA2066 BT 5.x LE Audio |
| **OP-TEE `4.7.7` + Inline eMMC AES-XTS** | `tee-raw.dec` | `10 / 10 / 0 / 0` | `CXD90201` TrustZone hardware XTS engine (`CXD90057` uses Elliptic SPACC) |

## Conclusions and limitations

- **Direct observation**: Static binary inspection cleanly separates the `14` software-gated Tier-1 features whose `appFw.so`/BKID code already ships inside stock A7R V `4.00` (including Shutter Angle, De-Squeeze, User LUTs, Base ISO/Cine EI, Composite RAW NR/HDR, Step Crop, and SRT/RTMP hooks) from the `4` format/hardware-constrained Tier-2 features and `12` hardware-blocked Tier-3 XR2/R6 features.
- **Limitations**: Static presence in Tier 1 proves code compilation, not clean runtime execution; several Tier-1 features (Composite RAW NR, Pre-Capture, Electronic Shutter Flash Sync) remain practically bounded by `IMX451`'s `100.50 ms` 14-bit (`54.91 ms` 12-bit) full-frame scan time.

## Sources

- Unpacked official firmware (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILCE-7RM5` `4.00`, `ILCE-6700` `2.00`).
- Structured dataset: [2027-01-02-a7rv-feature-portability-static-matrix.json](../../data/2027-01-02-a7rv-feature-portability-static-matrix.json).
- Related records: [4-camera sensor readout](../research/2027-01-01-four-camera-sensor-readout-slvsec-and-2pd.md) · [R5 public feature status](../research/2026-12-26-a7rv-public-feature-status.md) · [BKIDs & rasters](../research/2026-12-30-r6-r5-feature-gates-and-rasters.md) · [Consolidated findings](../findings.md).
