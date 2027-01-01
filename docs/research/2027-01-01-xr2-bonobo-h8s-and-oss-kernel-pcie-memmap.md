# `bonobo.bin` Renesas H8S/2600 CMR/IBIS DSP identification and `CXD90201` OSS Linux 5.15.179 PCIe Gen4 and memory-map architecture

Date: 2027-01-01  
Classification: **Direct observation** (with **Inference** labeled explicitly)  
Structured dataset: [2027-01-01-xr2-bonobo-h8s-and-oss-kernel-pcie-memmap.json](../../data/2027-01-01-xr2-bonobo-h8s-and-oss-kernel-pcie-memmap.json)

## Research questions

1. What are the exact container format, checksum algorithm, instruction set architecture (ISA), vector table layout, and cross-camera lineage of `nflasha3/bonobo.bin` (`172,144` B) across the A7R VI (`ILCE-7RM6` 1.02), A7 V (`ILCE-7M5` 2.00), A7R V (`ILCE-7RM5` 4.00), and α6700 (`ILCE-6700` 2.00)?
2. What do Sony's published GPL Linux 5.15.179 kernel archives (`ILCE-7RM6` 1.02, `ILCE-7M5` 2.00, `ILME-FX5`) establish as source-level hardware truth for `CXD90201` DRAM/eSRAM memory maps (`memmap-*.dtsi`), PCIe Gen4 link training, runtime lane-width switching, DesignWare PHY SRAM firmware loading (`pcie-lin.c`), and custom SoC drivers (`drivers/misc/cxd/`, `cxd90201_set_defconfig`)?

## Inputs and environment

- Local read-only static inspection using Python `3.14+` (`struct`, `hashlib`, `tarfile`, `re`, `json`) against four unpacked unmodified official firmware packages (`nflasha3/bonobo.bin`, `cpapp-b.bin`) and three official Sony GPL Linux `5.15.179` kernel tarballs:
  - `ILCE-7RM6` `1.02`: `bonobo.bin` (`172,144` B, SHA-256 `76d1c3be2a4743b3a275e7af2f5eadbea99a028c9f4729ace5c0e7e293917f51`), `linux-kernel.tar.gz` (`151,550,557` B, SHA-256 `5593d21039d33342...`).
  - `ILCE-7M5` `2.00`: `bonobo.bin` (`172,144` B, SHA-256 `2038903b7c6d1f60d22164d2bc21f3697c798caa59064e9a53787e2f8909153f`), `A7V-kernel.tar.gz` (`151,536,976` B, SHA-256 `a0bfc71e8ec4c229...`).
  - `ILME-FX5` (`20260127` OSS): `FX5-kernel.tar.gz` (`151,522,353` B, SHA-256 `1e1cf32816e84146...`).
  - `ILCE-7RM5` `4.00`: `bonobo.bin` (`172,144` B, SHA-256 `81b7962f207dea9878c9b919e3d444aa734fb9ac93de26a71bbf634a71984ed0`).
  - `ILCE-6700` `2.00`: `bonobo.bin` (`172,144` B, SHA-256 `7d4e82856c57fef760e2254b194d0330a38180bdd397b4d3a19442243623d9e9`).
- No camera was connected, written to, or rebooted.

## 1. `bonobo.bin` container specification and checksum proof

**Direct observation.** Across all four cameras (spanning BIONZ XR and BIONZ XR2), `nflasha3/bonobo.bin` is fixed at `0x2a070 = 172,144` bytes and adheres to an exact `0x70`-byte (`112`-byte) header plus 6 contiguous sections (`80 + 80 + 2 + 2 + 2 + 2 = 168 KiB` payload):

