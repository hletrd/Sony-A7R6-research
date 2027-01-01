# Four-camera `DmmCfg.bin` DRAM architecture, 3-core MIPS32 `Imola3` VCD, `Fusion F1` Audio DSPs, `ZSP5000HS` Vision DSP, and auxiliary subsystems

Date: 2027-01-01  
Status: **Direct observation** (static binary, DTB, kernel module, and disassembly analysis across A7R VI `1.02`, A7 V `2.00`, A7R V `4.00`, and α6700 `2.00`)  
Structured dataset: [2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.json](../../data/2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.json)

## Summary

Deep static inspection of every secondary processor firmware, memory-pool descriptor (`DmmCfg.bin`), and Linux Device Tree across all four local camera extractions resolves multiple previously open silicon questions:

1. **All 8 `DmmCfg.bin` physical DRAM/SRAM pool maps decoded**: Every camera carries separate MP (`0800_appli/setting/DmmCfg.bin`) and CP (`nflasha8/DmmCfg.bin`) pool tables storing 20-byte descriptors `(phys_lo32, phys_hi16 | mem_type16, pool_id, size_bytes, flag)`. On XR2, `flag=1` DRAM spans `0x02_0000_0000..0x03_8000_0000` (**`6,144 MiB` / `6.0 GiB`**) on A7R VI (`ilc48g67m`) vs `0x02_0000_0000..0x03_0000_0000` (**`4,096 MiB` / `4.0 GiB`**) on A7 V (`ilc32g32m`), matching `/memory@200000000` in `linux.dtb` to the exact byte.
2. **`Imola3` (`26.0 MiB`) & `Imola2` (`10.4 MiB`) VCD ISA and multi-core layout**: Both run **MIPS32 Little-Endian** (`b 0x40; mfc0 $k0, $12, 0; srl/andi 0x10; beqz 0x400`). Mapping active 64 KiB spans exposes **1 Master SPU + 3 parallel slave cores (`CORE0/1/2`)** inside `Imola3` vs **1 Master SPU + 2 slave cores (`CORE0/1`)** inside `Imola2`. Codecs are strictly **HEVC (H.265, incl. range extension), AVC (H.264), and MPEG-2** — zero AV1, VP9, VVC, ProRes, or JPEG.
3. **Audio DSP1 & DSP2 exact core identification**: `adsp.ko` directly identifies **`AUDIO_DSP2`** (`592 MHz`, byte-identical across R6 and A7 V) as a **Cadence Tensilica `Fusion F1`** DSP (`FusionF1 boot detected IRQ`) running `XOS` + `XAF` with hardware `AAC-LC`, `LC3` (BLE Audio), `SBC`, `LPCM`, and `HiFi SRC`. **`AUDIO_DSP1`** (`888 MHz`, `dsp1_txt.bin`) also runs **Cadence Tensilica Xtensa `XOS`** (`XOS Fatal error`, `16Sample_Proc`, `Frame_Proc`) and **differs** between R6 (`176,412` B) and A7 V (`176,716` B, `133,404` byte diffs) — correcting earlier assumptions of byte identity.
4. **`HLG_VDSP` (`image.vbf`) exact core identification**: An embedded toolchain stamp (`$ZSPINFO: libzdma.a -m5000hs, ZView-5.22.1-Linux64, 2067 $`) directly identifies `HLG_VDSP` as a **VeriSilicon `ZSP5000HS`** 5th-generation programmable vector DSP (absent on BIONZ XR; R6 `4,604,928` B vs A7 V `4,604,480` B differ across 30 4-KiB blocks with an identical `0x300` header).
5. **Auxiliary subsystems resolved**: `pcie_phy_fw.bin` (`16,384` B, 1,598 non-zero CR-bus `(reg, val)` pairs flashed to OSPI NOR) is **100% byte-identical across all four cameras**; `sabin/` holds hardware Stand-Alone Accelerator (`SA-BIN`) microcode & dictionaries (`idt_cam.bin` = IDT face/subject detection accelerator); `bonobo.bin` (`172,144` B) is the 6-section **CMR/IBIS voice-coil actuator DSP** firmware with binary build timestamps (`2026-01-14` R6 vs `2025-04-21` A7 V); `wole_app.dec` (`38,344` B, identical R6/A7 V) is the AArch64 bare-metal Wake-on-BLE monitor in `sram2@0x3fe300000`.

## `DmmCfg.bin` physical DRAM and SRAM architecture across four cameras

