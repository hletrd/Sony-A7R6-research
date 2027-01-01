# BIONZ XR2 (`CXD90201`) EL3 LPDDR5 channels, R6 IBIS FPGA (`pwm_fpga.bit`), `CA7_2` SubCPU2, TOPPERS/FMP, OP-TEE, and board MCUs

Date: 2027-01-01  
Scope: Static disassembly and cross-body binary comparison of ARM TF-A (`bl31.dec`), OP-TEE `4.7.7` (`tee-raw.dec`), `cpapp-b.bin` (`TC` / IBIS FPGA driver & `TOPPERS/FMP` RTOS), `subcpu2.bin` (`CA7_2`), `image.vbf` (`HLG_VDSP`), `1050_i2c` USB-C PD firmware, and `0640_darwin/darwin_core.bin` across Sony A7R VI (`ILCE-7RM6` `1.02`) and A7 V (`ILCE-7M5` `2.00`), with A7R V (`ILCE-7RM5` `4.00`) as reference.  
Structured dataset: [2027-01-01-xr2-lowlevel-silicon-and-firmware-internals.json](../../data/2027-01-01-xr2-lowlevel-silicon-and-firmware-internals.json)

## Question

1. What causes the 175-byte (`0.47%`) diff in ARM TF-A `bl31.dec`, the 81.48% raw diff in OP-TEE `tee-raw.dec`, the 30.91% raw diff in `subcpu2.bin`, and the 1.87% diff in `image.vbf` between A7R VI `1.02` and A7 V `2.00`?
2. What is the exact board-level hardware role and wiring of A7R VI's exclusive Lattice MachXO3L-1300E FPGA (`pwm_fpga.bit`, `hermes_impl1.ncd`)?
3. What underlying RTOS kernel runs on `cpapp-b.bin`, what CPU core executes `subcpu2.bin`, and what exact USB-C PD and Frontcon MCUs sit on the BIONZ XR2 mainboard?

## Inputs and environment

- **Environment**: macOS host, Python `3.14.2` (`uv`), `capstone==5.0.9`, `pyelftools==0.33`. Strictly read-only local static inspection; no camera connected or modified.
- **Unmodified official firmware extractions**:
  - A7R VI (`ILCE-7RM6` `1.02`): `bl31.dec` (`37,034` B), `tee-raw.dec` (`1,306,480` B), `cpapp-b.bin` (`19,746,528` B, link base `0x0ae00000`), `subcpu2.bin` (`510,108` B), `image.vbf` (`4,604,928` B), `pwm_fpga.bit` (`20,331` B), `darwin_core.bin` (`242,048` B), `0110_backup/SYSARGO-DSLR/SL/CX85300_ALLLANG.bin`, `0650_prfile/PMBP/LICENSE/CP_TOPRS.txt`, and `1050_i2c/*CYPM1321-97BZXI*.cyacd2`.
  - A7 V (`ILCE-7M5` `2.00`): matching binaries from `A7V_2.00.DAT` (`bl31.dec` `37,034` B, `tee-raw.dec` `1,306,480` B, `cpapp-b.bin` `19,292,760` B, `subcpu2.bin` `510,108` B, `image.vbf` `4,604,480` B, `darwin_core.bin` `233,608` B, `CX76800_ALLLANG.bin`) plus Sony's GPL Linux `5.15.179` kernel archive (`A7V-kernel.tar.gz`).
  - A7R V (`ILCE-7RM5` `4.00`): `0640_darwin/darwin_core.bin` (`235,792` B) and `1050_i2c/fw2_normal_*.cyacd`.

## Observations

### 1. ARM TF-A `bl31.dec` proves 6 active LPDDR5 controller/PHY pairs on A7R VI vs 4 on A7 V

**Direct observation.** Across all `37,034` bytes of decrypted `bl31.dec` (EL3 firmware), only **175 bytes (`0.47%`)** differ between A7R VI `1.02` and A7 V `2.00`. Disassembling the warm-boot / suspend entry routine at `0x380..0x483` reveals that **100% of the code difference** consists of two extra controller/PHY calls on A7R VI (`0x3c4..0x3e3`, 8 AArch64 instructions = 32 bytes) that A7 V omits and replaces with **8 NOPs (`0xd503201f`)** at `0x464..0x483` (plus 4 shifted `bl #0x410` offsets at `0x298`, `0x2d4`, `0x2fc`, `0x320`).