| Offset | Size | Field | Encoding / Observed value |
| --- | --- | --- | --- |
| `0x00..0x01` | `2 B` | Top-level image checksum | Big-endian `uint16_t` word-sum of bytes `[0x00002..0x2a070)` — **matches on 4/4 cameras** (`0x5c87` R6, `0xc281` A7 V, `0xfb76` R5, `0xf984` α6700) |
| `0x02..0x03` | `2 B` | Reserved | `0x0000` |
| `0x04` | `1 B` | Section count | `0x06` (`6` sections) |
| `0x05..0x07` | `3 B` | Format version | ASCII `"11\0"` |
| `0x08..0x0f` | `8 B` | Package build timestamp & ID | `00 YY MM DD hh mm ss 00` (decimal bytes: R6 `2026-01-14 17:41:32`, A7 V `2025-04-21 14:28:31`, R5 `2025-07-09 15:39:57`, α6700 `2023-02-03 19:59:17`) |
| `0x10..0x6f` | `6 × 16 B` | Section descriptors `sec[0..5]` | `[0..1]` big-endian `uint16_t` payload word-sum (`wsum16_be`, **matches 6/6 sections on all 4 cameras**); `[2..3]` LE `uint16_t` `size_kb` (`80, 80, 2, 2, 2, 2`); `[4..5]` LE `uint16_t` `dest_kb` (`0x00, 0x00, 0x50, 0x52, 0x54, 0x56`); `[6..7]` `0x0000`; `[8..15]` `00 YY MM DD hh mm ss sub_id` (`sub_id = 0, 0, 1, 2, 3, 4`) |

### Cross-camera section sharing and timestamps

**Direct observation.** Hashing all six sections individually across the four cameras reveals clean generational reuse:

| Section | File offset | Size / Dest address | R6 (`1.02`) | A7 V (`2.00`) | R5 (`4.00`) | α6700 (`2.00`) | Cross-camera relationship |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sec[0]` | `0x00070` | `80 KiB` -> `0x00000` | `cdd04073...` (`2026-01-14`, `41,748` NZ) | `2c3b99d5...` (`2025-04-21`, `40,954` NZ) | `4596b68e...` (`2025-07-09`, `39,341` NZ) | `22089a26...` (`2023-02-03`, `43,073` NZ) | Distinct main H8S runtime per body |
| `sec[1]` | `0x14070` | `80 KiB` -> `0x00000` | `875acd56...` (`2023-12-19`, `15,973` NZ) | `875acd56...` (`2023-12-19`, `15,973` NZ) | `70b41b3e...` (`2020-02-28`, `13,146` NZ) | `70b41b3e...` (`2020-02-28`, `13,146` NZ) | **Secondary/boot H8S runtime: R6 == A7 V (XR2); R5 == α6700 (XR)** |
| `sec[2]` | `0x28070` | `2 KiB` -> `0x14000` | All zero (`e5a00aa9...`) | All zero (`e5a00aa9...`) | `bd2539b7...` (`845` NZ) | All zero (`e5a00aa9...`) | Populated only on R5 (`sub_id=1`) |
| `sec[3]` | `0x28870` | `2 KiB` -> `0x14800` | `93578090...` (`1,513` NZ) | `5aed6fb5...` (`1,487` NZ) | `9b887429...` (`1,987` NZ) | `5aed6fb5...` (`1,487` NZ) | **A7 V == α6700**; R6 & R5 distinct (`sub_id=2`) |
| `sec[4]` | `0x29070` | `2 KiB` -> `0x15000` | `8198368b...` (`64` NZ) | `8198368b...` (`64` NZ) | `8198368b...` (`64` NZ) | `8198368b...` (`64` NZ) | **100% byte-identical across all 4 cameras** (`sub_id=3`) |
| `sec[5]` | `0x29870` | `2 KiB` -> `0x15800` | `bd03ef0b...` (`366` NZ) | `bd03ef0b...` (`366` NZ) | `bd03ef0b...` (`366` NZ) | `bd03ef0b...` (`366` NZ) | **100% byte-identical across all 4 cameras** (`sub_id=4`) |

## 2. Definitive ISA proof: Hitachi/Renesas `H8S/2000` (`H8S/2600` / `H8SX`)

**Direct observation.** All eight `80 KiB` executable images (`sec[0]` and `sec[1]` across R6, A7 V, R5, and α6700) are **32-bit big-endian Hitachi/Renesas `H8S/2000`-family (`H8S/2600` or `H8SX`)** binaries, resolving the `bonobo.bin` ISA item previously left open in [docs/findings.md](../findings.md):

1. **Identical 26-entry H8S exception vector table across all 8 images**: Every `sec[0]` and `sec[1]` places 32-bit big-endian vectors at indices `[0, 7, 16..29, 31..40]`. Exactly `19` unused IRQ vectors point directly to consecutive 2-byte `0x5670` (`RTE`) return-from-exception stubs.
2. **Identical H8S reset prologue at vector `0` (`0x00000100`) on all 8 images**:
   - R6 `sec[0]` (`0x00100`):
     - `7a 07 00 01 40 00` — `MOV.L #0x00014000, ER7` (sets stack pointer `ER7` to exact top of `80 KiB` SRAM!)
     - `04 80` — `ORC #0x80, CCR` (masks interrupts)
     - `5e 00 ab 56` — `JSR @0x00ab56:24` (hardware initialization; A7 V `0x00a776`, R5 `0x009e02`, α6700 `0x00aed8`)
     - `06 7f` — `ANDC #0x7f, CCR` (enables interrupts)
     - `5a 00 5a 2e` — `JMP @0x005a2e:24` (main control loop; A7 V `0x0059ce`, R5 `0x005768`, α6700 `0x0057a0`)
   - XR2 `sec[1]` (R6 = A7 V, `0x00100`): `7a 07 00 01 40 00`, `04 80`, `5e 00 3a 18` (`JSR @0x003a18:24`), `06 7f`, `5a 00 38 e0` (`JMP @0x0038e0:24`).
   - XR `sec[1]` (R5 = α6700, `0x00100`): `7a 07 00 01 40 00`, `04 80`, `5e 00 35 62` (`JSR @0x003562:24`), `06 7f`, `5a 00 34 2a` (`JMP @0x00342a:24`).
