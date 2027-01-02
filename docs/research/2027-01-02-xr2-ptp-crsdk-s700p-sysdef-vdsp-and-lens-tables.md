# BIONZ XR2 (`CXD90201`) PTP/CrSDK 80-Opcode Surface, `S700P` Broadcast Events, Unified `libSysDef`, `image.vbf` `ZSP5000HS` VDSP, and Lens Databases

**Date:** 2027-01-02  
**Scope:** Static cross-body disassembly and binary diff of `libInfraRemote.so`, `libInfraPtpExtCmd.so`, `appFw.so`, `libSysDef.so`, `nflasha3/image.vbf`, `libObj.so`, `libmintx.so`, `libInfraCryptCore.so`, `libbluetoothdefault_qca.so`, `0800_appli/lens/lensfile.bin`, and `cpapp-b.bin` across `ILCE-7RM6` 1.02, `ILCE-7M5` 2.00, `ILCE-7RM5` 4.00, and `ILCE-6700` 2.00.  
**Structured dataset:** [2027-01-02-xr2-ptp-crsdk-s700p-sysdef-vdsp-and-lens-tables.json](../../data/2027-01-02-xr2-ptp-crsdk-s700p-sysdef-vdsp-and-lens-tables.json)

---

## Executive summary

**Direct observation.** Five major previously unmapped firmware subsystems are now fully resolved across BIONZ XR2 and BIONZ XR:

1. **Sony Camera Remote SDK (`CrSDK` / PTP / `SDIO`) protocol surface**: `libInfraRemote.so` defines **`80`** operations in its default `ds_sdio_operation_code_info` table (100% identical between A7R VI `1.02` and A7 V `2.00`), adds concurrent **`MrpwMultiInstanceOperation`** support for 5 file-transfer opcodes (`0x921a`, `0x921b`, `0x921d`, `0x9229`, `0x9234`), removes A7R V's `MrpwDebugCommandProcessor`, and pairs with **`+48` new XR2 `EVENT_REMOTE_*` handlers** in `appFw.so` (`898` vs `850` on A7R V), **`38` of which implement Sony `S700P` broadcast studio RCP/MSU control** alongside Red/Green/Yellow tally lamps.
2. **Unified `libSysDef.so` inhibition matrix (`47,315,840` bits)**: `DefInh::sm_refTbl` (`5,916,416` B = `7,744` features × `6,110` inhibition factors, version `" 0.21 "`) has **zero bit differences (`0 / 47,315,840`)** across A7R VI `1.02`, A7 V `2.00`, and A7R V `4.00`.
3. **`/system/image.vbf` (`4.60 MB`) identified**: It is the primary **VeriSilicon `ZSP5000HS` Vision DSP boot firmware** (`ZView-5.22.1-Linux64`, `libzdma.a -m5000hs`), loaded by `cpapp-b.bin`'s `VdspDriver` (`4,604,928` B on R6 vs `4,604,480` B on A7 V; `1,095 / 1,124` 4 KiB blocks identical).
4. **Remaining multi-megabyte userspace libraries classified**: `libObj.so` (`3.28 MB`), `libmintx.so` (`2.07 MB`), `libInfraCryptCore.so` (`3.39 MB`), and `libbluetoothdefault_qca.so` (`2.61 MB`).
5. **Lens compensation tables decoded**: `lensfile.bin` (`262,592` B, `57` `VX8900..VX9202` + `SEL14TC`/`SEL20TC` entries) is **byte-identical across all four bodies**, paired with an identical `29`-entry E-mount Lens-ID (`0x1c..0x46`) -> `VX` map in `cpapp-b.bin`, while breathing compensation and 2G color-shading tables for modern lenses are transferred dynamically from lens ROM (`Mount_DividedInfo_BreathingCorrectionData`).

---

## 1. Sony PTP / MTP / `CrSDK` (`SDIO`) opcode & event architecture

**Direct observation.**

