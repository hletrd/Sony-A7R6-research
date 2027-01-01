# Sony-A7R6-research

Public research into Sony A7R VI (ILCE-7RM6) firmware and A7R V (ILCE-7RM5) feature ports, with the FX3 and A1 II as additional reference platforms. This repository records reproducible methods and observed results.

For the consolidated hardware specification matrix, verified results, refutations, ecosystem status, and open research notes in one place, see **[Consolidated findings and hardware specifications](docs/findings.md)** ([live `WBI2`, 10 PTAs & `flag=0x2` JSON](data/2027-01-02-xr2-wbi2-live-boot-optee-ptas-and-dmm-flag2.json) · [scenarios, False Color & `sabin` JSON](data/2027-01-02-xr2-scenarios-false-color-sabin-and-aux-blobs.json) · [USB-C PD, FCS & streaming JSON](data/2027-01-02-xr2-usb-pd-fcs-adsp-streaming-and-cloud.json) · [A7R V portability JSON](data/2027-01-02-a7rv-feature-portability-static-matrix.json) · [`bonobo.bin` H8S & OSS PCIe/memmap JSON](data/2027-01-01-xr2-bonobo-h8s-and-oss-kernel-pcie-memmap.json) · [`upm.ko` thermals, VDSP & `libmpr` JSON](data/2027-01-01-xr2-upm-thermal-mpr-broadcast-and-display.json) · [4-camera sensor readout & SLVS-EC JSON](data/2027-01-01-four-camera-sensor-readout-and-slvsec.json) · [DmmCfg, Imola3 & DSPs JSON](data/2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.json) · [FM3 MCU, C2PA, AF-C & appFw JSON](data/2027-01-01-xr2-darwin-fm3-c2pa-afc-and-appfw-diff.json) · [sensor modes & timing JSON](data/2027-01-01-xr2-sensor-timing-and-modes.json) · [EL3 DDR, FPGA & TEE JSON](data/2027-01-01-xr2-lowlevel-silicon-and-firmware-internals.json) · [hardware spec JSON](data/2026-12-31-xr2-hardware-spec.json) · [chip architecture JSON](data/2026-12-31-cxd90201-chip-architecture.json) · [core clocks JSON](data/2026-12-31-xr2-core-performance-and-clocks.json) · [RTOS, RAM & teardown JSON](data/2026-12-31-xr2-rtos-ram-and-teardown-synthesis.json)).

## Current status