**Direct observation.** Linux loads `0800_appli/setting/DmmCfg.bin` via `insmod /usr/kmod/dmm.ko DmmConfig=$DMMCFG_FILE` (`sbin/initrc/insmod_drv2`), while the CP RTOS loads `nflasha8/DmmCfg.bin`. Starting at offset `0x50`, each file encodes 20-byte pool records `(uint32_t addr_lo, uint16_t mem_type, uint16_t addr_hi, uint32_t pool_id, uint32_t size, uint32_t flag)` terminated by `0xffffffff`:

| Camera & side | Build tag | `flag=1` DRAM window | `flag=1` DMM DRAM | `flag=2` DRAM pools | On-chip SRAM (`type 0x11/0x0a`) |
| --- | --- | --- | --- | --- | --- |
| **A7R VI CP** | `for ilc48g67m-argocp 2025/12/05` | `0x02_0000_0000..0x03_8000_0000` (6 GiB) | `5,822.0 MiB` (+ `322 MiB` OS gap = `6,144 MiB`) | `4 × 2,048 MiB` (`0x04_0000_0000..0x06_0000_0000`, pools `0x0828/0829/0831/0832`) | `9.625 MiB` (`0x03_fe00_0000..0x03_fe9a_0000`) |
| **A7R VI MP** | `for ilc48g67m-argomp 2026/01/13` | `0x02_15bfe000..0x03_8000_0000` (6 GiB) | `5,183.0 MiB` (incl. `pool 0x0642` `2,048 MiB` @ `0x03_0000_0000`) | `0` | `6.875 MiB` (`0x03_fe00_0000..0x03_fe6e_0000`) |
| **A7 V CP** | `for ilc32g32m-argocp 2025/11/05` | `0x02_0000_0000..0x03_0000_0000` (4 GiB) | `3,774.0 MiB` (+ `322 MiB` OS gap = `4,096 MiB`) | `0` | `9.625 MiB` (`0x03_fe00_0000..0x03_fe9a_0000`) |
| **A7 V MP** | `for ilc32g32m-argomp 2026/01/22` | `0x02_15bfe000..0x03_0000_0000` (4 GiB) | `3,373.0 MiB` | `0` | `6.875 MiB` (`0x03_fe00_0000..0x03_fe6e_0000`) |
| **A7R V CP** | `for ilc32g32g61m-ipsxcp 2024/01/20` | `0x08_2000_0000..0x09_0000_0000` | `3,584.0 MiB` | `4,096.0 MiB` (`0x05_0000_0000..0x06_0000_0000`, `0x001a` + `0x0012`) | `10.000 MiB` (`0xfe000000` + `0xfe800000`) |
| **A7R V MP** | `for ilc32g61m-ipsxmp 2025/07/07` | `0x04_2400_0000..0x05_0000_0000` | `3,520.0 MiB` | `0` | `6.750 MiB` (`0x00_fe00_0000..0x00_fe6c_0000`) |
| **α6700 CP** | `for ilc8g8g26m-ipsxcp 2025/01/16` | `0x08_1000_0000..0x08_4000_0000` | `768.0 MiB` | `1,024.0 MiB` (`0x05_0000_0000..0x05_4000_0000`, `0x000e`) | `10.000 MiB` (`0xfe000000` + `0xfe800000`) |
| **α6700 MP** | `for ilc32g26m-ipsxmp 2025/01/09` | `0x04_2400_0000..0x05_0000_0000` | `3,520.0 MiB` | `0` | `6.750 MiB` (`0x00_fe00_0000..0x00_fe6c_0000`) |

**Direct observation + Inference.** Cross-checking `linux.dtb` confirms `/memory@200000000` is `6,144.0 MiB` (`0x180000000`) on A7R VI vs `4,096.0 MiB` (`0x100000000`) on A7 V, with both sharing `/memory2@640000000` (`512.0 MiB` `arm,rmem`). The R6-exclusive `+2,048 MiB` physical DRAM (`0x03_0000_0000..0x03_8000_0000`) is directly mapped as `pool 0x0642` (`2,048 MiB` on MP; `1,932 MiB` + `116 MiB` `0x082b` on CP), matching the `+2 GiB` uncached capture buffer expansion seen earlier in `kemco.txt`. On R6 CP, the four `flag=2` 2-GiB entries (`0x04_0000_0000..0x06_0000_0000`, pools `0x0828/0829/0831/0832`) do not appear in `linux.dtb` or `bl31.dec` and represent non-main-bank / alias / alternate-channel address-space descriptors whose exact hardware bus backing remains **Unverified**.

## 3-core MIPS32 `Imola3` vs 2-core `Imola2` video codec firmware