Each call `bl #0x244(w0=ctrl_mmio, w1=phy_mmio, w2=idx)` quiesces the controller (`[base+0x880]=0`, `[base+0x840]=0`, polls `[base+0x844]==1`), issues **LPDDR5 Mode Register Writes** (`MR23` = `0x17` from literal table `0x50c[idx]` and `MR28` = `0x1c` with value `2`) to both ranks (`w4=0` and `w4=1`) via helper `0x410`, triggers self-refresh/retention (`[base+0xc20]=2`, `[base+0xc24]=1`, polls `[base+0xc40]` bit 4, `[base+0xd88]=0x1f9`, `[base+0xd90]=1->0`), and finally writes to the `CXD90201` SCU reset controller (`rst: reset@fc5e1400` in `cxd90xxx.dtsi`: `0xfc5e1434 = 0x00100010`, `0xfc5e1424 = 0x10101010`) and `0xfc58e648 = 0x40` before `wfi`.

| Index | Controller MMIO (`w0`) | PHY MMIO (`w1`) | `MR23` table word (`0x50c[idx]`) | A7R VI (`1.02`) | A7 V (`2.00`) |
| --- | --- | --- | --- | --- | --- |
| `0` | `0xf1800000` | `0xf2000000` | `0xfffc` | Active | Active |
| `1` | `0xf1900000` | `0xf3000000` | `0xfffc` | Active | Active |
| `2` | `0xf7000000` | `0xf6000000` | `0xffff` | Active | Active |
| `3` | `0xf7400000` | `0xf6400000` | `0xffff` | Active | Active |
| `4` | `0xf7800000` | `0xf6800000` | `0xffff` | **Active (R6-only)** | **Removed (`NOP` padded)** |
| `5` | `0xf7c00000` | `0xf6c00000` | `0xffff` | **Active (R6-only)** | **Removed (`NOP` padded)** |

**Inference.** In `CXD90201`, A7R VI activates **6 LPDDR5 controller/PHY pairs** (`2` in the `0xf180/0xf190` group + `4` in the `0xf700..0xf7c0` group) compared with **4** on A7 V (`2 + 2`). This aligns directly with A7R VI's larger Linux/CP DRAM map (`6.5 GiB` / `ilc48g67m-argocp` vs `4.5 GiB` / `ilc32g32m-argocp` on A7 V) and provides higher parallel memory-channel throughput for 66.8 MP stills, 8K video, and `4,892 MiB` burst buffering. The exact physical bus width per channel (e.g., 16-bit vs 32-bit sub-channels) and retail A7R VI DRAM package marking remain **Unverified**.

### 2. R6-exclusive Lattice MachXO3L-1300E FPGA (`pwm_fpga.bit`) solved as an IBIS (`TC`) stabilizer PWM controller

**Direct observation.** End-to-end Thumb-2 disassembly of R6 `cpapp-b.bin` and decoding of populated `BK4#2` (`CX85300_ALLLANG.bin` at `0x11c00c`) resolves the previously open role of R6's exclusive Lattice MachXO3L-1300E FPGA (`nflasha3/pwm_fpga.bit`, `20,331` B, `hermes_impl1.ncd`, bitstream preamble `0xbdb3` -> `LSC_CHECK_ID 0xe2` = **`0x412b2043`**, compressed bitstream `LSC_WRITE_COMP_DIC 0x02`):

1. **Belongs to the `TC` (Tebure Correction / IBIS) subsystem**: In `cpapp-b.bin`, `tc_fpga_job_GetSramData` (`0x0b67f624`, R6-only) sits inside the `TC` module immediately adjacent to `tc_bnb_MDCont.cpp` (Bonobo IBIS coil/Hall PID controller) and `cmrInsertPwmFreq` / `rw4_PWMfreq1st1..rw5_PWMfreq3rd1`.
2. **Reads `\pwm_fpga.bit` from DRAM via R6-only BK4 IDs**: `tc_fpga_job_GetSramData` calls `Backup_get_*` (`0x0b8d185a`) for **`0x00fa02c6`** and **`0x00fa02c7`**. Decoding populated `BK4#2` (`0x11c00c` on R6 vs `0xf400c` on A7 V) proves:
   - `BK4 0x00fa02c6` = **`0x0000000214dc2000`** (exact physical DRAM staging address of `\pwm_fpga.bit`; **ABSENT on A7 V**).
   - `BK4 0x00fa02c7` = **`0x000000000000d000`** (`52 KiB` exact staging window; **ABSENT on A7 V**).
   - `tc_fpga_job_GetSramData` translates the 64-bit physical DRAM address to a CP virtual pointer via `0x0b044f06` for SPI/bitstream programming (`0x0b67e984`, 42-state machine at `0x0b67f76c`).
3. **Drives 7 dedicated SoC GPIO `(port, pin)` pairs populated only on R6**: `tc_fpga_init` (`0x0b67f446` -> `0x0b67e82e`) loads 7 `(port, pin)` pairs from `BK4 0x00f90bcf..0x00f90be3` (all `0xffffffff` or absent on A7 V):