3. **H8S-exclusive instruction proof (`STM.L` / `LDM.L`)**: Multi-register stack instructions `01 {10,20,30} 6d {f0..f7}` (`STM.L (ERn-ERm), @-ER7`) and `01 {10,20,30} 6d {70..77}` (`LDM.L @ER7+, (ERn-ERm)`) do **not** exist on legacy H8/300H and require **H8S/2000 (H8S/2600 or H8SX)** silicon:

| Image | `RTS` (`0x5470`) | `RTE` (`0x5670`) | `STM.L` (H8S-only) | `LDM.L` (H8S-only) | Custom MMIO 4 KiB pages |
| --- | ---: | ---: | ---: | ---: | --- |
| R6 `sec[0]` | `317` | `24` | `90` | `108` | `0xff3f0000`, `0xff3fb000`, `0xff3fe000`, `0xff402000`, `0xff403000`, `0xff40d000`, `0xff414000`, `0xfffdf000`, `0xffff8000` |
| A7 V `sec[0]` | `317` | `24` | `92` | `110` | Same `0xff3f0000..0xff414000` + `0xfffdf000`, `0xffff8000` |
| R5 `sec[0]` | `302` | `24` | `82` | `98` | Same `0xff3f0000..0xff414000` + `0xfffdf000`, `0xffff8000` |
| α6700 `sec[0]` | `318` | `24` | `94` | `109` | Same `0xff3f0000..0xff414000` + `0xfffc0000`, `0xfffdf000`, `0xffff8000` |
| XR2 `sec[1]` (R6 = A7 V) | `87` | `24` | `46` | `45` | `0xff3f0000`, `0xff3fb000`, `0xff402000`, `0xff403000`, `0xff40d000`, `0xff414000`, `0xff4fb000`, `0xfffdf000` |
| XR `sec[1]` (R5 = α6700) | `81` | `24` | `36` | `36` | Same `0xff3f0000..0xff4fb000` + `0xfffdf000` |

4. **Host subsystem binding (`cpapp-b.bin`) — Direct observation + Inference**: R6 `cpapp-b.bin` binds `BONOBO` directly into the `TC` (IBIS / stabilizer) domain (`TC: [BONOBO%x]resend`, `CAM_BONOBO`, `CAM_BONOBO_2_DL`, `CAM_BONOBO_3_DL`, `FW: int_BONOBO_INT_REQ_Handler`, `FW: int_BONOBO_start_Handler`). The custom peripheral block at `0xff3f0000..0xff414000` paired with standard H8S upper I/O (`0xfffdf000`, `0xffff8000`) and `80 KiB` code/stack SRAM (`0x00000..0x14000`) indicates (**Inference**) an integrated Sony/Renesas custom H8S/2600-class IBIS/CMR actuator controller ASIC rather than a generic off-the-shelf microcontroller.