As of 2027-01-02, Sony lists **4.00** for the A7R V and **1.02** for the A7R VI. The previously measured A7R VI Japanese download matches the local research copy byte for byte. [December 30 follow-up](docs/research/2026-12-29-pal-recording-and-settings.md#december-30-follow-up)

| Target | Result | Evidence |
| --- | --- | --- |
| A7R VI 1.02 | The updated `a7iv` branch decrypted and extracted the official package. Internal model ID `0x50030030` and version `1.02` were verified. | [Offline extraction](docs/research/2026-12-01-r6-decryption-and-english-resources.md#offline-extraction) |
| A7R VI English menu | All 12,830 menu index keys match across EN/JA/ZH/KO resources. Static analysis verified SENSER v2 (RSA-4096 challenge-response, reply type `9`, no v1 fallback) and decoded all 14 regional BK4 presets (`J1`: 1 language; `KR2`/`CN2`: same 7 languages without English). Activation on a region-restricted body remains unverified. | [SENSER v2 and BK4 presets](docs/research/2026-12-30-r6-senser-v2-and-language-lock.md) · [Regional language CSV](data/2026-12-30-r6-regional-languages.csv) |
| A7R VI open gate | Sony lists 16:9 rasters for 8K and 4K recording. Static disassembly proves `IMX01D` defines hardware 3:2 Open Gate modes (`4980×3320` up to `59.96p`: `8.56 ms` 14-bit / `18.64 ms` 16-bit Dual Gain, plus `94.08p` `0xc202`) and `av-cam.bin` (`enc/llvc_enc_state.cpp`) includes `4992×3328` (3:2) X-OCN/LLVC, while `libmpr.so` `_ZN3mpr16g_videoParamCombE` (22 entries) gates recording to 16:9/DCI/4:3 with zero 3:2 entries. Stock or runtime 3:2 Open Gate recording remains unverified. | [IMX01D vs IMX910 modes & LLVC](docs/research/2027-01-01-xr2-imx01d-vs-imx910-hardware-sensor-modes-and-llvc.md) · [BKIDs and XR2 rasters](docs/research/2026-12-30-r6-r5-feature-gates-and-rasters.md) |
| BIONZ XR2 comparison | Complete static reverse engineering of `CXD90201` across A7R VI `1.02`, A7 V `2.00`, A7R V `4.00`, α6700 `2.00`, and FX5 kernel OSS verified: all **190 hardware sensor modes** (`INCK=72 MHz`, 0.00–0.18 ms lab agreement: `IMX01D` 72 modes / 6 rows/H, 66.5 MP `14.05 ms` 12-bit / `19.63 ms` 14-bit — 5.12× faster than R5 `IMX451`'s `100.50 ms` — `37.32 ms` 16-bit DG, 8.2K `13.66 ms`, FF 4K `7.22`/`15.72 ms`; `IMX910` 50 modes / 4 rows/H; `IMX451` 37 modes / 1 row/H; `IMX684` 31 modes / 1 row/H) and `ArgoSlvsecDriver` (8 lanes, 3 gears); all **8 `DmmCfg.bin` maps** (`flag=0x2` resolved as secondary memory-bank domain), `memmap-{3G,4G,6G,8G}.dtsi`, and `bl31.dec` EL3 **6 vs 4 active LPDDR5 channels**; Sony + Socionext `pcie-lin.c` Gen4 (`16 GT/s`, runtime `x1/x2/x4` width switching, `64 KiB` DWC PHY SRAM loader, `nvme.ko max_host_mem_size_mb=0`); live LZ77-inflated `WBI2` forensics (`510`/`515` `dmesg`, **49 live modules**, `ALFReD`, `LIRO rev: IPSX64`, `11` AES-XTS `cnflasha*` partitions, `UPM` `sram1@0xFD008000` + hardware **FCS MMIO `0xfc5e5410..5530`**); all **10 OP-TEE PTAs** (`crypt_emmc.pta` `7e592a35-...` matched to `crypto-emmc-init.ko`, `bam.pta`, `otp.pta`, `crypto_ram.pta`, `icrypt_keymng.pta`) + Secure World MMU map + `ASBI` `.drf`; every secondary core identified (`Imola3` 3-core MIPS32, `ZSP5000HS` `HLG_VDSP` `CnnLse`, `Fusion F1` + `XOS` Audio DSPs, FM3 Cortex-M3 `darwin_core.bin`, Renesas `H8S/2600` `bonobo.bin` with `7/7` checksums, dual `CA7_2` `subcpu2.bin`, TOPPERS/FMP, MachXO3L IBIS FPGA, `CYPM1321` PD flash PDOs `5V/500mA` & `9V/1.67A`, `wole_app.dec`); R6-only **22-symbol False Color VDF pipeline** in `AVBB_SCN_START_PANELEVF.so`, `34/36` 4-camera identical `sabin/` archive, GStreamer HEVC SRT/RTMP + `4K 30p` UVC + AWS IPF CA bundle, R6 `upm.ko` **29 sensors** & **10-tier thermal power load**, and **30-feature A7R V `4.00` portability matrix** (`14` Tier-1 hooks, `4` Tier-2, `12` Tier-3 hardware-blocked). | [Consolidated findings](docs/findings.md) · [Live `WBI2`, 10 PTAs & `flag=0x2`](docs/research/2027-01-02-xr2-wbi2-live-boot-optee-ptas-and-dmm-flag2.md) · [Scenarios, False Color & `sabin/`](docs/research/2027-01-02-xr2-scenarios-false-color-sabin-and-aux-blobs.md) · [USB-C PD, FCS & streaming](docs/research/2027-01-02-xr2-usb-pd-fcs-adsp-streaming-and-cloud.md) · [A7R V portability matrix](docs/research/2027-01-02-a7rv-feature-portability-static-matrix.md) · [`bonobo.bin` H8S & OSS PCIe/memmap](docs/research/2027-01-01-xr2-bonobo-h8s-and-oss-kernel-pcie-memmap.md) · [`upm.ko` thermals, VDSP & `libmpr`](docs/research/2027-01-01-xr2-upm-thermal-mpr-broadcast-and-display.md) · [4-camera readout & SLVS-EC](docs/research/2027-01-01-four-camera-sensor-readout-slvsec-and-2pd.md) · [`DmmCfg`, `Imola3` & DSPs](docs/research/2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.md) · [FM3 MCU, C2PA, AF-C & `appFw`](docs/research/2027-01-01-xr2-darwin-fm3-c2pa-afc-and-appfw-diff.md) · [IMX01D vs IMX910 modes](docs/research/2027-01-01-xr2-imx01d-vs-imx910-hardware-sensor-modes-and-llvc.md) · [EL3 DDR, IBIS FPGA & TEE](docs/research/2027-01-01-xr2-ddr-channels-ibis-fpga-subcpu2-and-tee-internals.md) · [RTOS, RAM & teardowns](docs/research/2026-12-31-xr2-rtos-ram-architecture-and-teardowns.md) · [Core specs & live clocks](docs/research/2026-12-31-xr2-core-performance-clocks-and-wbi-telemetry.md) · [CXD90201 internals](docs/research/2026-12-31-cxd90201-soc-internals-and-board-chips.md) |
| A7R V 4.00 | Decryption with `CXD90057_k8` and file extraction succeeded. Internal model ID `0x11030080` and version `4.00` were verified. | [Offline validation](docs/research/2026-11-05-fwtool-a7iv.md) |
| A7R V video experiments | A PAL tester recorded 3840 × 2560 at 50p on 4.00 with intermittent activation and visible stretching. Earlier tests cover 23.98p, 25p, 59.94p, Big 6, and de-squeeze. | [50p evidence](docs/research/2026-12-29-pal-recording-and-settings.md#pal-50p-on-the-a7r-v) · [Earlier reports](docs/research/2026-12-26-a7rv-public-feature-status.md) |
| RAW decoding | DNGLab 0.9.0 decoded all 21 public ARWs and preserved pixel checksums through DNG conversion; Core Image rendered all 21 pairs on macOS 27.2.1. Open-source ARW 6.0 ("Compressed RAW 2", TIFF compression `32766`) decoders merged in December (`inexin/Egami#632` implementing SMPTE RDD 34:2015 LLVC, `NarrativeApp/LibRaw#7` on 0.22.3) corroborate XR2's internal `STILL_RAW_FORMAT_XOCN` / `LLVC` pipeline. | [Decoder comparison](docs/research/2026-12-29-raw-decoding.md) · [External ARW 6.0 audit](docs/research/2026-12-30-external-repos-and-r6-cross-verification.md#open-source-arw-60-lens-correction-and-tooling-ecosystem) |
| Camera control and settings | Sony's Camera Remote SDK supports both models. Camset 0.7.5 ships an R5 4.00 definition and has no R6 definition. | [SDK support](docs/research/2026-12-26-a7rv-a7rvi-comparison.md#raw-software-and-camera-control) · [Camset check](docs/research/2026-12-29-pal-recording-and-settings.md#december-30-follow-up) |
| A7 IV video and stills experiments | Public hardware reports cover 29.97p open gate, 5.8K-oversampled 4K 50p, RAW video, USB-C SSD recording, and faster electronic-shutter bursts. These results apply to the cited ILCE-7M4 builds. | [December 26 review](docs/research/2026-12-26-a7-iv-public-feature-status.md) |
| Sony LUT Camera | Direct installation on A7R V or A7R VI is unverified. The project reports A6300 validation. | [LUT applicability](docs/research/2026-11-05-sony-lut-camera.md) |

## Research records

### Consolidated dossier and reference index

- **[Consolidated findings, hardware specifications, and research notes](docs/findings.md)** · [Hardware spec JSON](data/2026-12-31-xr2-hardware-spec.json)
- [External sources and public evidence log](docs/sources.md)
- [Firmware identification metadata](data/firmware-manifest.json)
- [Repository instructions](AGENTS.md)

### BIONZ XR2 (`CXD90201`) silicon, sensors, clocks, RTOS, RAM, and security (Dec 30–Jan 2)

- [BIONZ XR2 (`CXD90201`) live `WBI2` RAM forensics, `initrd` early-boot chain, 10 OP-TEE PTAs, `ASBI` `.drf` envelopes, and `DmmCfg.bin` `flag=0x2` resolution](docs/research/2027-01-02-xr2-wbi2-live-boot-optee-ptas-and-dmm-flag2.md) · [Live `WBI2`, 10 PTAs, and `flag=0x2` JSON](data/2027-01-02-xr2-wbi2-live-boot-optee-ptas-and-dmm-flag2.json)
- [BIONZ XR2 (`CXD90201`) hardware scenario modules, R6-exclusive False Color VDF pipeline, 36-file `sabin/` ISP/AI audit, and auxiliary firmware blobs](docs/research/2027-01-02-xr2-scenarios-false-color-sabin-and-aux-blobs.md) · [Scenarios, False Color, `sabin/`, and aux blobs JSON](data/2027-01-02-xr2-scenarios-false-color-sabin-and-aux-blobs.json)
- [BIONZ XR2 (`CXD90201`) USB-C PD (`CYPM1321-97BZXI` PDOs), `upm.ko` hardware FCS MMIO, `adsp.ko` / `AUDIO_DSP1`, and GStreamer streaming, UVC, MFi, and AWS cloud stack](docs/research/2027-01-02-xr2-usb-pd-fcs-adsp-streaming-and-cloud.md) · [USB-C PD, FCS MMIO, `adsp`, and streaming JSON](data/2027-01-02-xr2-usb-pd-fcs-adsp-streaming-and-cloud.json)
- [Sony A7R V (`ILCE-7RM5` 4.00) static feature-portability feasibility matrix (A7R VI, A7 V, FX3, and A1 II reference platforms)](docs/research/2027-01-02-a7rv-feature-portability-static-matrix.md) · [A7R V feature-portability matrix JSON](data/2027-01-02-a7rv-feature-portability-static-matrix.json)
- [`bonobo.bin` Renesas H8S/2600 CMR/IBIS DSP identification and `CXD90201` OSS Linux 5.15.179 PCIe Gen4 and memory-map architecture](docs/research/2027-01-01-xr2-bonobo-h8s-and-oss-kernel-pcie-memmap.md) · [`bonobo.bin` H8S and OSS PCIe/memmap JSON](data/2027-01-01-xr2-bonobo-h8s-and-oss-kernel-pcie-memmap.json)
- [BIONZ XR2 (`CXD90201`) `upm.ko` 29-sensor thermal governor, `HLG_VDSP` `CnnLse` role, `libmpr.so` broadcast/32-bit float audio, display/HDMI 8K 120Hz, and package audit](docs/research/2027-01-01-xr2-upm-thermal-mpr-broadcast-and-display.md) · [`upm.ko` thermals, VDSP, `libmpr`, and display JSON](data/2027-01-01-xr2-upm-thermal-mpr-broadcast-and-display.json)
- [Four-camera sensor readout comparison (`IMX01D`, `IMX910`, `IMX451`, `IMX684`), SLVS-EC M-PHY, and 2PD architecture](docs/research/2027-01-01-four-camera-sensor-readout-slvsec-and-2pd.md) · [Four-camera sensor readout and SLVS-EC JSON](data/2027-01-01-four-camera-sensor-readout-and-slvsec.json)
- [Four-camera `DmmCfg.bin` DRAM architecture, 3-core MIPS32 `Imola3` VCD, `Fusion F1` Audio DSPs, `ZSP5000HS` Vision DSP, and auxiliary subsystems](docs/research/2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.md) · [DmmCfg, Imola3, DSPs, and auxiliary subsystems JSON](data/2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.json)
- [`darwin_core.bin` FM3 Cortex-M3 identification, C2PA/OP-TEE signing stack, AF-C 120fps judger, and `appFw.so` R6 vs A7 V diff](docs/research/2027-01-01-xr2-darwin-fm3-c2pa-afc-and-appfw-diff.md) · [FM3 MCU, C2PA, AF-C, and appFw diff JSON](data/2027-01-01-xr2-darwin-fm3-c2pa-afc-and-appfw-diff.json)
- [BIONZ XR2 (`CXD90201`) `IMX01D` vs `IMX910` hardware sensor drive modes, readout timing, Dual Gain, and LLVC gating](docs/research/2027-01-01-xr2-imx01d-vs-imx910-hardware-sensor-modes-and-llvc.md) · [Sensor timing and modes JSON](data/2027-01-01-xr2-sensor-timing-and-modes.json)
- [BIONZ XR2 (`CXD90201`) EL3 LPDDR5 channels, R6 IBIS FPGA (`pwm_fpga.bit`), `CA7_2` SubCPU2, TOPPERS/FMP, OP-TEE, and board MCUs](docs/research/2027-01-01-xr2-ddr-channels-ibis-fpga-subcpu2-and-tee-internals.md) · [Low-level silicon and firmware internals JSON](data/2027-01-01-xr2-lowlevel-silicon-and-firmware-internals.json)
- [BIONZ XR2 (`CXD90201`) RTOS evolution, physical RAM architecture, and teardown cross-verification](docs/research/2026-12-31-xr2-rtos-ram-architecture-and-teardowns.md) · [RTOS, RAM, and teardown JSON](data/2026-12-31-xr2-rtos-ram-and-teardown-synthesis.json)
- [BIONZ XR2 (`CXD90201`) core architecture, live WBI2 clock measurements, DFS, and subsystem throughput](docs/research/2026-12-31-xr2-core-performance-clocks-and-wbi-telemetry.md) · [Core performance and clocks JSON](data/2026-12-31-xr2-core-performance-and-clocks.json)
- [CXD90201 silicon internals, coprocessor topology, and board-level chips](docs/research/2026-12-31-cxd90201-soc-internals-and-board-chips.md) · [Chip architecture JSON](data/2026-12-31-cxd90201-chip-architecture.json)
- [External BIONZ XR2 research audit and A7R VI binary cross-verification](docs/research/2026-12-30-external-repos-and-r6-cross-verification.md) · [XR2 subsystems and cross-verification JSON](data/2026-12-30-xr2-subsystems-and-cross-verification.json)
- [BIONZ XR2 peripheral drivers, connectivity, R6-only libraries, and WBI2 layout](docs/research/2026-12-30-xr2-peripherals-connectivity-and-wbi.md)
- [BIONZ XR2 sensor chip identifiers, readout modes, E-mount telemetry, and UXC UI diff](docs/research/2026-12-30-xr2-sensors-and-ui-diff.md) · [Sensor and UI JSON](data/2026-12-30-xr2-sensor-modes.json)
- [BIONZ XR2 Vivante NPU models, neural archives, and flash storage layout](docs/research/2026-12-30-xr2-npu-models-and-storage.md) · [VPMN models JSON](data/2026-12-30-xr2-vpmn-models.json)
- [A7R VI SENSER v2 authentication and regional BK4 language presets](docs/research/2026-12-30-r6-senser-v2-and-language-lock.md) · [14 regional presets CSV](data/2026-12-30-r6-regional-languages.csv)
- [BIONZ XR2 Linux 5.15.179 kernel diff, DTB hardware, and TEE architecture](docs/research/2026-12-30-bionz-xr2-security-and-kernel-diff.md)

### RAW decoding, video rasters, and cross-body comparisons (Dec 26–30)

- [A7R VI and A7R V BKID mappings, XR2 X-OCN rasters, and lens tables](docs/research/2026-12-30-r6-r5-feature-gates-and-rasters.md) · [BKID and raster JSON](data/2026-12-30-r6-r5-bkid-comparison.json)
- [A7R V and VI RAW decoding and DNG conversion](docs/research/2026-12-29-raw-decoding.md) · [21 file decode CSV](data/2026-12-29-dnglab-decode.csv)
- [A7R V PAL 50p footage, HEVC limits, and A7R VI settings](docs/research/2026-12-29-pal-recording-and-settings.md)
- [A7R V and VI settings evidence, AF-C lens limits, and RAW dimensions](docs/research/2026-12-26-settings-bursts-and-raw.md) · [DNGLab geometry CSV](data/2026-12-26-dnglab-geometry.csv)
- [A7R V and A7R VI firmware, shooting, and software comparison](docs/research/2026-12-26-a7rv-a7rvi-comparison.md)
- [A7R V 59.94p open gate and custom firmware](docs/research/2026-12-26-a7rv-public-feature-status.md)
- [A7 IV open gate, RAW video, and burst tests](docs/research/2026-12-26-a7-iv-public-feature-status.md)

### Baseline decryption, regional languages, and reference platforms (Nov 5–Dec 21)

- [A7R VI public status on December 21](docs/research/2026-12-21-r6-public-status.md)
- [A7R VI CAMSET and language support](docs/research/2026-12-09-r6-camset-and-pmca-review.md)
- [Regional firmware and menu resource coverage](docs/research/2026-12-07-regional-menu-resource-coverage.md)
- [BIONZ XR2 cameras and menu language evidence](docs/research/2026-12-07-bionz-xr2-and-language-comparison.md)
- [A7R VI 1.02 decryption and English resources](docs/research/2026-12-01-r6-decryption-and-english-resources.md)
- [A7R VI 1.02 release and static analysis](docs/research/2026-11-25-r6-firmware-1.02.md)
- [R6 firmware access and English-menu status](docs/research/2026-11-16-r6-access-and-language-status.md)
- [FX3-related components found in R5 firmware](docs/research/2026-11-16-r5-fx3-static-audit.md) · [R5/FX3 static audit JSON](data/2026-11-16-r5-fx3-static-audit.json)
- [A7R V feature-port candidates](docs/research/2026-11-05-a7rv-feature-port-candidates.md)
- [fwtool a7iv validation](docs/research/2026-11-05-fwtool-a7iv.md)
- [Sony LUT Camera applicability](docs/research/2026-11-05-sony-lut-camera.md)

## Daily public-source review

The mac0 user crontab runs the review script once a day at 09:00 KST. It checks Sony's firmware listing, the tracked GitHub issues and releases, the Camset definitions directory, and recent GitHub activity for `ILCE-7RM6`. Dated Markdown summaries go to `sony-camera/artifacts/daily-r6-review/` in the companion workspace. The reports record source failures and leave interpretation of new claims to research review. [Review script](tools/daily_r6_review.py)

## Local analysis

Original firmware and extracted files are excluded from this repository. Identify inputs by their recorded filenames, sizes, and SHA-256 hashes. Use the recorded tool commits and generate outputs in a separate directory.

```sh
git clone https://github.com/hletrd/Sony-A7R6-research.git
cd Sony-A7R6-research
```

## Official references

- [Sony A7R V 4.00 release information](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm5/software/00292267)
- [Sony A7R VI 1.02 release information](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/software/00413269)
