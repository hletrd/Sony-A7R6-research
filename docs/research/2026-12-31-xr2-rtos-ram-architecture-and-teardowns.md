# BIONZ XR2 (`CXD90201`) RTOS evolution, physical RAM architecture, and teardown cross-verification

Date: 2026-12-31  
Scope: Read-only static inspection of RTOS images (`cpapp-b.bin`, `av-cam.bin`, `subcpu2.bin`, `bonobo.bin`, `dsp2_txt.bin`, `adam_app.bin`, `bl31.dec`, `tee-raw.dec`), configuration and BK4 physical load tables (`tomco.txt`, `kemco.txt`, `0110_backup/.../*.bin`, `DmmCfg.bin`), R6-exclusive libraries (`libInfraBattAuth.so`, `libInfraAltModeUsb.so`), and Sony GPL Linux `5.15.179` / `4.9.337` kernel trees across A7R VI (`ILCE-7RM6` 1.02), A7 V (`ILCE-7M5` 2.00), A7R V (`ILCE-7RM5` 4.00), and α6700 (`ILCE-6700` 2.00), cross-checked against public hardware teardowns and Micron FBGA catalog specifications. No camera was connected, written to, or rebooted.  
Structured dataset: [2026-12-31-xr2-rtos-ram-and-teardown-synthesis.json](../../data/2026-12-31-xr2-rtos-ram-and-teardown-synthesis.json)

## Summary

1. **Direct observation — Six-tier RTOS overhaul from BIONZ XR (`CXD90057`) to BIONZ XR2 (`CXD90201`).** Across the multi-OS stack:
   - **CP RTOS (`cpapp-b.bin`, `OSAL Version 4.2` / `TOMCO`)** expands from **4 cores (`tmon_cpu=0x0F`, `AUTO_TSK_MIG1..4`)** to **6 Cortex-A55 cores (`tmon_cpu=0x3F`, `AUTO_TSK_MIG1..6`)** with **cores 4–5 isolated from Automatic Task Migration** (`auto_mig_off`/`ext_tsk_mig_off`/`init_fin_off=0x30`), replaces legacy GPIO power-off/exception pins with GICv3 interrupts (`291`/`370`) and an on-die `sram1` completion flag (`0xFD008400`), adds hardware **Bus Access Monitor (`BAM`) DDR protection & burst counters**, shares the **32-channel AXI DMAC** with Linux (`cxdma_map=0xDD63C0F1` vs Linux `0xF0FFFEC9`), and removes the external Adam OSPI/SPI driver (`Adam_ConfigReadOctal`).
   - **Imaging RTOS (`av-cam.bin`, AArch64 `ORIL` v5)** relocates its virtual entry from `0xffffffc0_01000058` to `0xffffff80_01000058`, grows from `12.96 MB` to `15.37 MB` (+18.6%), expands IPC message queues from **49 to 73 `GID_*` channels**, and integrates LLVC/X-OCN (`GID_LLVC_DEC_*`) and `XAVCSMP4`.
   - **External AI RTOS removed; two on-die coprocessor RTOSes added.** XR's external `adam_app.bin` (**`MP T-Kernel Version 1.00.01`**, `474 KB`) disappears on XR2 as Vivante VIP moves on-die (`PG_NPU`). In its place, XR2 adds **`subcpu2.bin`** (`510 KB` unencrypted ARM32 bare-metal RTOS for ZPD/IBIS, differing **30.91%** between R6 and A7 V) and **Cadence Tensilica `AUDIO_DSP2`** (`dsp2_txt.bin`, `596 KB` Xtensa Audio Framework `XAF` multi-threaded RTOS running **Bluetooth LE Audio LC3**, **AAC-LC**, **SBC**, and HiFi SRC — **0.00% diff**, byte-identical between R6 and A7 V).
   - **Linux MP OS & Trusted OS**: upgrades from Linux `4.9.337` (`SMP PREEMPT`) to **`5.15.179-scel-rt84` (`SMP PREEMPT_RT`)** with deterministic real-time tuning (`rt.sched_rr_timeslice_ms=10`, `manage.irqd=129`, `softirq.sirqd=1`, `workqueue.pri=1`, `RCU priority boosting`, `hwtimer jitter 0`, 16 MHz timer) alongside **ARM TF-A `bl31`** and **OP-TEE `4.7.7`** (8 PTAs + RSA-3072 signed TA `6c7aaf8c-...ta`).
