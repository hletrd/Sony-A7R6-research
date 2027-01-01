# BIONZ XR2 (`CXD90201`) live `WBI2` RAM forensics, `initrd` early-boot chain, 10 OP-TEE PTAs, `ASBI` `.drf` envelopes, and `DmmCfg.bin` `flag=0x2` resolution

Date: 2027-01-02  
Classification: **Direct observation** (with **Inference** and **Unverified** limits labeled explicitly)  
Structured dataset: [2027-01-02-xr2-wbi2-live-boot-optee-ptas-and-dmm-flag2.json](../../data/2027-01-02-xr2-wbi2-live-boot-optee-ptas-and-dmm-flag2.json)

## Research questions

1. What live factory-camera runtime structures (loaded kernel modules, complete `dmesg` boot/warm-boot trace, `LIRO`, `ALFReD`, `UDIF` suspend/resume order) sit inside the LZ77-inflated `nflasha5` `WBI2` RAM snapshots of A7R VI (`ILCE-7RM6` 1.02) and A7 V (`ILCE-7M5` 2.00)?
2. How does Linux early boot (`initrd.img`) bring up inline AES-XTS eMMC encryption, OP-TEE (`tee-raw.dec`), and NVMe/CFexpress, and what is the descriptive layout of the `ASBI` `.drf` boot envelopes?
3. What does the `flag=0x2` field on R6 CP `DmmCfg.bin`'s four `2,048 MiB` extents (`0x04_0000_0000..0x06_0000_0000`) signify in `dmm.ko` and across camera generations?

## Inputs and environment

- Local read-only static inspection using Python `3.14+`, Apple `objdump`, and a standalone C decompressor compiled directly from Sony's published GPL `lib/lz77/lz77_inflate.c` and `include/linux/warmboot.h` against unmodified unpacked firmware packages (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILCE-7RM5` `4.00`):
  - `nflasha5` `WBI2` (`102,317,504` B compressed -> `351,817,728` B inflated on R6; `93,401,152` B -> `314,712,064` B on A7 V).
  - `nflasha3/initrd.img`, `nflasha3/tee-raw.dec` (`1,306,480` B), `nflasha3/{bl31,tee-raw,wole_app}.drf` (`1,536` B each), `/usr/kmod/dmm.ko` (`121,168` B), and `nflasha8/DmmCfg.bin` / `0800_appli/setting/DmmCfg.bin`.
- No camera was connected, written to, or rebooted. Internal build-host identifiers and factory eMMC serials observed in raw `WBI2` logs are omitted from public records.

## 1. Live `WBI2` factory-camera RAM forensics (`nflasha5`)

**Direct observation.** Using Sony's exact `wb_header` / `wb_section` layout (`sector_size = 0x200`, LZ77-compressed 4 KiB pages starting at `0x200`, `wb_section` table at `0x200 + align(r_data_size, 0x200)`), both factory-camera warm-boot RAM snapshots inflate completely (`1,407` sections / `351.82 MB` on R6; `1,225` sections / `314.71 MB` on A7 V) and yield the complete Linux `5.15.179-scel-rt84` `printk` ring buffer (`510` records on R6; `515` on A7 V) and live `struct module` list:

| Telemetry item | A7R VI (`ILCE-7RM6` 1.02) | A7 V (`ILCE-7M5` 2.00) |
| --- | --- | --- |
| Live `dmesg` records decoded | `510` | `515` |
| Live loaded kernel modules | **`49`** (100% identical set) | **`49`** (100% identical set) |
| Linux `Memory:` available / total | `269,008 KiB` / `6,815,744 KiB` (`6.5 GiB`, `6,505,776 KiB` reserved + `40 MiB` CMA) | `235,240 KiB` / `4,718,592 KiB` (`4.5 GiB`, `4,442,392 KiB` reserved + `40 MiB` CMA) |
| `CPU features` diff | `GIC sysreg`, `32-bit EL0`, `CRC32` | Adds **`IRQ priority masking`** (GICv3 Pseudo-NMI) |
| `ALFReD` eMMC FTL driver version | `ALFReD (v241206)` | `ALFReD (v251219)` |
| `LIRO` (`liro.ko`) imaging RTOS loader | `LIRO (liro) rev: IPSX64`, `Param:adrs=201000000` (boots `av-cam.bin`, `OSAL`, `Backup 2`, WBI `cp_backup` `226,703` B) | Same `LIRO rev: IPSX64`, `Param:adrs=201000000` |
| `UPM` MP↔CP IPC mailbox | `base addr=0xFD008000`, `size=16384` (`16 KiB` in `sram1`), **`IRQ 75`**, `upm_bootmode = BIS` | Identical |
| `GICv3` & SPI probes | `480 SPIs`, `16 PPIs`, CPU0–3 redistributors `0xf4480000..0xf44e0000`; `ARM PL022` ID `0x00341022` (`0xf1a42000`) + 3× `dw_spi_mmio` (`0xf1a34000..6000`) | Identical |
| Encrypted VFAT partitions (`cnflasha*`) | `cnflasha2, 3, 8, 9, 10, 11, 12, 16, 18, 20, 22` (`11` AES-XTS VFAT partitions) | Same partition scheme |
| `wlanMemoryAllocator` pre-alloc | `4 × 65,536 B` (`256 KiB`) `GFP_ATOMIC` DMA buffers for QCA2066 Wi-Fi 6E | Identical |
| `sony_usb_init` | `CXD4132` | Identical |

