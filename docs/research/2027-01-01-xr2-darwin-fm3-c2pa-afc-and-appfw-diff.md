# `darwin_core.bin` FM3 Cortex-M3 identification, C2PA/OP-TEE signing stack, AF-C 120fps judger, and `appFw.so` R6 vs A7 V diff

Date: 2027-01-01  
Status: **Direct observation** (static Thumb-2/AArch64 disassembly, ELF/SHDR header parsing, and symbol/string diffing across A7R VI `1.02`, A7 V `2.00`, A7R V `4.00`, and α6700 `2.00`)  
Structured dataset: [2027-01-01-xr2-darwin-fm3-c2pa-afc-and-appfw-diff.json](../../data/2027-01-01-xr2-darwin-fm3-c2pa-afc-and-appfw-diff.json)

## Summary

Four system-level and userspace static audits close the Frontcon MCU vendor question and map BIONZ XR2's cryptographic provenance, high-speed AF-C scheduling, and model-differentiating application features:

1. **`darwin_core.bin` Frontcon MCU identified as Fujitsu/Spansion/Cypress/Infineon FM3 (ARM Cortex-M3)**: Decoding genuine `LDR [PC, #imm]` literal pools across all four cameras recovers an identical FM3 peripheral register map — including **FM3-exclusive GPIO at `0x40033000..0x40033600`** (relocated to `0x40063000` on FM4), ARM Cortex-M3 bit-band aliases (`0x42660000..0x4266c000`, `0x42c00000`), and **exact 48 external IRQs (`IRQ 0..47`)** in `vt@0x100` (vs 128 on FM4 and 32 on FM0+). R6 uniquely adds SMBus PEC verification, I2C battery authentication (`auth? %d`), and DC internal-resistance / RC-curve battery telemetry (`VURST`, `RAC`, `Vu_dc_*`, `RC CURVE TABLE`), while A7 V retains multi-battery switch routines (`MChg CompBatSw`).
2. **OP-TEE TA (`6c7aaf8c-3f49-4ef6-46ca-c3fed576e62a.ta`) and `libmpr.so` C2PA/SSIG signing architecture**: The XR2-only OP-TEE Trusted Application (`101,504` B, absent on R5 and α6700) is an **unencrypted, RSA-3072 PKCS#1 PSS SHA-256 signed (`OTSH`, `img_type=1`, `algo=0x70414930`) AArch64 ELF** whose `101,048`-byte ELF payload is **100% byte-identical** across R6 and both A7 V copies (differing solely in the 384-byte randomized PSS signature). `libmpr.so` implements `(C2PA+SSIG)` using `ecdsa-with-SHA256`, `TrustTime`, and JUMBF (`c2pa.hash.data`, `c2pa.hash.bmff.v3`, `sony.cert_sony_1`) across Still JPEG/RAW, HEIF, and chunk-hashed MP4 movies.
3. **AF-C 120fps AI judger & `LiroSeq` custom FPS checks**: R6 `cpapp-b.bin` adds an R6-exclusive 120fps keypoint/AED execution judger (`0x0b368d5a`, capping 120fps AED-only inference at `region_num < 4`) alongside `LiroSeq` custom electronic shutter tiers (`customFps_Elec_{HiPlus,Hi,Mid,Lo}` at `0x0b4768b6`). `0800_appli/lens/lensfile.bin` (`262,592` B, `57` `VX89xx` lens profiles) and all 7 electronic-shutter sound assets (`10/20/60fps` `KaSha`) remain 100% byte-identical across compared bodies.
4. **`appFw.so` R6 vs A7 V feature matrix**: Both XR2 bodies share identical 48 `PRM_FEATURE_MANAGER_*` flags (`+5` over R5's 43), while symbol/string diffing surfaces **86 R6-only** vs **22 A7 V-only** identifiers — proving R6 ships **40 Memory Recall slots** (vs 12 on A7 V), **button backlight control** (`set_btn_backlight_status`), **Bright Focus / Bright Monitoring** with dedicated AF area & brightness settings, **Composite RAW HDR Display**, **Step Crop**, **Live-View Power Limit (EVF/LCD)**, **8K UHD/DCI 240Hz Auto Framing v2**, and **Zoom Assist / Ring Zoom** controls, whereas A7 V builds from `infra_wrapper_imaging_argo_rs_branch.cpp`.

## `darwin_core.bin`: Fujitsu/Spansion/Cypress/Infineon FM3 Cortex-M3 proof

**Direct observation.** Filtering `darwin_core.bin` strictly to literal-pool targets loaded by 16-bit `LDR Rt, [PC, #imm8*4]` and 32-bit `LDR.W Rt, [PC, #±imm12]` instructions eliminates instruction-stream false positives and exposes the exact microcontroller memory map across all four cameras:

| Hardware signature | Observed across R6 / A7 V / R5 / α6700 | Silicon family attribution |
| --- | --- | --- |
| Initial SP (`vt@0x000[0]`) | `0x200026d0` (identical on all 4 cameras) | Cortex-M SRAM @ `0x20000000` |
| External IRQ count (`vt@0x100`) | **Exactly `48` valid external IRQs (`IRQ 0..47`)** on all 4 cameras | **FM3 (`MB9Bxxx`/`MB9Axxx`)** = 48 IRQs (FM4 = 128; FM0+ = 32) |
| GPIO peripheral base & bit-band | **`0x40033000..0x40033600`** (`PFR/PCR/DDR/PDIR/PDOR/EPFR`) + Cortex-M3 bit-band `0x42660000..0x4266c000` | **FM3-exclusive** (FM4 relocated GPIO to `0x40063000`) |
| Core APB/AHB peripherals | `0x40010000` CRG, `0x40011000` HW WDT, `0x40015000` Dual Timer, `0x40023000` QPRC/PPG, `0x40025000` Base Timers `BT0..15` (stride `0x40`/`0x200`), `0x40027000` ADC0, `0x4002e000` CR Trim, `0x4002f000` Flash I/F, `0x40030000` EXTI, `0x40031000` INTREQ, `0x40035000/0x40035800` LVD/Deep Standby, `0x40038100..0x40038500` MFS1..5, `0x40039000` CRC, `0x4003b000` RTC, `0x40060000` DMAC (`0x42c00000` bit-band) | 1:1 match to Cypress/Infineon/Fujitsu FM3 peripheral memory map |
| NVIC / SCB (`PPB`) | `0xe000e100/e104` (`ISER0/1`), `0xe000e180/e184` (`ICER0/1`), `0xe000ed04/0c/10/22` | Standard ARM Cortex-M3 (`<= 64` IRQs) |

The exact FM3 sub-part marking (e.g., `MB9BFxxx` vs `MB9AFxxx` package/flash tier; image sizes span `230–242 KiB`) remains **Unverified** without physical PCB inspection.

### R6 vs A7 V `darwin_core.bin` functional divergence

**Direct observation.** R6 (`242,048` B) vs A7 V (`233,608` B) adds an R6-only SMBus/battery telemetry and authentication layer (`Check PEC [FALSE]`, `[i2c_async_ERROR]size %d err %d auth? %d`, `BAT[%d] VURST(%d),RAC(%d)`, `Vu_dc_now/Ittl_dc_now/Vu_dc_end/Vu_dc_pre`, `RC CURVE TABLE is NULL`, `Passthorough set:%d`, `Custom Start %d`, `sio_err[ast-sync]:%x`), pairing with R6's Linux-side NIST P-256 `libInfraBattAuth.so`. Conversely, A7 V retains `MChg CompBatSw:%d`, `MChg ReqBatSw:%d`, and `MChg reset discharge`.

## OP-TEE TA and C2PA/SSIG signing architecture

**Direct observation.**

- **OP-TEE Trusted Application (`lib/ta/6c7aaf8c-3f49-4ef6-46ca-c3fed576e62a.ta`)**: Present on both XR2 cameras (`101,504` B) and absent on A7R V and α6700. Parsing the OP-TEE `shdr` (`0x4f545348` / `OTSH`) confirms `img_type = 1` (`SHDR_BOOTSTRAP_TA`, signed and unencrypted), `algo = 0x70414930` (`TEE_ALG_RSASSA_PKCS1_PSS_MGF1_SHA256`), `hash_sz = 32` B, and `sig_sz = 384` B (**RSA-3072**). At offset `456`, the `101,048`-byte AArch64 ELF (`EM_AARCH64`, `ET_DYN`, `.ta_head` 32 B, linking GlobalPlatform `TEE_BigInt*` MPI math primitives) is **100% byte-identical** across R6 (`nflasha15`), A7 V (`nflasha15`), and A7 V (`nflasha1` updater); the only 384 differing bytes (`52..435`) are the randomized RSA-PSS signature salt.
- **In-camera C2PA + SSIG (`libmpr.so`)**: Present across R6 (`4.76 MiB`), A7 V (`4.76 MiB`), R5 (`3.54 MiB`), and α6700 (`3.18 MiB`), with XR2 expanding C2PA/JUMBF strings (`425` vs `395` on R5 / `266` on α6700). `C2PABase.cpp`, `InfraC2PA.cpp`, `HEIFCoreIC::createUUIDJumbf`, and `libMp4Signature::{CreateMp4C2pa, CreateMp4Ssig, CalcChunkHashes}` construct `(C2PA+SSIG)` provenance manifests using `ecdsa-with-SHA256`, `TrustTime`, `LICENSE_TYPE`, and JUMBF assertions (`/c2pa.assertions/c2pa.hash.data`, `/c2pa.assertions/c2pa.hash.bmff.v3`, `/sony.indv_aut.v1/sony.cert_sony_1`) across Still JPEG/RAW (`MPR_RAW_JUMBF_RSV`), HEIF, and MP4 movies (including proxy UUIDs).
- **Network TLS trust anchors (`share/network/cert/`)**: Six X.509 roots ship on R6: five `Starfield Services Root Certificate Authority - G2` (`2009–2037`, for `HTTPS_AUTH`, `IPF_{CON,MQTT,WEBRTC,WEB}`) and one `GlobalSign Root CA` (`1998–2028`, `RTMPcert.pem`), verified via `libCertificateManager.so` (OCSP + CRL + ECDHE-ECDSA/RSA AES-GCM/CCM) and `libInfraCertificate.so`.

## AF-C 120fps AI judger, `LiroSeq` FPS checks, and `lensfile.bin`

**Direct observation.**

- **R6-exclusive 120fps AI execution judger (`cpapp-b.bin` `0x0b368d5a`)**: R6 adds `[KeypointAdamExecuteJudger]` and `isAdamCmd120fps()` checks absent on A7 V. Disassembly at `0x0b368d7a` (`cmp r5, #4; blo 0xb369016`) confirms 120fps AI execution is permitted when the job uses AED-only inference with **`region_num <= 3`** (logging `isAdamCmd120fps() ip only AED.but region_num(%d) over %d` when `>= 4`, or `ip include other AED` when non-AED IPs are active).
- **`LiroSeq` custom electronic burst tiers (`0x0b4768b6`)**: Validates four independent electronic continuous-shooting rate parameters (`customFps_Elec_HiPlus`, `customFps_Elec_Hi`, `customFps_Elec_Mid`, `customFps_Elec_Lo`) alongside `StateMonitoring60fps` / `isShutCycl60fpsOrLess`.
- **Shared assets ruled out as per-body cap tables**: `0800_appli/lens/lensfile.bin` (`262,592` B, `sha256=49a08398bd47b917...`, `57` `VX89xx` lens IDs) is **100% byte-identical across all four cameras** (R6, A7 V, R5, α6700), and all 7 electronic-shutter `KaSha` audio assets (`10/20/60fps`) are identical between R6 and A7 V. The runtime source of lens-specific AF-C burst caps (e.g., `SEL50F18F`) remains **Unverified** (likely negotiated over the live E-mount lens protocol rather than a static body-side file).

## `appFw.so` and `kemco.txt` feature divergence (R6 vs A7 V)

**Direct observation.** Both R6 and A7 V expose the exact same **48** `PRM_FEATURE_MANAGER_*` strings (`+5` over R5's 43: `battery_type`, `exclusive_drive_mode_exclusion_by_mecha_shutter`, `exclusive_movie_steadyshot_active_when_movie_file_format_8k`, `fixed_lens_optical_zoom`, and `manual_zoom_lens_preset_focus_support_from_body`). Full symbol/identifier diffing of `appFw.so` isolates **86 R6-only** vs **22 A7 V-only** identifiers:

| Feature / Subsystem | A7R VI (`ILCE-7RM6` 1.02) | A7 V (`ILCE-7M5` 2.00) | Direct evidence in `appFw.so` / `kemco.txt` |
| --- | --- | --- | --- |
| Memory Recall slots | **40** (`convert_to_setting_memory_recall_40`) | **12** (`convert_to_setting_memory_recall_12`) | `model::convert_to_mr_mode_{40,12}` |
| Illuminated button backlight | **Supported** | Absent | `infra_wrapper_indicator::detail::set_btn_backlight_status` |
| Bright Focus / Bright Monitoring | **Expanded** (AF area + brightness + status notify) | Absent | `PID_SET_BRIGHT_FOCUS`, `setting_bright_monitoring_{af_area,brightness}_t` |
| Composite RAW HDR display | **Present** | Absent | `m_compraw_hdr_display_msg` |
| Step Crop | **Present** | Absent | `m_step_crop_msg` |
| Live-View Power Limit | **EVF & LCD controls** | Absent | `LV_POWER_LIMIT_ON_EVF`, `LV_POWER_LIMIT_ON_LCD`, `m_lv_power_limit` |
| Shooting Timing Pre-Notification | **Present** | Absent | `m_shooting_timing_pre_notification_mode_msg` |
| Auto Framing / E-Framing format | **v2** (adds `7680×4320`, `8192×4320`, `100/120/200/240 Hz`) | Legacy `vef_set_eframing_output` | `vef_set_eframing_format_v2`, `INFRABB_VEF_MOV_SIZE_8192_4320` |
| Zoom Assist & Lens Ring Zoom | **Direct `_i` wrappers + pos/state notifies** | Legacy `detail::set_zoom_assist_*` | `set_ring_zoom_mode_i`, `setting_lens_ring_setup_t` |
| Source branch marker | Mainline `infra_wrapper_imaging.cpp` | `infra_wrapper_imaging_argo_rs_branch.cpp` | Embedded `__FILE__` strings |
| Kernel `kemco.txt` NMI flag | Omits `irqchip.gicv3_pseudo_nmi=1` (`2,472` B) | Includes `irqchip.gicv3_pseudo_nmi=1` (`2,369` B) | Matches Linux 5.15.179 OSS `CONFIG_ARM64_PSEUDO_NMI` diff |