2. **Direct observation — Complete BK4 physical DRAM & eSRAM load map.** Decoding all 24 boot-staged entries in R6's BK4 factory preset (`CX85300_ALLLANG.bin`) vs 22 on A7 V and 14 on R5/α6700 reveals that XR2 unifies MP and CP firmware into **`DDR0` (`0x200000000`)** plus a **512 MiB `DDR1` NUMA node 1 pool (`mem2@640000000`)** and **32.06 MiB on-die eSRAM** (2× XR's 16 MiB), with both **`bl31.dec` (`0x3fe000000`)** and **`\wole_app.bin` (`0x3fe300000`, 64 KiB)** executing out of on-die `sram2` so Wake-on-BLE stays alive while main DRAM powers down. By contrast, BIONZ XR (`CXD90057`) splits MP (`0x400000000`) and CP BK4 load addresses (`0x800000000`).
3. **Direct observation — R6-exclusive boot-staged FPGA, Dual-PD data, ECDSA battery auth, and USB-C Alt Mode.** All 14 R6 BK4 presets uniquely stage **`\pwm_fpga.bit`** (`0x214dc2000`, 52 KiB, Lattice `LCMXO3L-1300E-5WLCSP36`, `hermes_impl1.ncd`) and **`\psd_2pd.bin`** (`0x213888000`, 5.0 MiB Dual-PD calibration) into DRAM at boot. Disassembly of R6-exclusive **`libInfraBattAuth.so`** (`18.7 KB`) confirms **NIST P-256 (`prime256v1`) SHA-256 ECDSA** battery authentication (20-byte random challenge, two `EVP_PKEY_verify` calls, reading BK4 IDs `0x009200ef`, `0x0028001c`, `0x0028001b`), while R6-exclusive **`libInfraAltModeUsb.so`** (`23.0 KB`) manages dual USB-C port roles and **`KIND_TC`** (timecode) / **`KIND_RELEASE`** (wired release) Alternate Modes.
4. **External report + Direct observation cross-verification — Public teardowns & Micron `D8DNH` LPDDR5.** Public A7 V teardowns (*Hansom's Repairs*, *二手光圈*, *TheNewCamera*, *SonyAddict*) report an **AT&S** smartphone-grade HDI mainboard, full magnesium rear chassis acting as a heatsink, and monolithic **BIONZ XR2 (`CXD90201`)** with PoP-stacked Micron LPDDR5 marked **`D8DNH`** — which Micron's catalog decodes to **`MT62F1G64D4EK-023 WT:C`** (**64 Gbit = 8 GiB, 1G × 64-bit QDP, LPDDR5/LPDDR5X rated up to 8533 MT/s**). Cross-checked against firmware, A7 V `2.00` exposes **4.5 GiB** to Linux (`memmap-4G.dtsi` + `512 MiB` `mem2`; `ilc32g32m-argocp`), whereas A7R VI `1.02` exposes **6.5 GiB** (`memmap-6G.dtsi` + `512 MiB` `mem2`; `ilc48g67m-argocp`) and Sony's kernel ships `memmap-8G.dtsi`. Public A7R VI disassembly (*Kolari Vision*) documents a redesigned interior mount and panel removal sequence, though discrete A7R VI DRAM/FPGA markings remain **Unverified**.

## Multi-RTOS architecture comparison (`CXD90201` vs `CXD90057`)

```mermaid
flowchart TB
    subgraph XR2["BIONZ XR2 (CXD90201) — 6 Concurrent OS / RTOS Domains"]
        MP["MP: Quad Cortex-A53 r0p4\nLinux 5.15.179 PREEMPT_RT\n16 MHz timer · 23 CXDMA ch"]
        TEE["Secure World (EL3/EL1)\nARM TF-A BL31 (sram2)\nOP-TEE 4.7.7 (8 PTAs + 1 TA)"]
        CP["CP: 6-Core Cortex-A55\ncpapp-b.bin (OSAL 4.2 / TOMCO)\nCores 0-3 ATM · Cores 4-5 isolated\nBAM DDR prot · 17 CXDMA ch"]
        AV["Imaging RTOS (AArch64)\nav-cam.bin (ORIL v5)\n73 IPC GIDs · LLVC/X-OCN · Imola3"]
        SUB["Sub-CPU2 (ARM32 RTOS)\nsubcpu2.bin (510 KB)\nZPD Dual-PD + IBIS"]
        DSP["Audio DSPs\nAUDIO_DSP1 (888 MHz)\nAUDIO_DSP2 Tensilica XAF (592 MHz)\nLE Audio LC3 · AAC-LC · SBC"]
        WOLE["Wake-on-BLE (AArch64)\nwole_app.dec in sram2\nSurvives LPDDR sleep"]
    end

    MP <-->|"SMC / GICv3"| TEE
    MP <-->|"UIPC / GICv3 291,370 / sram1"| CP
    CP <-->|"ORIL IPC (73 GIDs)"| AV
    CP --> SUB
    MP <-->|"adsp.ko / Shared RAM"| DSP
    TEE -. "TZC-400 + bam.pta" .-> CP
```

**Direct observation.** Side-by-side breakdown of every RTOS change verified across `cpapp-b.bin`, `av-cam.bin`, `tomco.txt`, `kemco.txt`, `adam_app.bin`, `subcpu2.bin`, `bonobo.bin`, and `dsp2_txt.bin`:

| RTOS / OS Layer | BIONZ XR (`CXD90057`: A7R V `4.00` / α6700 `2.00`) | BIONZ XR2 (`CXD90201`: A7R VI `1.02` / A7 V `2.00`) | Verified Impact |
| --- | --- | --- | --- |
| **MP OS (Linux)** | `4.9.337-scel`, **`SMP PREEMPT`**, 2 MHz timer (500 ns), GICv2, no OP-TEE | **`5.15.179-scel-rt84`**, **`SMP PREEMPT_RT`**, 16 MHz timer (62.5 ns), GICv3 (`Pseudo-NMI` on A7 V `2.00`), `rt.sched_rr_timeslice_ms=10`, `manage.irqd=129`, `softirq.sirqd=1`, `workqueue.pri=1`, `RCU pri-boost`, `hwtimer jitter 0` | Hard real-time Linux preemption + 8× timer resolution + isolated EL1/EL3 TEE |
| **CP RTOS (`cpapp-b.bin`)** | **4 cores** (`tmon_cpu=0x0F`, `AUTO_TSK_MIG1..4`), `OSAL 4.2`, `17.6–17.9 MB`, no core isolation, no `cxdma_map` | **6 cores `CP_CA55`** (`tmon_cpu=0x3F`, `AUTO_TSK_MIG1..6`), `OSAL 4.2`, `19.3–19.7 MB`, **cores 4–5 migration-isolated (`*_mig_off=0x30`)**, **hardware `BAM` DDR protection**, **17-ch `cxdma_map=0xDD63C0F1`** | +50% CP cores, 2 dedicated deterministic cores, hardware DMA/DDR isolation |
| **MP ↔ CP Signaling** | Legacy GPIO ports (`cpmp_exception_port_ch=18`, `xpoweroff_port_ch=1`), IRQs `296`/`307`, `snapshotdbg` 48 MiB (α6700) | Hardware GICv3 IRQs (`291`/`370`) + shared `sram1` power-off flag (`cp_off_cmp_addr=0xFD008400`) | Removes board-level GPIO round-trips for CP exception/shutdown handshakes |
| **Imaging RTOS (`av-cam.bin`)** | AArch64 `ORIL` v5 (`0xffffffc0_01000058`), `12.96 MB` (R5) / `13.81 MB` (α6700), **49 `GID_*` IPC queues**, `OSAL_MSGQ_GID_SADRIVER` | AArch64 `ORIL` v5 (`0xffffff80_01000058`), **`15.37 MB`** (R6) / `15.30 MB` (A7 V), **73 `GID_*` IPC queues** (+49%), `GID_LLVC_DEC_*`, `XAVCSMP4`, Imola3 3-core VCD | Expanded IPC routing for hardware LLVC (ARW 6.0 / X-OCN) and 3-core video codec |
| **External AI RTOS (`adam_app.bin`)** | **`MP T-Kernel Version 1.00.01`** (`474 KB`, tasks `TSK_{GPI,HIF,OSP,REQ,SHEL,SPI}`), `cpapp` OSPI/SPI boot (`Adam_ConfigReadOctal`) | **Eliminated** (Vivante VIP integrated on-die in `PG_NPU`; `cpapp` switches to `ADAM_{CAK,XED,XHD}_DRIVER`) | Eliminates off-chip OSPI boot, external RTOS hops, and 1 MiB AXI staging SRAM |
| **ZPD / IBIS Sub-CPU (`subcpu2.bin`)** | **Absent** | **New unencrypted ARM32 bare-metal RTOS** (`510,108 B`, loaded at `0x214400000` / SRAM S1; **30.91% diff** R6 vs A7 V) | Dedicated real-time core offloads Dual-PD/Metal-PD ZPD and IBIS loop from CP |
| **AF/Lens Engine (`bonobo.bin`)** | Present (`172 KB`) | Present (`172,144 B`, **25.35% diff** R6 vs A7 V) | Body/sensor-specific AF and lens front-end tuning |
| **Audio DSP2 (`dsp2_txt.bin`)** | **Absent** | **New Cadence Tensilica `XAF` RTOS** (`596,456 B`, **0.00% diff** R6 = A7 V; `DSP-thread`/`DSP-worker`/`Threaded IRQ`; **LE Audio LC3**, AAC-LC, SBC, HiFi SRC, `LpcmCnv`) | Dedicated 592 MHz audio RTOS offloading wireless/USB/HDMI audio codecs |
| **Trusted OS (`bl31` + `tee-raw`)** | **Absent** (no OP-TEE) | **ARM TF-A `bl31`** (`sram2@0x3fe000000`) + **OP-TEE `4.7.7`** (8 PTAs: `bam`, `crypt_emmc`, `crypto_ram`, `device`, `icrypt_keymng`, `otp`, `rng`, `system` + RSA-3072 TA `6c7aaf8c-...ta`) | Hardware-enforced TrustZone crypto, inline eMMC XTS, and DDR access control |

**AXI DMA 32-channel split (Direct observation).** On both XR2 bodies, Linux (`kemco.txt` `cxdma.map=0xF0FFFEC9`, **23 channels**) and CP RTOS (`tomco.txt` `cxdma_map=0xDD63C0F1`, **17 channels**) partition the four 8-channel DesignWare AXI DMACs (`f4041000..f4044000.dmac`), overlapping on 12 shared channels (`0xD063C0C1`) across 28 active channels (`0xFDFFFEF9`), with per-channel priority (`0/3/7`) and outstanding-request depth (`osrS`/`osrD = 15`).

## Complete physical RAM & eSRAM architecture

**Direct observation.** Parsing `0110_backup/.../*.bin` (BK4 physical load table), `kemco.txt`, `tomco.txt`, `cxd90xxx.dtsi`, `cxd90057-memmap.dtsi`, and `platform.h` maps every byte of physical DRAM and on-die eSRAM across all four bodies.

### Architectural shift: Split XR (`0x400000000` / `0x800000000`) -> Unified XR2 (`DDR0` + `DDR1` NUMA + 2× eSRAM)

- **BIONZ XR (`CXD90057`)**: Uses 4 DDR controllers (`UDIF_NR_DDR=4`, `DDR0_BASE=0x400000000`) and a single **16 MiB on-die eSRAM** (`0x0fe000000`, holding `\wole_app.bin` at `0x0fe300000` and `\btnv32.bin` at `0x0fe320000`). BK4 loads MP images (`\kemco.txt`, `\vmlinux.bin`, `\av-cam.bin`) at `0x400000000+` while loading CP images and calibration data (`\tomco.txt`, `\psd.bin`, `\lensfile.bin`, `\bonobo.bin`, `\DmmCfg.bin`) at `0x800000000+` (`14` entries total).
- **BIONZ XR2 (`CXD90201`)**: Unifies all 24 (R6) / 22 (A7 V) boot-staged images inside **`DDR0` (`0x200000000`)**, exposes **`DDR1` (`0x600000000`)** via `adrs_conv.c` (`VA_DDR1 = PAGE_OFFSET + 16 GiB`) with a shared **512 MiB `MT_NORMAL_NC` reserved pool on NUMA node 1 (`memory2@640000000`)**, and doubles on-die eSRAM to **32.06 MiB** (`sram1` 64 KiB @ `0xfd000000` + `sram2` 16 MiB @ `0x3fe000000` + `sram3` 16 MiB @ `0x7fe000000`). Both **`bl31.dec` (`0x3fe000000`)** and **`\wole_app.bin` (`0x3fe300000`)** execute from `sram2`, keeping Secure Monitor and Wake-on-BLE resident while main LPDDR sleeps.

### A7R VI (`ILCE-7RM6` 1.02) physical DRAM & eSRAM layout (BK4 + `kemco.txt`)

| Physical Address Range | Size | Owner / Contents | R6 vs A7 V / R5 Difference |
| --- | --- | --- | --- |
| `0x0fd000000 .. 0x0fd00ffff` | `64 KiB` | On-die `sram1` (incl. `cp_off_cmp_addr=0xFD008400`) | XR2-only fast control SRAM |
| `0x200000000 .. 0x200080000` | `512 KiB` | Boot header, `\kemco.txt` (`0x200001000`), `boottime`, `klog` (`0x200040000`) | Shared XR2 layout |
| `0x200200000 .. 0x200cfffff` | `11.0 MiB` | `\vmlinux.bin` (Linux `5.15.179-scel-rt84`) | 2× R5's `5.5 MiB` kernel slot |
| `0x201000000 .. 0x201ffffff` | `16.0 MiB` (`:ex`) | `\av-cam.bin` (`ORIL` v5 Imaging RTOS, `15.37 MiB`) | Excluded from Linux linear map (`:ex`) |
| `0x202000000 .. 0x206000000` | `64.0 MiB` | `\tomco.txt` (`0x202040000`), `tmon` (2 MiB), IPC / shared buffers | Linux OS RAM + 40 MiB CMA @ `0x20a000000` |
| `0x20ae00000 .. 0x2111fffff` | **`100.0 MiB`** | `\cpapp-b.bin` (6-core `CP_CA55` RTOS code + runtime) | CP 32-bit VA `0x0AE00000` |
| `0x212708000 .. 0x214298fff` | `~27.6 MiB` | `\psd.bin` (15 MiB, 3× R5), `\lensfile.bin` (512 KiB), **`\psd_2pd.bin` (5 MiB, R6-only)**, `\OldAmtCL.bin`, **`\dsp1_*` (2 MiB)** | R6 uniquely reserves `5 MiB` for `IMX01D` Dual-PD (`\psd_2pd.bin`) |
| `0x214400000 .. 0x214dcefff` | `~9.8 MiB` | **`\subcpu2.bin` (512 KiB)**, `\bonobo.bin` (196 KiB), `\cpImg.dat` (3 MiB), `\defdet.bin` (5 MiB), `\SysSound.bin` (992 KiB), `\DmmCfg.bin` (100 KiB), **`\pwm_fpga.bit` (52 KiB, R6-only)** | R6 uniquely stages Lattice MachXO3L bitstream at `0x214dc2000` |
| `0x214200000 .. 0x223a00000` | `248.0 MiB` (`:uc`) | Split into 5 uncached regions on R6 (`25.99 + 64 + 64 + 56 + 38.01 MiB`, incl. `\mpImages.dat` 3 MiB) | Contiguous `248 MiB` block on A7 V |
| `0x229a00000 .. 0x22a400000` | `10.0 MiB` (`:uc`) | **`\dsp2_{dtc,itc,txt}.bin`** (`AUDIO_DSP2` Tensilica `XAF` + buffers) | XR2-only |
| `0x234100000 .. 0x24d400000` | `403.0 MiB` | `191 MiB :uc` + `212 MiB :cached` imaging/CP workspaces | A7 V uses `18 MiB :uc` + `192 MiB :cached` (`210 MiB`) |
| `0x24d400000 .. 0x2ff000000` | **`2,844.0 MiB`** (`:uc`) | Primary uncached burst / imaging ring buffer #1 | A7 V: `3,082 MiB` total; R5: `3,306 MiB` total |
| `0x300000000 .. 0x37fffffff` | **`2,048.0 MiB`** (`:uc`) | **R6-exclusive dedicated 2 GiB uncached capture buffer #2** -> **`4,892 MiB` combined** | Absent on A7 V (`memmap-4G.dtsi` ends at `0x300000000`) |
| `0x3fe000000 .. 0x3feffffff` | `16.0 MiB` | On-die `sram2`: **`bl31.dec` (`0x3fe000000`)** + **`\wole_app.bin` (`0x3fe300000`)** | 1st half of 32 MiB XR2 eSRAM |
| `0x640000000 .. 0x65fffffff` | `512.0 MiB` (`NC`) | `DDR1` `/memory2` (`numa-node-id = 1`, `arm,rmem` `MT_NORMAL_NC`) | Shared across XR2 (`cxd90xxx.dtsi`) |
| `0x7fe000000 .. 0x7feffffff` | `16.0 MiB` | On-die `sram3` | 2nd half of 32 MiB XR2 eSRAM |

### Four-camera DRAM summary

| Metric | A7R VI (`ILCE-7RM6` 1.02) | A7 V (`ILCE-7M5` 2.00) | A7R V (`ILCE-7RM5` 4.00) | α6700 (`ILCE-6700` 2.00) |
| --- | --- | --- | --- | --- |
| `DmmCfg.bin` tag | `ilc48g67m-argocp` (48 Gbit) | `ilc32g32m-argocp` (32 Gbit) | `ilc32g32g61m-ipsxcp` | `ilc8g8g26m-ipsxcp` |
| Linux-mapped DRAM (`WBI2`) | **6.5 GiB** (`6,815,744 KiB`) | **4.5 GiB** (`4,718,592 KiB`) | **4.0 GiB** (`4,194,304 KiB`) | `4.0 GiB` virt (`mem=4G`; 2 GiB class) |
| Large uncached capture buffers | **`4,892 MiB`** (`2,844 + 2,048`) | `3,082 MiB` | `3,306 MiB` | `3,324 MiB` (`memrsv`) / `1,724 MiB` CP |
| CP cached `tomco.txt` `memcfg` | **`493.02 MiB`** (+195 MiB vs A7 V) | `298.02 MiB` | `192.00 MiB` | `192.00 MiB` |
| On-die eSRAM | **`32.06 MiB`** | **`32.06 MiB`** | `16.00 MiB` | `16.00 MiB` |
| Firmware-verified DRAM PHY | **Unverified** (`MIS.bin` omitted) | **Unverified** (`MIS.bin` omitted) | **Nanya LPDDR4/4X 800/1600/3200 Mbps** | **Nanya LPDDR4/4X 800/1600/3200 Mbps** |

## R6-exclusive hardware & protocol deep-dive

**Direct observation.** Disassembly and BK4 inspection resolved three R6-exclusive subsystems absent from A7 V `2.00`:

1. **Boot-staged Lattice MachXO3L FPGA (`\pwm_fpga.bit`) & Dual-PD calibration (`\psd_2pd.bin`)**: Every one of the 14 R6 regional BK4 presets (`CX85300_*`/`CX85301_*`) stages `\pwm_fpga.bit` (`LCMXO3L-1300E-5WLCSP36`, `hermes_impl1.ncd`, 20,331 B) at `0x214dc2000` (52 KiB) and `\psd_2pd.bin` at `0x213888000` (5.0 MiB). Separately, Sony's Argo updater scripts (`us_spi_firmup.sh`, `us_dualspi_firmup.sh`, `us_zynq_firmup.sh`) list external SPI-ROM FPGAs (`lgia`, `mew`, `KAETE`, `Quaza`, `Zynq`) for sibling Argo cameras, whereas R6's `pwm_fpga.bit` is staged at boot from `nflasha3`. Its exact board-level electrical role (e.g., PWM shutter/IBIS/display timing) remains **Unverified**.
2. **NIST P-256 ECDSA battery authentication (`libInfraBattAuth.so`, `18,720 B`)**: Disassembly of `lib_pmr_custom.c` (`UPM_TSK_FRONT_BATTERY_AUTHENTICATION`) confirms it reads three BK4 entries — `0x009200ef` (128 B), `0x0028001c` (4 B), and `0x0028001b` (dynamic length via `Backup_get_datasize`) — generates a **20-byte random nonce** (`RAND_bytes(buf, 20)`), decodes a **`prime256v1` (NIST P-256)** EC public key via OpenSSL 3.0 (`OSSL_PARAM_BLD` / `EVP_PKEY_fromdata`), and runs **two SHA-256 `EVP_PKEY_verify` ECDSA checks** against the battery response.
3. **Dual-port USB-C Alternate Mode (`libInfraAltModeUsb.so`, `22,968 B`)**: `UsbInfraAltMode` coordinates `SetPortRole`, `SetAlternateMode`, and `BusPower` across `USB_ALTERNATE_MODE_ACTIVE_PORT_PORT0` and `PORT1` (`appFw.so`) for two specific Alternate Modes: **`USB_ALTERNATE_MODE_KIND_TC`** (timecode) and **`USB_ALTERNATE_MODE_KIND_RELEASE`** (wired remote release), plus unsupported-device fault reporting.

## External teardown cross-verification

All teardown observations below are labeled **External report** and cross-checked against our **Direct observation** firmware findings:

| Body | Public Teardown Source (**External report**) | Reported Physical Hardware & Thermal Architecture | Firmware Cross-Verification (**Direct observation** + **Inference**) |
| --- | --- | --- | --- |
| **A7 V (`ILCE-7M5`)** | *Hansom's Repairs* (YouTube), *二手光圈*, *TheNewCamera*, *SonyAddict*, Reddit | **AT&S** smartphone-grade high-density interconnect (HDI) mainboard; full magnesium alloy rear chassis with thermal pads turning the shell into a passive heatsink; modular dual USB-C circuitry; monolithic **BIONZ XR2 (`CXD90201`)** with **PoP-stacked Micron LPDDR5** marked **`D8DNH`**. | **Monolithic SoC confirmed** (on-die `PG_NPU`, zero `adam_app.bin`). Micron's official catalog decodes **`D8DNH`** to **`MT62F1G64D4EK-023 WT:C`** (**64 Gbit = 8 GiB, 1G × 64-bit QDP, 441-ball TFBGA LPDDR5/LPDDR5X rated up to 8533 MT/s / 4266 MHz clock**; note one secondary Reddit post cited a 24 Gbit `MT62F768M32D2DS-023` variant). **Key finding**: If A7 V mounts an 8 GiB PoP, A7 V `2.00` firmware only exposes **4.5 GiB** (`4 GiB` DDR0 + `512 MiB` DDR1 `mem2`, `ilc32g32m-argocp`) to Linux, while A7R VI exposes **6.5 GiB** (`ilc48g67m-argocp`) and Sony's kernel tree ships `memmap-8G.dtsi`. Whether the unexposed capacity is reserved for non-Linux `DDR1` engines or tier-partitioned remains **Unverified**. |
| **A7R VI (`ILCE-7RM6`)** | [Kolari Vision A7R VI Teardown and Disassembly](https://kolarivision.com/sony-a7r-vi-teardown-and-disassembly/) | Redesigned interior mount and panel-removal sequence compared to A7R V (port-side cover removed before baseplate, hidden screws under card-slot covers); tightly packed multilayer PCB and heat-dissipating alloy frame around the 66.8 MP fully stacked sensor and BIONZ XR2. | Consistent with XR2 monolithic packaging and 6.5 GiB Linux RAM map (`memmap-6G.dtsi` + `mem2`); **exact A7R VI DRAM FBGA code, PCB vendor mark, and physical Lattice `LCMXO3L-1300E` placement are not yet publicly photographed (Unverified)**. |
| **A7R V (`ILCE-7RM5`)** | [Kolari Vision A7R V Teardown Guide](https://kolarivision.com/sony-a7r-v-teardown/) | Multi-layered internal assembly with hidden screws around EVF/port-side/battery bay; PoP/MCP memory packaging over `CXD90057` (hiding discrete DRAM markings beneath shielding/stacking). | Consistent with `MIS.bin` directly confirming **Nanya LPDDR4/4X at 800 / 1600 / 3200 Mbps** on `CXD90057`, and separate `adam_app.bin` external AI processor (`hw_target=0x000000d4`). |