### Live loaded kernel modules (`49` modules, R6 == A7 V) and two-stage `ssboot` capture

**Direct observation.** All `49` live kernel modules resident at snapshot capture are identical between R6 and A7 V: `adsp`, `backup`, `cdrom`, `codec_drv`, `compass`, `crypto_drv`, `crypto_emmc`, `crypto_emmc_init`, `devno`, `dmm`, `emmc`, `grm_ma`, `icdt`, `indctr`, `input`, `ioexp`, `kikilog`, `ldec`, `liro`, `mcmn_drv`, `mmc_drv`, `ms_drv`, `nvme`, `nvme_core`, `osal_uipc`, `osal_ulogio`, `osal_utm`, `sata`, `scsi_common`, `scsi_mod`, `sd_mod`, `sr_mod`, `stream`, `stream2`, `udate`, `uipcpub_if`, `upm`, `usb_buspwr`, `usb_current`, `usb_extcmd`, `usb_pmg1`, `usb_portMonitor`, `usb_storage`, `usbg_buspower`, `usbg_sen`, `utimer`, `wlanMemoryAllocator`, `xhci_hcd`, `xhci_plat_hcd`.

The live log captures Sony's two-pass **`ssboot` (`BIS`)** factory snapshot generation: pass 1 suspends all 37 `UDIF` drivers (including `liro` saving `av-cam.bin` state via `ft_backup`/`cp_backup`), triggers `WARMBOOT` (`gicv3_restore: PPI`, secondary CPUs 1–3 online, `eMMC: HS400 mode`), runs `ssboot: optimizing image` to drop reclaimable pages, and executes pass 2 skipping the 26 already-suspended upper drivers and suspending the 11 low-level hardware drivers in exact sequence: `emmc` -> `cmmc` -> `dma` -> `pcidma` -> `fusb_otg` -> `pcie` -> `hwtimer` -> `wdt` -> `cpuint` -> `gpioint` -> `gpio`.

## 2. Linux `initrd.img` early-boot pipeline

**Direct observation.** `nflasha3/initrd.img` (`chassis = CXD90201`, `version.txt = 35030_04.2026091002`) defines the exact cold-boot bring-up sequence:

1. `/sbin/init` mounts `/proc` and executes `/sbin/initrc/insmod_drv1`:
   - `insmod /kmod/devno.ko`
   - `insmod /kmod/crypto-emmc-init.ko unit_size=0x200` (Sony + Socionext OP-TEE client driver; opens a session to `crypt_emmc.pta` to provision the hardware AES-XTS eMMC engine at 512-byte sector granularity)
   - `insmod /kmod/crypto-emmc.ko unit_size=0x200`
   - `insmod /kmod/emmc.ko tbl=0xFFFFFF8003E00000`
2. `setup_nflash` symlinks `/dev/pnflasha*` (plaintext) and `/dev/cnflasha*` (inline AES-XTS encrypted) nodes to `/dev/nflasha*`.
3. `setup_rootfs` mounts `/dev/nflasha7` (`ext2 ro`) on `/rootfs`, executes `pivot_root`, frees `/dev/ram0`, and hands off to `/sbin/init2`.
4. `/sbin/init2` mounts `/sys`, `/sys/kernel/debug`, `fstab` (`/setting`, `/system`, `/cp`, `/sec` `noexec`, `/tmp`, `/log`, `/cert`, `/usr` `ext2 ro`, `/lens`), `fstab.ext` (`/etc`, `/var`, `/run` on `nflasha10`), and `/tmp_wbshd` (`tmpfs`); starts **`tee-supplicant -t ta -d`**; executes `insmod_drv2` (`36` modules including `dmm.ko DmmConfig=/setting/DmmCfg.bin` and **`nvme.ko max_host_mem_size_mb=0`**, explicitly disabling NVMe Host Memory Buffer on CFexpress Type A cards); runs `setup_bis || setup_senser`; and spawns `/usr/bin/bootin.elf &`.