## 3. `CXD90201` OSS Linux 5.15.179 memory maps and PCIe Gen4 architecture

**Direct observation.** Comparing all `39` Device Tree files under `arch/arm64/boot/dts/cxd/` across Sony's published Linux `5.15.179` archives for `ILCE-7RM6` (`1.02`), `ILCE-7M5` (`2.00`), and `ILME-FX5` (`20260127`) shows **zero byte differences across all 39 DTS/DTSI files**.

### Official DRAM and on-die SRAM profiles (`memmap-*.dtsi` & `cxd90xxx.dtsi`)

**Direct observation.** Sony defines four DDR0 memory-map profiles in `arch/arm64/boot/dts/cxd/` plus three on-die eSRAM banks and the secondary `512 MiB` NUMA node-1 window:

| Profile / Node | Source file (Copyright year) | Physical base | Length | Capacity | NUMA / memtype | Retail mapping |
| --- | --- | --- | --- | ---: | --- | --- |
| `memory@200000000` (3G) | `memmap-3G.dtsi` (`2023`) | `0x2_0000_0000` | `0x0_C000_0000` | `3,072 MiB` | `numa-node-id = <0>` | Reference 3 GiB board (`cxd90xxx_set_3G.dts`) |
| `memory@200000000` (4G) | `memmap-4G.dtsi` (`2022`) | `0x2_0000_0000` | `0x1_0000_0000` | `4,096 MiB` | `numa-node-id = <0>` | **`cxd90201_set.dts` -> A7 V `linux.dtb`** |
| `memory@200000000` (6G) | `memmap-6G.dtsi` (`2025`) | `0x2_0000_0000` | `0x1_8000_0000` | `6,144 MiB` | `numa-node-id = <0>` | **`cxd90201_set_6G.dts` -> A7R VI `linux.dtb`** |
| `memory@200000000` (8G) | `memmap-8G.dtsi` (`2022`) | `0x2_0000_0000` | `0x1_FE00_0000` | `8,160 MiB` | `numa-node-id = <0>` | **`cxd90201_set_8G.dts`**; ends cleanly at `0x3_FE00_0000` (exact base of `sram2`) |
| `sram1@0xfd000000` | `cxd90xxx.dtsi` | `0x0_FD00_0000` | `0x0_0001_0000` | `64 KiB` | `MT_NORMAL_NC` | Shared IPC / warm-boot / power-off flag bank |
| `sram2@0x3fe000000` | `cxd90xxx.dtsi` | `0x3_FE00_0000` | `0x0_0100_0000` | `16 MiB` | `MT_NORMAL_NC` | Hosts `wole_app.dec`, MP/CP SRAM pools |
| `sram3@0x7fe000000` | `cxd90xxx.dtsi` | `0x7_FE00_0000` | `0x0_0100_0000` | `16 MiB` | `MT_NORMAL_NC` | Upper 16 MiB eSRAM bank (`32.0625 MiB` total) |
| `memory2@640000000` | `cxd90xxx.dtsi` | `0x6_4000_0000` | `0x0_2000_0000` | `512 MiB` | `numa-node-id = <1>`, `MT_NORMAL_NC` | DDR1 reserved capture / media window (`mem2`) |

Notice why `memmap-8G.dtsi` maps `0x1_FE00_0000` (`8,160 MiB = 8 GiB - 32 MiB`) rather than `0x2_0000_0000`: `0x2_0000_0000 + 0x1_FE00_0000 = 0x3_FE00_0000`, avoiding collision with on-die `sram2@0x3fe000000`. The same boundary appears verbatim in `PCIE4LC`'s `inbound-atu` entry (`<0x02 0x00000000 0x08 0x00000000 0x01 0xfe000000>` followed by `sram2` `16 MiB`).

### Five-controller PCIe Gen4/PHY/DMA fabric (`pcie-lin.c` & `drivers/misc/cxd/pcie/`)