**Direct observation.** `vcd_firmware_imola3.bin` (`27,262,976` B = `26.00 MiB`, `SW_VER_53_22_01_0`) is 100% byte-identical between A7R VI and A7 V, just as `vcd_firmware_imola2.bin` (`10,934,476` B = `10.43 MiB`, `SW_VER_40_11_02_0`) is 100% byte-identical between A7R V and α6700. Both begin with an identical MIPS32 Little-Endian boot vector checking `CP0 Status` (`$12`) Soft-Reset bit 20:

```text
0x0000: b     0x40
0x0040: mfc0  $k0, $12, 0
0x0044: srl   $k0, $k0, 0x10
0x0048: andi  $k0, $k0, 0x10
0x004c: beqz  $k0, 0x400
```

Scanning non-zero 64-KiB spans reveals the physical multi-core layout embedded inside each flat image:

| Region | `Imola2` (R5 / α6700, `10.43 MiB`, `2,967,781` non-zero B) | `Imola3` (R6 / A7 V, `26.00 MiB`, `4,237,371` non-zero B) |
| --- | --- | --- |
| Master SPU (MIPS32) | `0x000000..0x250000` (`2,368 KiB`) | `0x000000..0x2e0000` (`2,944 KiB`) |
| Slave `CORE0` (MBP) | `0x710000..0x7d0000` (`768 KiB`) | `0x7b0000..0x880000` (`832 KiB`) |
| Slave `CORE1` (MBP) | `0x8b0000..0x970000` (`768 KiB`) | `0xa30000..0xb10000` (`896 KiB`) |
| Slave `CORE2` (MBP) | *Absent (2-core limit)* | `0xcc0000..0xda0000` (`896 KiB`) |
| Table / tail | `0xa60000..0xa6d8cc` (`54 KiB`) | `0xf50000..0xf60000` (`64 KiB`, followed by ~10.6 MiB zero-padded DRAM reservation) |

Diffing embedded source paths (`278` files in `Imola3` vs `256` in `Imola2`, `35` `Imola3`-only) and runtime assertions establishes exact codec and pipeline capabilities:

- **Supported codecs**: **HEVC (H.265, incl. `profile.range_extension_flag_9bit`)**, **AVC (H.264)**, and **MPEG-2**.
- **Verified absent**: Zero references to **AV1**, **VP9**, **VVC (H.266)** (one raw-byte sequence matching ASCII `vvc` inside a binary table was verified non-text), **ProRes**, or **JPEG/MJPEG**.
- **New `Imola3` capabilities over `Imola2`**:
  - **3-core scheduling**: `(0 < active_imola_num) && (active_imola_num <= 3)`, `(3) > core_idx`, `core_idx <= 2`, and `(mb_core0 + mb_core1) < mb`.
  - **VEP command queues**: `m_que_enc_a_picture_vep_{cmd,uet}`, `m_que_enc_remove_ch_vep_inact`, `m_que_enc_stop_vep_terminate`.
  - **Trial encode / trial decode & stripe-slice splitting**: `enc_hevc_command_trial.c`, `enc_hevc_mbl_bps_trial.c`, `vdc_master_wa_trial_dec.c`, `wa_trial_process.c`, `enc_hevc_mbl_stripe_bps_slice.c`, and `slice_split_line_calculator.cxx`.
  - **Runtime libraries**: `MemoryManager` upgraded `3.00 -> 3.50`, `Dump` `2.01 -> 2.02`.

## Audio DSP1 / DSP2 (`Fusion F1`) and `HLG_VDSP` (`ZSP5000HS`)

**Direct observation.** All three DSP images are exclusive to BIONZ XR2 (absent on A7R V and α6700):