## 3. All 10 OP-TEE PTAs and static Secure World MMU map

**Direct observation.** Inspecting `nflasha3/tee-raw.dec` (link VA base `0x210020000`) resolves the complete table of **`10` built-in Pseudo Trusted Applications (PTAs)** (`0x137a28..0x137cf8`, stride `0x48` B) and **`11` static Secure World MMU mappings** (`0x1378c8..0x137a28`, stride `0x20` B):

| # | PTA Name | UUID | Flags | Role / Evidence |
| ---: | --- | --- | --- | --- |
| 1 | `rng.pta` | `ab7a617c-b8e7-4d8f-8301-d09b61036b64` | `0x031c` | Hardware TRNG (`TRNG_BASE 0xf4000000`) |
| 2 | `bam.pta` | `b762647c-79e5-9237-688b-a4dffa704c11` | `0x021c` | Bus Access Monitor (DDR protection) |
| 3 | **`crypt_emmc.pta`** | **`7e592a35-4637-054a-62b1-746ec079ea63`** | `0x021c` | **Matched directly to `crypto-emmc-init.ko` `.rodata` UUID**; runs `crypto_xts_{set_enc_key,gen_dec_key,erase_key,exec_self_test}` |
| 4 | `otp.pta` | `c1ede7e0-4484-4982-b77c-7fbb62a10d84` | `0x021c` | One-Time Programmable eFuse / OTP |
| 5 | `crypto_ram.pta` | `ab7a617c-b8e7-4d8f-8301-d09b61181877` | `0x021c` | `cxd,crypto_ram` hardware crypto RAM |
| 6 | `device.pta` | `7011a688-ddde-4053-a5a9-7b3c4ddf13b8` | `0x001c` | Upstream OP-TEE device enumeration |
| 7 | `secstor_ta_mgmt` | `6e256cba-fc4d-4941-ad09-2ca1860342dd` | `0x001c` | Secure-storage TA management |
| 8 | `system.pta` | `3a2f8978-5dc0-11e8-9c2d-fa7ae01bbebc` | `0x011c` | Upstream OP-TEE system PTA |
| 9 | `socket` | `3b996a7d-2c2b-4a49-a896-e1fb5766d2f4` | `0x011c` | Upstream OP-TEE socket PTA |
| 10 | **`icrypt_keymng.pta`** | `99b6dcb3-c8ef-43a5-8db2-9776d0dddeef` | `0x021c` | Sony iCrypt hardware key manager |

OP-TEE's static Secure World MMU table explicitly maps `DRAM0_BASE` (`0x2_0000_0000`, size `0x1_FE00_0000` = `8,160 MiB`, matching `memmap-8G.dtsi`), `CONSOLE_UART_BASE` (`0xfc400000`), `GIC_BASE` (`0xf4400000`), `TZC400_BASE` (`0xf4000000`), `KGT_AREA_START` (`0xf1800000`, Key Generation Table), `SECSRAM_AREA_START` (`0xf1a00000`), `DDRPHY_AREA_START` (`0xf2000000`, `20 MiB`), `SCU_BASE` (`0xfc400000`), `TRNG_BASE` (`0xf4000000`), `COH_RAM_BASE` (`0x2_1100_0000`, `2 MiB`), and `TEE_SHMEM_START` (`0x2_1280_0000`, `24 MiB`).

## 4. `ASBI` `.drf` boot envelopes (`bl31.drf`, `tee-raw.drf`, `wole_app.drf`)

**Direct observation.** Each secure EL3/TEE/WoLE payload in `nflasha3` (`bl31`, `tee-raw`, `wole_app`) ships as a triplet: encrypted `.bin`, plaintext `.dec` (identical byte length), and a `1,536`-byte `.drf` envelope carrying magic `"ASBI"` (`0x49425341`):
- `0x000..0x027`: Magic `"ASBI"`, zero word, and two 16-byte nonce/descriptor fields (zero-padded at `+0x14` and `+0x24`, differing per build even when `wole_app.dec` is identical between R6 and A7 V).
- `0x028..0x087`: Two consecutive **identical 48-byte blocks** (`drf[0x28:0x58] == drf[0x58:0x88]`, byte-identical between R6 and A7 V for each payload).
- `0x088..0x0a7`: 32-byte build-specific digest/tag (does not match raw `SHA-256(.dec)` or `SHA-256(.bin)` directly).
- `0x0a8..0x1ff`: Zero-padded; `0x200..0x527`: `808`-byte cryptographic signature/certificate trailer (differing between R6 and A7 V); `0x528..0x5ff`: zero-padded.

