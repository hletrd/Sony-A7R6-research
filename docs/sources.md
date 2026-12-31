# External sources

These research candidates were collected on 2026-11-05. Their target cameras and features do not establish A7R VI compatibility. Each repository is managed as a Git submodule in the local source collection. Public research records identify the reviewed commit and its applicability.

| Repository | Research use |
| --- | --- |
| [ma1co/Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE) | Sony camera communication and PMCA implementations |
| [masterflai/pmca-re-reloaded](https://github.com/masterflai/pmca-re-reloaded) | PMCA tooling reimplementation |
| [voxivoid/recipe-lab-sony-pmca](https://github.com/voxivoid/recipe-lab-sony-pmca) | PMCA application source |
| [Hearts-Ace/sony-a7r5-custom-firmware](https://github.com/Hearts-Ace/sony-a7r5-custom-firmware) | A7R V modification research |
| [Erlla/sony-a7m4-custom-firmware](https://github.com/Erlla/sony-a7m4-custom-firmware) | A7 IV modification research |
| [YuuLuo/a7c2-camera-tools](https://github.com/YuuLuo/a7c2-camera-tools) | A7C II tooling |
| [DavidBuchanan314/ILCE-7M4-RE](https://github.com/DavidBuchanan314/ILCE-7M4-RE) | A7 IV hardware and firmware analysis |
| [QAQLeonard/a7c2-fl23-research](https://github.com/QAQLeonard/a7c2-fl23-research) | A7C II FL2/FL3 research |
| [q19032/Sony-firmware-unpacker](https://github.com/q19032/Sony-firmware-unpacker) | Sony firmware extraction implementation |
| [DavidBuchanan314/Sony-ILCE-7M4-Linux](https://github.com/DavidBuchanan314/Sony-ILCE-7M4-Linux) | A7 IV Linux source |
| [DavidBuchanan314/fwtool.py, a7iv](https://github.com/DavidBuchanan314/fwtool.py/tree/a7iv) | Firmware extraction tool used in validation |
| [EnglandLobster/sony-lut-camera](https://github.com/EnglandLobster/sony-lut-camera) | LUT processing in older Android/PMCA environments |

The source collection was refreshed on 2026-11-25. See the [A7R VI 1.02 follow-up](research/2026-11-25-r6-firmware-1.02.md), [fwtool experiment](research/2026-11-05-fwtool-a7iv.md), and [LUT applicability review](research/2026-11-05-sony-lut-camera.md) for the specific revisions and behavior checked.

## Public evidence reviewed on December 26

| Source | Coverage |
| --- | --- |
| [Arcane Lantern A7R V kit](https://github.com/ArcaneLantern/a7rv-open-gate-test) and [unified catalogue](https://github.com/ArcaneLantern/arcane-lantern-patch-kit) | R5 hardware reports and emulator records. The reviewed catalogues have no R6 profile. |
| [ArakiW A7R V source](https://github.com/ArakiW/sony-a7r5-custom-firmware) | R5 computational stills and monitoring features, with author-reported camera results. |
| [Yangzhihong23 A7R VI notes](https://github.com/Yangzhihong23/a7rvi-firmware-notes) | Independent static and emulator evidence about R6 1.02 lens, burst, AF, and storage behavior. |
| [Camset](https://github.com/camset-dev/camset) | Model- and firmware-specific settings coverage, with proofs for selected R5 settings. |
| [CineD camera database](https://www.cined.com/camera-database/) and [Atomos camera compatibility](https://www.atomos.com/compatible-cameras/) | Measured video timings and recorder-side RAW modes for both bodies. |

The [December 26 comparison](research/2026-12-26-a7rv-a7rvi-comparison.md) identifies pinned revisions, firmware versions, and outstanding checks.

## Public evidence reviewed on December 30

| Source | Coverage |
| --- | --- |
| [Yangzhihong23/a7rvi-firmware-notes](https://github.com/Yangzhihong23/a7rvi-firmware-notes) (`f2ebf447`) | Independent R6 1.02 `cpapp-b.bin` and BK4 notes; `cpapp-b.bin` burst/AF/AED checks verified, while the working CFexpress PCIe interpretation of `BK4 0x00280030` was refuted via `cpapp-b.bin` consumer tracing. |
| [van4erbrn-ai/ILCE-7M5-CXD90201](https://github.com/van4erbrn-ai/ILCE-7M5-CXD90201) (`60fe1f33`) | A7 V 2.00 (`CXD90201`) firmware analysis; architectural `VideoParamComb`, X-OCN/LLVC, and Dual Gain claims cross-verified against local R6 1.02 and A7 V 2.00 binaries. |
| [inexin/Egami](https://github.com/inexin/Egami/pull/632) (`#632`, `#637`), [NarrativeApp/LibRaw](https://github.com/NarrativeApp/LibRaw/pull/7) (`#7`), [kuolas/raw-files](https://github.com/kuolas/raw-files/pull/392) (`#367`, `#392`), [storytold/craft-libs](https://github.com/storytold/craft-libs/pull/7290) (`#7290`, `#2125`, `#1877`), [dnglab/dnglab](https://github.com/dnglab/dnglab/pull/1021) (`#793`, `#1021`) | Open-source ARW 6.0 ("Compressed RAW 2" / SMPTE RDD 34:2015 LLVC), MakerNote tag `0x9416` offset, and ILCE-7RM6 lens-correction implementations and measurements. |
| [Saschl/alpha-gps](https://github.com/Saschl/alpha-gps/pull/387) (`#368`, `#387`), [masterflai/pmca-re-reloaded](https://github.com/masterflai/pmca-re-reloaded) (`v1.21.0`), [camset-dev/camset](https://github.com/camset-dev/camset) (`v0.7.5`) | Community BLE GPS confirmation on A7R VI, post-CXD90014 FDAT decryption and CAMSET tooling status as of 2026-12-30. |

See [External BIONZ XR2 research audit and A7R VI binary cross-verification](research/2026-12-30-external-repos-and-r6-cross-verification.md) for pinned commit SHAs, verification status, and binary proofs.

## Public evidence reviewed on December 31

| Source | Coverage |
| --- | --- |
| [Kolari Vision Sony A7R VI Teardown and Disassembly](https://kolarivision.com/sony-a7r-vi-teardown-and-disassembly/) | External teardown report for `ILCE-7RM6` documenting the redesigned interior mount, port-side-first disassembly sequence, and alloy thermal framing around the 66.8 MP stacked sensor and BIONZ XR2 (`CXD90201`). Discrete DRAM and FPGA package markings are not yet publicly photographed. |
| [Kolari Vision Sony A7R V Teardown Guide](https://kolarivision.com/sony-a7r-v-teardown/) | External teardown report for `ILCE-7RM5` documenting the multi-layered internal assembly and PoP/MCP memory packaging over `CXD90057`, cross-checked against local `MIS.bin` Nanya LPDDR4/4X speed bins. |
| A7 V (`ILCE-7M5`) teardown coverage (*Hansom's Repairs*, *二手光圈*, *TheNewCamera*, *SonyAddict*, Reddit) | External teardown reports describing the AT&S HDI mainboard, full magnesium alloy rear heatsink chassis, modular dual USB-C circuitry, and monolithic BIONZ XR2 (`CXD90201`) with PoP-stacked Micron LPDDR5 marked `D8DNH`. |
| Micron FBGA & component catalog (`D8DNH` -> `MT62F1G64D4EK-023 WT:C`) | Catalog reference decoding `D8DNH` to a 64 Gbit (8 GiB, 1G × 64-bit QDP, 441-ball TFBGA) LPDDR5/LPDDR5X package rated up to 8533 MT/s (4266 MHz clock); one secondary Reddit citation instead referenced a 24 Gbit `MT62F768M32D2DS-023` variant. |
| [Arm Cortex-A53](https://developer.arm.com/Processors/Cortex-A53), [Cortex-A55](https://developer.arm.com/Processors/Cortex-A55), and [Cortex-A35](https://developer.arm.com/Processors/Cortex-A35) processor documentation | Official Arm microarchitecture and ISA references used alongside directly extracted live `WBI2` `MIDR_EL1`, `REVIDR_EL1`, `CTR_EL0`, and `ID_AA64*` registers to compare `CXD90201` (`MP_CA53 r0p4` + `CP_CA55`) against `CXD90057` (`MP_CA35 r0p2`). |

See [CXD90201 silicon internals and board chips](research/2026-12-31-cxd90201-soc-internals-and-board-chips.md), [XR2 core architecture, live WBI2 clocks, and throughput](research/2026-12-31-xr2-core-performance-clocks-and-wbi-telemetry.md), and [XR2 RTOS evolution, physical RAM architecture, and teardown cross-verification](research/2026-12-31-xr2-rtos-ram-architecture-and-teardowns.md) for binary extractions, register dumps, and cross-verification notes.