| Function / Control slot | BK4 IDs `(port, pin)` | A7R VI (`1.02`) `(port, pin)` | A7 V (`2.00`) | Disassembled usage (`cpapp-b.bin`) |
| --- | --- | --- | --- | --- |
| Init / config CS or reset | `0x00f90bd0`, `0x00f90bcf` | `(10, 6)` | `0xffffffff` | Passed to `tc_fpga_init` (`0x0b67e82e`) |
| Control GPIO `0x0bfa2b3c` | `0x00f90be3`, `0x00f90be2` | `(30, 13)` | **ABSENT** | `tc_fpga` control/status line |
| Control GPIO `0x0bfa2b30` | `0x00f90bde`, `0x00f90bdd` | `(31, 10)` | `0xffffffff` | `tc_fpga` enable/status line (`0x0b67f6f8`) |
| Live 4-bit control `0x0bfa2b48` | `0x00f90bdc`, `0x00f90bdb` | `(31, 3)` | `0xffffffff` | `0x0b67f70e`: writes `[0x0c42b148+0xdf]` bit 4 |
| Live 4-bit control `0x0bfa2b54` | `0x00f90bda`, `0x00f90bd9` | `(31, 2)` | `0xffffffff` | `0x0b67f70e`: writes `[0x0c42b148+0xdf]` bit 5 |
| Live 4-bit control `0x0bfa2b60` | `0x00f90bd8`, `0x00f90bd7` | `(31, 1)` | `0xffffffff` | `0x0b67f70e`: writes `[0x0c42b148+0xdf]` bit 6 |
| Live 4-bit control `0x0bfa2b6c` | `0x00f90bd6`, `0x00f90bd5` | `(31, 0)` | `0xffffffff` | `0x0b67f70e`: writes `[0x0c42b148+0xdf]` bit 7 |

4. **Synchronized with R6-exclusive Stabilizer PWM frequency switching**: R6 `cpapp-b.bin` uniquely contains **`TC: pwm freq type is not set.`** (`0x0b7d891a`) and **`eventCallback_End_StabilizerPwmFreqChange`** (`0x0b77bf6e`). When the stabilizer PWM frequency mode changes (`0x0b7d88c8`), CP calls `0x0b68b92a` -> `0x0b558b36` -> `0x0b559bb8`, writing the new PWM frequency byte to `[SubCPU2_shared_mem + 0x606]` and signaling `SubCPU(CA7_2 Core1)` via `0x0af08b00(8)`.

**Inference.** The MachXO3L-1300E FPGA generates or switches IBIS actuator coil PWM timing frequencies in coordination with `CA7_2`, likely to avoid electromagnetic/power-rail switching noise coupling into horizontal banding during high-speed readouts of the 66.8 MP fully-stacked `IMX01D` sensor.

### 3. `CP` RTOS kernel (`TOPPERS/FMP`) and `SubCPU2` (`CA7_2` dual-core Cortex-A7) identified

**Direct observation.**
- **CP RTOS kernel = TOPPERS/FMP**: `0650_prfile/PMBP/LICENSE/CP_TOPRS.txt` (identical in R6 and A7 V) ships the official license for **TOPPERS/FMP Kernel (Toyohashi Open Platform for Embedded Real-Time Systems / Flexible MultiProcessor Kernel)**, identifying the SMP RTOS underlying `cpapp-b.bin` (`OSAL Version 4.2`, 6-core `CP_CA55`).
- **`subcpu2.bin` = Dual-core ARM Cortex-A7 (`CA7_2`)**: `is_SubCPUIO.cpp` in `cpapp-b.bin` logs `[TC] Error: SubCPU(CA7_2 Core1) is not responding. CPU may be hung.`, and `subcpu2.bin`'s ARM32 reset vector (`0x0158..0x0178`) reads `MPIDR` (`mrc p15, 0, r0, c0, c0, 5; and r0, r0, #3`), branching only for Core 0 (`0x17c`) and Core 1 (`ldr pc, [pc, #0x224]`).
- **True cause of `subcpu2.bin`'s 30.91% raw diff**: `0x00000..0x06fff` (bootstrap) is 99.3% identical and `0x0c000..0x11fff` (tables) is 100.0% identical. After a `64 KiB` `0xAF`-padded gap, the ARM32 application payload begins at `0x22000` (`183,016` B / **485 functions** on R6 vs `181,964` B / **478 functions** on A7 V). R6's **+7 functions (+1,052 B)** (for `IMX01D` 2PD AF and IBIS PWM coordination) shift all subsequent branch targets and `.bss`/`.data` bases (`0x00067ee4` on R6 vs `0x0006814c` on A7 V, `+616 B`), causing 30.91% raw byte mismatch despite high structural similarity.