**Direct observation.** Sony's `CXD90201` PCIe stack spans `drivers/pci/controller/dwc/pcie-lin.c` (`95,405` B), `include/linux/pcie_dwc.h` (`Copyright 2022 Sony Corporation, SOCIONEXT INC.` — directly confirming Sony + Socionext co-development of the DWC PCIe integration), `drivers/misc/cxd/pcie/` (`18` files: `link_speed.c`, `link_width.c`, `aspm.c`, `prsnt.c`, `ltssm.c`, `aximon.c`, etc.), and `drivers/misc/cxd/pciedma/` (`11` files):

| Ch | Label | DBI base | PHY base (`256 KiB`, SRAM `+0x30000`) | Roles | `dtsi` DMA mask | Retail DTS DMA mask | `clkreq` | Key properties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `0` | `PCIE1L` | `0xf0000000` | `0xf0c00000` | RC | `0xff` (8W/8R) | `0x00` | `0x050B` | `pci32`, `skip-auto-probe`, GIC SPI `159..177` (Wi-Fi 6E) |
| `1` | `PCIE2LM0` | `0xf0400000` | `0xf0c40000` | RC | `0x0f` (4W/4R) | `0x00` | `0x030B` | `skip-auto-probe`, GIC SPI `135..145` (CFexpress Slot 1) |
| `2` | `PCIE2LM1` | `0xf0800000` | `0xf0c80000` | RC | `0x0f` (4W/4R) | `0x00` | `0x040B` | `skip-auto-probe`, GIC SPI `147..157` (CFexpress Slot 2) |
| `3` | `PCIE4LC` | `0xfc800000` | `0xfcc00000` | RC / `pcie3-ep` | `0xff` (8W/8R) | `0x00` | `0x034A` | `mp-pcie-dram-inc = <0x06 0>`, 44 GiB 64-bit prefetchable window, inbound ATU DDR0+`sram2`, SPI `179..197` |
| `4` | `PCIE4LF` | `0xfc000000` | `0xfc400000` | RC / `pcie4-ep` | `0x0f` (4W/4R) | `0x00` | `0x024A` | `mp-pcie-dram-inc = <0x08 0>`, 12 GiB 64-bit prefetchable window, inbound ATU DDR0, SPI `199..209` |

Key source-verified mechanisms in `pcie-lin.c` and `drivers/misc/cxd/pcie/`:
- **PCIe Gen4 (`16.0 GT/s`) link training**: `pcie_dwc_set_speed()` and `pcie_dwc_get_speed()` implement all four speeds (`PCIE_SPEED1..4` = `2.5 / 5.0 / 8.0 / 16.0 GT/s`) via `PCI_EXP_LNKCTL2_TLS_16_0GT` and `PORT_LOGIC_SPEED_CHANGE`, retrying up to `LIN_PCIE_GEN4_TRAININGS = 3` times with `LIN_PCIE_GEN4_LINK_TIMEOUT = 100,000 us` (`100 ms`). None of the five DTS nodes hardcode `max-link-speed`; `pcie-lin.c` queries the weak hook `pcie_dwc_max_speed(priv->ch)` first before falling back to `of_pci_get_max_link_speed()`.
- **Runtime dynamic lane-width switching (`x1` / `x2` / `x4`)**: `link_width.c` drives `PCIE_PORT_MULTI_LANE_CTRL` (`PCIE_LANE1`, `PCIE_LANE2`, `PCIE_LANE4`) with Sony's documented silicon transition measurements: **`1,050,864 ns`** (`4->2`), **`1,050,902 ns`** (`4->1`), **`12,864 ns`** (`2->4`), and **`12,862 ns`** (`1->4`), enforcing `set_link_width_timeout_us = 1100`.
- **DesignWare PCIe PHY SRAM loader (`pcie_phy_fw.bin`)**: When `firm-id` is configured, `pcie-lin.c` resets `IK_PHY_RST_CTRL`, polls `IK_PHY_SRAM_CTRL_PHY_SRAM_INIT_DONE` (`0x2080`), programs `TX_VBOOST_LVL` in `LIN_PCIE_PHY_SUP_DIG_LVL_OVRD_IN` (`0x80`) and AFE equalization in `IK_PHY_OTHER_00` (`0x2300`: `x1 = 0x1a0`, `x2 = 0x35a0`, `x4 = 0xd6b5a0`), loads up to `LIN_PCIE_PHY_SRAM_SIZE = 0x10000` (`64 KiB`) into `phy_base + 0x30000` via `pcie_dwc_firm(priv->phy_fw_id)`, and asserts `IK_PHY_SRAM_CTRL_PHY_SRAM_EXT_LD_DONE`.
- **Retail DMA channel masking**: Both `cxd90201_set.dts` (A7 V) and `cxd90201_set_6G.dts` (A7R VI) override `available-dmach = <0x00>` on all five PCIe controllers, disabling Linux's embedded DWC eDMA channels on production camera builds.