- **Class inventory (`libInfraRemote.so`)**: `191` RTTI classes on R6 and A7 V (`100%` identical set) vs `193` on R5. XR2 adds **`MrpwMultiInstanceOperation`** and removes **`MrpwDebugCommandProcessor`**.
- **80-operation default table (`ds_sdio_operation_code_info`)**:
  - **12 standard PTP (`0x1001..0x101b`)**: `GetDeviceInfo`, `OpenSession`, `CloseSession`, `GetStorageIDs`, `GetStorageInfo`, `GetNumObjects`, `GetObjectHandles`, `GetObjectInfo`, `GetObject`, `GetThumb`, `SendObject`, `GetPartialObject`.
  - **4 MTP (`0x9801..0x9805`)**: `GetObjectPropsSupported`, `GetObjectPropDesc`, `GetObjectPropValue`, `GetObjectPropList`.
  - **64 Sony Vendor Extension SDIO (`0x9201..0x9254`)**: `48` backed by dedicated `MrpwSDIO*` classes (`0x9201..0x923a`, `0x9251`) plus **`16` generic `MrpwSDIOPtpOperation` pass-through opcodes** (`0x923b..0x9240`, `0x9243`, `0x9244`, `0x9247..0x9249`, `0x924d`, `0x9250`, `0x9252..0x9254`, all marked `passthrough_flag = 1`).
  - **9 additional compiled-in handlers** in `makeInstance()` not enabled in the default 80-entry table: `0x9208` (`GetAllExtDeviceProp`), `0x920a` (`GetCautionInfo`), `0x920b` (`RequestInhibitReason`), `0x9217`/`0x9218` (`Get`/`ControlFTPJobList`), `0x922a` (`ExecuteEFraming`), and `0x9235..0x9237` (`Control`/`Set`/`GetSynchronizedReleaseInformation`).
- **Multi-instance concurrency (`isMultiInstanceOperation`)**: Bitmask `0x0400800b` relative to base `0x921a` enables concurrent multi-instance wrapping for **`0x921a` (`UploadData`)**, **`0x921b` (`ControlUploadData`)**, **`0x921d` (`DownloadData`)**, **`0x9229` (`UploadPartialData`)**, and **`0x9234` (`UploadFileCheck`)**.
- **PTP tunnel pipe (`libInfraPtpExtCmd.so`)**: Implements `PtpExtCmd::Service` and `PtpExtCmd::Pipe` over vendor opcodes **`0x9280` (`SendExtCommand`)** and **`0x9281` (`GetExtResponse`)**.
- **`+48` XR2 `EVENT_REMOTE_*` events in `appFw.so` (`898` on R6 & A7 V vs `850` on R5)**:
  - **38 `EVENT_REMOTE_S700P_*`** studio broadcast control events (Master/R/B Black, Gain dB, Iris Position, ND Filter / Variable ND, White ATW/BGain/RGain/ColorTemp/ColorTempBalance, AWB Execute/Cancel, Remote View Start).
  - **3 Tally lamps**: `RED_TALLY_LAMP_CONTROL`, `GREEN_TALLY_LAMP_CONTROL`, `YELLOW_TALLY_LAMP_CONTROL`.
  - **7 Cinema/Camera remote controls**: `SHUTTER_SELECT_MODE`, `SHUTTER_CONTINUOUS_ANGLE_NUMBER`, `SHUTTER_CONTINUOUS_SPEED_NUMBER`, `SCENEFILE_STORE`, `RESET_SCENEFILE`, `CALL_SETTING`, `IMAGER_MODE`, `FINDER_DISPLAY_QUALITY`, `MONITOR_DISPLAY_QUALITY`.

---

## 2. Unified `libSysDef.so` inhibition & resource tables

**Direct observation.**

| Symbol (`libSysDef.so`) | A7R VI `1.02` | A7 V `2.00` | A7R V `4.00` | Cross-Body Comparison |
|---|---:|---:|---:|---|
| `DefInh::scm_version` / `DefRsrc::scm_version` | `" 0.21 "` | `" 0.21 "` | `" 0.21 "` | Identical |
| `DefInh::GetFeatureIdMax()` × `GetFactorIdMax()` | `7,744 × 6,110` | `7,744 × 6,110` | `7,744 × 6,110` | Identical (`191` × `u32` words/row) |
| `DefInh::sm_refTbl` (`5,916,416` B) | `47,315,840` bits | `47,315,840` bits | `47,315,840` bits | **`0` bit differences across all 3 cameras** |
| `DefRsrc::scm_refTbl` | `108,676` B | `108,676` B | `108,272` B | **100% identical R6 == A7 V** (`+404` B over R5) |
| `MWF::MwfTbl` (`cate` / `obj` / `pin`) | `33 / 43 / 12` | `33 / 43 / 12` | `33 / 43 / 12` | Identical counts |

This confirms Sony ships a single unified inhibition bit-matrix across both BIONZ XR and BIONZ XR2 camera lines, gating per-body capabilities via BK4 presets, `appFw.so`, and hardware probes rather than compiling distinct `DefInh` matrices per model.

---

## 3. `/system/image.vbf` (`ZSP5000HS` Vision DSP) & major userspace libraries