### 4. OP-TEE `4.7.7` (`tee-raw.dec`) 81.48% raw diff explained by a single 66-byte string insertion

**Direct observation.** Shifted byte comparison proves R6 `1.02` and A7 V `2.00` run nearly identical OP-TEE `4.7.7` builds with the exact same 8 embedded PTAs (`bam.pta`, `crypt_emmc.pta`, `crypto_ram.pta`, `device.pta`, `icrypt_keymng.pta`, `otp.pta`, `rng.pta`, `system.pta`). Out of 1,633 printable strings, A7 V (`20260127`) adds exactly two real strings (`[TA-BAM:E]%d = interrupt_add_handler(it:%zu)` = 45 B + `bam_regist_interrupt` = 21 B = **66 bytes**) and a **`+404 B`** function in `.text`:

| `tee-raw.dec` Region | Applied Shift (A7 V vs R6) | Byte-Identical Match |
| --- | --- | --- |
| `0x000000..0x006000` (early boot & startup) | `0 B` | **99.18%** (`24,375 / 24,576`) |
| `0x008000..0x068000` (core `.text`) | `+404 B` | **95.28%** (`374,645 / 393,216`; PC-relative relocations only) |
| `0x070000..0x07f200` (`.rodata` pre-`TA-BAM`) | `0 B` | **99.94%** (`61,917 / 61,952`) |
| `0x07f270..0x137800` (`.rodata`, all 8 PTAs & crypto) | **`+66 B`** | **99.99%** (`755,034 / 755,088` — 54 bytes differ across 755 KiB) |

### 5. `HLG_VDSP` (`image.vbf`) and board-level MCUs (`CYPM1321-97BZXI`, `darwin_core.bin`)

**Direct observation.**
- **`HLG_VDSP` (`image.vbf`)**: `R6` (`4,604,928` B) exceeds `A7 V` (`4,604,480` B) by `+448 B`, matching the `0x300` header payload length (`0x00463840` vs `0x00463680`, where `payload + 0x940 + 0x280 == file_size`). The middle `4.00 MiB` (`0x040000..0x440000`, 89% of the image) is **100.00% byte-identical**, the tail (`0x440400..end`) is **94.20% identical** at `-448 B` shift, and body-specific Vision DSP code lives in `0x05000..0x18fff`. Shared runtime markers (`VDSPSysWrapZDMAStart`, `ReceiveZmcMessage`, `resumeAppDtcm`, `HOSTCOMM_INT_HANDLER`) document a DTCM/ZDMA Vision DSP RTOS.
- **USB-C PD controller (`1050_i2c/`)**: Both R6 and A7 V ship byte-identical Infineon EZ-PD PMG1-S3 dual-port USB-C PD controller firmware `RS_GM2_20250617_CYPM1321-97BZXI_SONY-DSC_0p4_08_fw1.cyacd2` (`182,578` B) & `fw2.cyacd2` (`182,579` B), identifying the exact silicon part **`CYPM1321-97BZXI`** (upgraded from A7R V's legacy Cypress `.cyacd` v1 `fw2_normal_app.cyacd`).
- **Frontcon / Power Management MCU (`0640_darwin/darwin_core.bin`)**: ARM Cortex-M Thumb-2 firmware (`SP=0x200026d0`, dual vector tables at `0x000`/`0x100`, NVIC/SCB `0xe000e100..0xe000ed22`, banner `DWN_VER0.2.5.4`, updated over `/dev/sio%d` + GPIO CS via `ud_darwin_firmup.elf`). R6 (`242,048` B vs `233,608` B on A7 V and `235,792` B on A7R V) uniquely adds SMBus PEC and I2C battery-authentication routines (`[i2c_async_ERROR]size %d err %d auth? %d`, `Check PEC [FALSE] : Read PEC = %x, Calc PEC = %x, size = %x`, `Custom Start %d`, `charging_task_main`, `write battery mode`) — the Frontcon MCU hardware half paired with Linux's R6-only NIST P-256 `libInfraBattAuth.so`.

## Limitations and next checks

- Exact per-channel LPDDR5 data width (16-bit vs 32-bit), physical DRAM FBGA markings on retail A7R VI boards, and exact physical PCB placement of `LCMXO3L-1300E-5WLCSP36` remain **Unverified** without physical board photography/probing.
- The exact ARM Cortex-M vendor part number executing `darwin_core.bin` and the specific ISA of `HLG_VDSP` (`image.vbf`) remain **Unverified**.