| DSP subsystem | Identified core & RTOS | Live clock (`WBI2`) | Firmware artifacts | R6 vs A7 V comparison |
| --- | --- | --- | --- | --- |
| **`AUDIO_DSP1`** | **Cadence Tensilica Xtensa** running **`XOS` RTOS** (`XOS Fatal error`, `16Sample_Proc`, `Frame_Proc`) | `888 MHz` | `nflasha8/dsp1_txt.bin` (`dsp1_dtc`/`itc` 0 B) | **Differs**: R6 `176,412` B (`6cfe6b24...`) vs A7 V `176,716` B (`dfcc2ff2...`), `133,404` byte diffs across common length |
| **`AUDIO_DSP2`** | **Cadence Tensilica `Fusion F1`** (`adsp.ko`: `FusionF1 boot detected IRQ`, `fusion_acodec_*`) running **`XOS` + Cadence `XAF`** (`Audio Framework (Hostless)`) | `592 MHz` | `dsp2_txt.bin` (`nflasha3`: `596,456` B; `nflasha8`: `596,376` B, `-80 B` link diff), `dsp2_dtc.bin` (`65,536` B), `dsp2_itc.bin` (`8,192` B), `kmod/adsp.ko` | **100% byte-identical** between R6 and A7 V across every `dsp2_*` binary; hardware codecs: **AAC-LC** (enc/2-ch dec), **LC3** (BLE Audio enc/dec), **SBC** (enc/dec), **LPCM** (`LpcmCnv`, up to 4ch), **HiFi Sample Rate Converter** (`src-pp`), and `VolCtrl` |
| **`HLG_VDSP`** | **VeriSilicon `ZSP5000HS`** programmable vector DSP (`$ZSPINFO: libzdma.a -m5000hs, ZView-5.22.1-Linux64, 2067 $`) | Dedicated `PG_VDSP` domain | `nflasha3/image.vbf` | **Differs**: R6 `4,604,928` B (`0661379a...`) vs A7 V `4,604,480` B (`892bdaf7...`); `0x000..0x300` header is identical, with `30` differing 4-KiB blocks in payload |

## Auxiliary subsystems (`pcie_phy_fw`, `sabin`, `bonobo`, `wole_app`)

**Direct observation.**

- **`pcie_phy_fw.bin` (`16,384` B, `sha256=963669fdc92d5714...`)**: **100% byte-identical across all four cameras (R6, A7 V, R5, and α6700)**. Contains `2,048` 8-byte `(uint32_t reg_addr, uint32_t val)` CR-bus register initialization pairs (`1,598` non-zero) written to OSPI NOR by `nor_loader_writer.sh`. `kmod/pci_endpoint_test.ko` lists PCI IDs `0x104d:0x912c` (Sony endpoint) and `0x16c3:0xedda` (Synopsys DesignWare PCIe), while `cxd90057.dtb` uses `snps,dw-pcie` and XR2 `linux.dtb` upgrades all 5 dual-mode controllers (`cxd,pcie-rc` / `cxd,pcie-ep`) with 64-bit BAR windows (`16 GiB` on `pcie4@fc000000`, `48 GiB` on `pcie3@fc800000`).
- **`sabin/` (SA-BIN hardware accelerators)**: `37` files on R6/A7 V vs `43`/`42` on R5/α6700. `nflasha3/sabin/idt_cam.bin` (`135,696` B, identical R6 = A7 V; `167,312` B, identical R5 = α6700) serves Sony's **IDT** (`Camera::IDT`, `NSX::Face::IDT_FACE_*`, `CAM_SYNC_IDTSAE`) face/animal/object detection hardware accelerator. Companion `/usr/sabin/` tables store subject dictionaries (`aed_dic*`, `aed2_dic*`, `bed_dic*`, `fdn_*`, `pdn_dic`, `scd_dic*`) and optical deconvolution PSF tables (`dcv_psf_table_still`, `movie_{2k,3k,4k,6k,8k,hdmiraw}`).
- **`bonobo.bin` (`172,144` B across all four cameras)**: Six-section firmware (`version = 06 31 31`) for the **CMR / IBIS voice-coil actuator and ring-dial DSP** (`cpapp-b.bin`: `BonoboDSP_Send`, `CBonoboRingDial`, `[EC][CMR] Astra<->CMRBonobo SIO Com Err`, `CMRBonobo Abnormal Elec Currency Err`, `CMRBonobo Thermistor Err`, `Hall_AD_0`, `HallPIDOUT_0`). Binary timestamps in section 0 record `2026-01-14 17:41:32` (R6), `2025-04-21 14:28:31` (A7 V), `2025-07-09 15:39:57` (R5), and `2023-02-03 19:59:17` (α6700). Exact CPU ISA of `bonobo.bin` remains **Unverified**.
- **`wole_app.dec` (`38,344` B, `sha256=266116fe3c6f4933...`)**: 100% byte-identical between R6 and A7 V; bare-metal AArch64 executable loaded in `sram2@0x3fe300000` (`[WoLEMAIN]`, `[WoLELIF]`). While the main camera is powered off, it toggles `wlanRegOn`/`regOn`, initializes the Qualcomm Bluetooth controller (`\hpbtfw21.tlv`, `\hpnv21g.b8c`, `\hpnv21.b8c`) over UART (`115.2 kbps -> 3 Mbps`), parses `\bt_conf.cnf` BLE bonding keys (`LE_LOCAL_KEY_*`, `LE_KEY_*`), and listens for Wake-on-BLE HCI events.