### Custom `CXD90201` kernel drivers and `cxd90201_set_defconfig`

**Direct observation.** `drivers/misc/cxd/` contains `10` Sony/Socionext subsystems: `cpuint`, `dma` (4× `snps,axi-dma-1.01a` at `0xf4041000..0xf4044000`), `dt` (`dt_node_en_ctrl`), `gpio` (`gpio-sn.c`), `gpioint`, `hwtimer`, `pcie` (`18` files), `pciedma` (`11` files), `subsystem`, and `wdt` (`arm_sp805.c`, `dw_apb_wdt.c`). `arch/arm64/configs/cxd90201_set_defconfig` confirms `CONFIG_PREEMPT_RT=y` + `CONFIG_PREEMPT_LAZY=y`, `CONFIG_HZ=100`, `CONFIG_OPTEE=y`, `CONFIG_PCIEASPM_PERFORMANCE=y`, `CONFIG_PCIE_CXD_RC=y`, `CONFIG_PCIE_CXD_EP=y`, `CONFIG_PCIEDMA_DWC_PCIE=y`, `CONFIG_CXD_DMA_DW_AXI_DMAC=y`, `CONFIG_USB_DWC3_DUAL_ROLE=y`, `CONFIG_USB_DWC2_DUAL_ROLE=y`, `CONFIG_USB2_SMMU_LIB=y`, `CONFIG_CXD90XXX_TAKEOVER_GIC=y`, `CONFIG_WDT_ARM_SP805=y`, `CONFIG_OSAL_UDIF=y`, and `CONFIG_SQUASHFS_ZLIB=y`.

## Conclusions, limitations, and next checks

- **Closed open question (`bonobo.bin` ISA — Direct observation)**: `bonobo.bin` is definitively a 6-section container (`7/7` big-endian 16-bit word-sum checksums verified across all four cameras) carrying two `80 KiB` **Hitachi/Renesas `H8S/2000` (`H8S/2600` / `H8SX`)** big-endian executables (`sec[0]` main runtime, `sec[1]` shared per-generation secondary/boot runtime) and four `2 KiB` parameter blocks (`0x14000..0x15800`), bound to the `TC` IBIS/stabilizer domain.
- **Confirmed `CXD90201` PCIe & memory-map source truth (Direct observation)**: Sony + Socionext's `pcie-lin.c` supports PCIe Gen4 (`16 GT/s`), runtime `x1/x2/x4` width switching, `64 KiB` DWC PHY SRAM loading, and dual RC/EP roles, while `memmap-8G.dtsi` explains the `0x3_FE00_0000` `sram2` ceiling.
- **Limitations & Unverified items**: Live hardware `LnkSta` speed/width on physical A7R VI CFexpress Type A slots (and any board-level redriver/module limit overriding `pcie_dwc_max_speed()`) remain **Unverified** without physical hardware inspection.

## Sources

- Local unpacked unmodified firmware (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILCE-7RM5` `4.00`, `ILCE-6700` `2.00`) and Sony GPL Linux `5.15.179` OSS kernel archives (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILME-FX5` `20260127`).
- Structured dataset: [2027-01-01-xr2-bonobo-h8s-and-oss-kernel-pcie-memmap.json](../../data/2027-01-01-xr2-bonobo-h8s-and-oss-kernel-pcie-memmap.json).
- Related records: [DmmCfg, Imola3 & DSPs](2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.md) · [Linux 5.15.179 kernel diff](2026-12-30-bionz-xr2-security-and-kernel-diff.md) · [Consolidated findings](../findings.md).