**Direct observation.**

- **`nflasha3/image.vbf` (`4,604,928` B R6; `4,604,480` B A7 V)**: Loaded by `cpapp-b.bin`'s `VdspDriver` (`pbl_clkctl_vdsp_*`, `scu_clk_enable`, `VdspCNNLsePreCb`/`PostCb`). Contains:
  - Bytes `0x000..0x2FF`: 48-entry ZSP interrupt/exception vector table.
  - Offset `0x300`: VBF payload size descriptor (`0x00463840` on R6 vs `0x00463680` on A7 V, exact `448`-byte delta).
  - Embedded toolchain & runtime strings: **`$ZSPINFO: libzdma.a -m5000hs, ZView-5.22.1-Linux64, 2067 $`**, `VDSP_INIT_START`/`END`, `sendStartupFinish()`, 3D strided ZDMA descriptors (`lp0sc/lp1sc/lp2sc`, `s0..2Stride`/`d0..2Stride`), `HostComm` RPC (`HOSTCOMM_INT_HANDLER`, `ReceiveZmcMessage`), and `DTCM` suspend/resume (`suspendAppDtcm`/`resumeAppDtcm`).
  - `1,095` of `1,124` 4 KiB blocks are identical between R6 and A7 V, with identical string tables.
- **Four remaining multi-megabyte userspace libraries in `nflasha15/lib/`**:
  - `libObj.so` (`3,278,480` B, `601` exported symbols): Sony MWF graphics/UI object engine (`BMP_Create`, `GRM_bitmapCreate`, `ColorImageBuffer_init`, `CameraBackground_init`, `FSS_init`, `MTX_TABLE_COMPRESS_Create`).
  - `libmintx.so` (`2,066,144` B, `8,982` exported symbols): Sony `Mint`/`Ppl`/`Ccl` network, threading, and container middleware.
  - `libInfraCryptCore.so` (`3,390,584` B, `42` exported symbols): Sony `iCrypt`/`SKD` (`SKD_Sign`, `SKD_Verify`, `SKD_Cipher*`, `icc_*`) built over OpenSSL `CRYPTOGAMS`.
  - `libbluetoothdefault_qca.so` (`2,607,072` B, `4,731` exported symbols): Qualcomm Fluoride Bluetooth 5.3 stack supporting SBC, AAC, MP3, aptX, aptX-HD, and BLE.

---

## 4. Lens databases (`lensfile.bin` and `cpapp-b.bin`)

**Direct observation.**

- **`0800_appli/lens/lensfile.bin` (`262,592` B, SHA-256 `49a08398bd47b917...`)**: **100% byte-identical across A7R VI `1.02`, A7 V `2.00`, A7R V `4.00`, and α6700 `2.00`**. Header format: `uint32 count = 57`, followed by `57 × 16`-byte ASCII Sony `VX` lens project codes (`VX8900..VX9202`, including teleconverter combinations suffixed with `8924` [`SEL14TC`] and `8925` [`SEL20TC`]), followed by `57 × uint32` payload byte lengths summing to `260,944` B (`1,144`-byte header + `260,944`-byte payload + `504`-byte tail padding).
- **`cpapp-b.bin` E-mount Lens-ID -> `VX` map**: An identical `29`-entry table (`68`-byte records, duplicated twice in `cpapp-b.bin` on R6, A7 V, and R5) maps legacy numeric E-mount lens IDs `0x001c (28)` through `0x0046 (70)` to `VX8900..VX9202` (`VX8905` appears at both ID `53` and ID `69`).
- **Dynamic lens-ROM architecture**: Modern breathing compensation (`Mount_DividedInfo_BreathingCorrectionData`, `CacheFlashBreathingCorrectionData`) and 2G color-shading tables (`Mount_DividedInfo_ColorShading2GData`) are read directly from attached lenses at mount time rather than stored in a static camera-side lens name list.

---

## Verification & limits

- **Direct observation**: All 80 opcodes, multi-instance bitmask, `EVENT_REMOTE_*` diffs, `DefInh` zero-bit diff, `image.vbf` `ZSP5000HS` strings, library roles, and `lensfile.bin` / `cpapp-b.bin` lens tables were verified directly from local binaries.
- **Unverified**: Lens-specific AF-C continuous-shooting frame-rate cap lists (e.g., `SEL50F18F` dual 20/15 fps notes in Sony documentation) do not appear as plaintext model-name tables in any inspected binary; lens caps appear to be negotiated dynamically via E-mount lens capability descriptors returned over the mount serial bus.