## 5. Resolution of `DmmCfg.bin` `flag=0x2` extents (`0x04_0000_0000..0x06_0000_0000`)

**Direct observation.** Disassembling `dmm.ko` (`dmm_ext_tbl_Init` and `dmm_unit_ctrl_GetExtentAreaInfo` at `0xa5d8..0xa5f0`) proves the exact 20-byte (`0x14`) `DmmCfg.bin` extent descriptor layout starting at offset `0x50`:
- `+0x00` (`u32`): `phys_addr_lo`
- `+0x04` (`u16`): `mem_type` (`0x0014` DDR, `0x0011`/`0x000a` eSRAM, `0x000d` MP low DDR)
- `+0x06` (`u16`): `phys_addr_hi` (`phys_addr = (u64(hi) << 32) | lo`)
- `+0x08` (`u32`): `unit_id` (terminated by `0xffffffff`)
- `+0x0c` (`u32`): `size_bytes`
- `+0x10` (`u32`): **`bank_flag`** (`0x00000001`, `0x00000002`, or `0x00010000`)

Cross-comparing `bank_flag` across R5 CP, A7 V CP, and R6 CP resolves its meaning cleanly:

| `bank_flag` | A7R V (`ILCE-7RM5` CP, `ilc32g32g61m`) | A7 V (`ILCE-7M5` CP, `ilc32g32m`) | A7R VI (`ILCE-7RM6` CP, `ilc48g67m`) | Verified role |
| --- | --- | --- | --- | --- |
| `0x00000001` | 13 extents in `0x8_2000_0000..` (`DDR0`) | 14 extents in `0x2_0000_0000..0x3_0000_0000` (`4 GiB`) | 14 extents in `0x2_0000_0000..0x3_8000_0000` (`6 GiB`) | **Primary DRAM bank (`DDR0`)** |
| **`0x00000002`** | **2 extents at `0x5_0000_0000` (`1,116 + 2,980 = 4,096 MiB` = `DDR1`)** | **0 extents** | **4 extents (`0x0828`, `0x0829`, `0x0831`, `0x0832`, `2,048 MiB` each across `0x4_0000_0000..0x6_0000_0000`, each backed by a 400-byte rule block at `0x38ac..0x3d5c`)** | **Secondary DRAM / memory-bank domain** |
| `0x00010000` | 2 extents at `0xfe000000` (`10 MiB`) | 3 extents at `0x3_fe00_0000` (`9.625 MiB`) | 3 extents at `0x3_fe00_0000` (`9.625 MiB`) | **On-die eSRAM** |

## Conclusions and limitations

- **Direct observation**: Live `WBI2` RAM forensics confirm the exact `49` loaded kernel modules, `11` AES-XTS encrypted VFAT partitions (`cnflasha*`), `LIRO rev: IPSX64` booting `av-cam.bin`, `UPM` `sram1@0xFD008000` + `IRQ 75`, `nvme.ko max_host_mem_size_mb=0`, all `10` OP-TEE PTAs (`crypt_emmc.pta` matching `crypto-emmc-init.ko`), OP-TEE's static Secure World MMU map, and `DmmCfg.bin` `flag=0x2` designating the secondary DMM memory-bank domain.
- **Unverified**: Whether R6 CP's four `flag=0x2` `2,048 MiB` windows (`0x04_0000_0000..0x06_0000_0000`) are backed by additional physical LPDDR5 ranks beyond Linux's `6.5 GiB` view or represent an uncached/bus-aliased DDR aperture requires hardware register dumps or physical DRAM teardown verification.

## Sources

- Unpacked official firmware (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILCE-7RM5` `4.00`) and Sony GPL Linux `5.15.179` (`lib/lz77/lz77_inflate.c`, `include/linux/warmboot.h`).
- Structured dataset: [2027-01-02-xr2-wbi2-live-boot-optee-ptas-and-dmm-flag2.json](../../data/2027-01-02-xr2-wbi2-live-boot-optee-ptas-and-dmm-flag2.json).
- Related records: [`DmmCfg`, `Imola3` & DSPs](../research/2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.md) · [Core architecture & live WBI2 clocks](../research/2026-12-31-xr2-core-performance-clocks-and-wbi-telemetry.md) · [Consolidated findings](../findings.md).
