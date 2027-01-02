# BIONZ XR2 (`CXD90201`) Sony OSS Custom Drivers, Socionext Hardware IP, and USB Ethernet Support

**Date:** 2027-01-02  
**Scope:** Static source-code audit of Sony's official GPL/OSS driver tarballs distributed on the [`ILCE-7RM6` Ver. 1.02 OSS catalog](https://oss.sony.net/Products/Linux/DI/ILCE-7RM6_Ver102.html) (`60` archives, vs `14` on `ILCE-7RM5` Ver. 4.00).  
**Structured dataset:** [2027-01-02-xr2-oss-custom-drivers-socionext-ip-and-usb-nics.json](../../data/2027-01-02-xr2-oss-custom-drivers-socionext-ip-and-usb-nics.json)

---

## Executive summary

**Direct observation.** Auditing Sony's non-kernel custom driver tarballs (`ldec.tar.gz`, `sio.tar.gz`, `cemmc-init.tar.gz`, `cryptoram.tar.gz`, `R8152-USB-ETHER-Driver.tar.gz`, and `AX88179_178A-Driver.tar.gz`) directly proves that multiple core `CXD90201` hardware IP blocks are co-developed with **Socionext Inc.** (`Copyright 2022 Sony Corporation, SOCIONEXT INC.`), documents the exact **`96 MHz` APB bus clock**, reveals a dedicated **hardware LZ77 decompression engine (`LDEC`)** and a **Socionext `NETSEC` hardware crypto engine** supporting AES, **ChaCha20-Poly1305**, and **SHA-3**, and confirms 2.5 Gbps USB Ethernet NIC driver support (`RTL8156A` and ASIX `AX88179`/`AX88179A`/`AX88279`).

---

## 1. Custom `CXD90201` / Socionext hardware IP drivers

| Tarball (`ILCE-7RM6` 1.02) | Bytes | Driver / DT `compatible` | Copyright | Hardware IP Role |
|---|---:|---|---|---|
| `ldec.tar.gz` | `23,159` | `ldec` v1.1 (`miscdevice`) | `2022 Sony Corporation, SOCIONEXT INC.` | Hardware DDR-to-DDR **LZ77 decompression** engine fed by DMAC linked lists (`LDEC_DECOMPRESS = 1`) |
| `sio.tar.gz` | `10,933` | `sio-driver` (`"cxd,sio"`) | `2022 Sony Corporation, SOCIONEXT INC.` | Dual-channel synchronous serial controller (`2,048 bps` to `12 Mbps`, `33` baud presets, `96 MHz` APB clock) |
| `cemmc-init.tar.gz` | `6,972` | `crypto-emmc-init.ko` v1.0 (`tee_bus_type`) | `2022 Sony Corporation, Socionext Inc.` | Inline eMMC AES-XTS OP-TEE PTA bridge (`7e592a35-4637-054a-62b1-746ec079ea63`) |
| `cryptoram.tar.gz` | `33,220` | `crypto_if` (`"cxd,crypto_ram"`) | `2022 Sony Corporation; 2018-2022 Socionext Inc.` | **Socionext `NETSEC`** hardware crypto offload (`skcipher`, `aead`, `shash`, plus userspace ioctls) |

### 1.1 `LDEC` — Hardware LZ77 Decompression Engine (`ldec.tar.gz`)

**Direct observation.** `ldec_drv.c`, `ldec_reg.h`, and `ldec_hw.h` implement a hardware LZ77 decompressor clocked by `ldec_pclk` and `ldec_aclk` and driven via Sony's low-level DMAC API (`dmac_sc_start` linked-list DMA).

- **Limits**: Up to `8,191` (`0x1FFF`) compressed records per job, `4,096`-byte max record size, 32-byte address alignment (`LDEC_CHECK_ALIGN = 0x1F`), and a 60-second watchdog (`60,000,000 us`).
- **MMIO register map (`0x00..0x40`)**:
  - `0x00` `LZDECOMP_DECMODE`, `0x04` `LZDECOMP_START`, `0x08` `LZDECOMP_TIMEOUT` (`0xFFFFF`), `0x0C` `LZDECOMP_RECORDS`
  - `0x10` `LZDECOMP_DESTADDR` (64-bit `DATAL`/`DATAH`), `0x18` `LZDECOMP_CURRADDR` (64-bit `DATAL`/`DATAH`)
  - `0x24` `LZDECOMP_BUSCLEAN`, `0x28..0x38` `INTEN` / `INTMSK` / `INTCLR` / `INT` / `INTRAW` (flags `SUCCESS = 0x01`, `TIMEOUT = 0x04`, `BUSERR = 0x40`)
  - `0x3C` `LZDECOMP_SRAMLIM` (initialized to `0x00FC00FB`), `0x40` `LZDECOMP_CMDQUELIM` (initialized to `0x00000808`)

**Inference.** Pairing `LDEC` with `WBI2`'s 4 KiB-aligned LZ77 sections in `nflasha5` explains how BIONZ XR2 decompresses `351.82 MB` (A7R VI) or `314.71 MB` (A7 V) snapshot-boot RAM images at high speed without bottlenecking the Cortex-A53 cores.

### 1.2 `SIO` — Dual-Channel Synchronous Serial Controller (`sio.tar.gz`)

**Direct observation.** `sio_lin.c`, `sio.h`, and `pbl_sio.h` drive two hardware serial channels (`D_CH_0`, `D_CH_1`, DT `compatible = "cxd,sio"`):

- **Direct APB clock proof**: `sio_lin.c` defines `#define D_APB_1CLK_NS 11 // APB 96MHz about 10.4ns`, confirming a **`96 MHz` APB peripheral bus clock** on `CXD90201`.
- **Registers (`0x00..0x50` + `0x100`)**: `SIOCS`, `SIOM`, `SIOSA`, `SION`, `SIOEN`, `SIOBGC0/1`, `SIOCKST0/1/EN`, `SIOICK0/1/EN`, `SIOIDLY0/1/EN`, `SIOCSCNT`, `SIOCSINT0/1`, `SIOPOL`, `CSSEL`, and `0x100` `DATABUF`.
- **Baud rates & ioctl interface**: `33` preset baud rates from `2,048 bps` to `12,000,000 bps` (including `1,263,158`, `8,250,000`, `9,750,000`, and `12,000,000 bps`), exposed via ioctl magic `'g'` commands `0..17` (`SIO_MASTER_TRANSFER`, `SIO_BAUD`, clock dividers `ICK16/32/64/128`, MSB/LSB order, chip-select `CSSEL0..2`, inverted SCK).

### 1.3 `cemmc-init` — Inline eMMC AES-XTS OP-TEE Bridge (`cemmc-init.tar.gz`)

**Direct observation.** `crypt_emmc_init*.{c,h}` is the exact C source for `crypto-emmc-init.ko`, confirming every detail previously disassembled from `tee-raw.dec` and adding exact command/PM semantics:

- **OP-TEE PTA binding**: Binds on `tee_bus_type` to `UUID_INIT(0x7e592a35, 0x4637, 0x054a, 0x62, 0xb1, 0x74, 0x6e, 0xc0, 0x79, 0xea, 0x63)` with `TEE_IOCTL_LOGIN_PUBLIC`.
- **Commands**:
  - `CRYPT_EMMC_PTA_CMD_INIT (0x1)`: passes `unit_size` (`16 B .. 0x1ffffff0 B`, 16-byte multiple) via `TEE_IOCTL_PARAM_ATTR_TYPE_VALUE_INPUT`, followed by `eMMC_CRYPT_KEY_SET()`.
  - `CRYPT_EMMC_PTA_CMD_SETKEY (0x2)`: passes `key1` and `key2` (`16 B` each for AES-XTS-128 or `32 B` each for AES-XTS-256) in TEE shared memory, then scrubs both shared memory and caller buffers with `memzero_explicit`.
- **Clocks, reset, and resume paths**: Requests `aclk`, `s_pclk`, `ns_pclk`, and an exclusive reset line (bypassed under `CONFIG_ARCH_CXD90XXX_FPGA`). On `resume_early`, distinguishes **Hot Resume** (`pm_is_mem_alive() == 1`, re-runs `cryptEmmcInit_init()` on existing TEE session) from **Snapshot Boot (`SSB`)** (tears down and re-opens the TEE session before re-initializing inline eMMC crypto).
- **Internal Sony build-system taxonomy**: Its `Makefile` documents Sony's six platform build rules: `BUILD_RULE_HOST_USERSPACE` (MainLSI userspace), `BUILD_RULE_HOST_DRIVER` (MainLSI Linux driver), `BUILD_RULE_LIRO` (LIRO RTOS), `BUILD_RULE_MP_LIRO` (`IPS-X MP` LIRO), `BUILD_RULE_CP` (`IPS-X CP`), and `BUILD_RULE_PROISP` (`Dpro proisp` — matching `diadem-pro`).

### 1.4 `cryptoram` — Socionext `NETSEC` Hardware Crypto Engine (`cryptoram.tar.gz`)

**Direct observation.** `crypto_if_driver.c`, `crypto_ram_core.c`, and `crypto_ram_{skcipher,aead,shash}.c` wrap a **Socionext `NETSEC`** descriptor-ring crypto accelerator (`compatible = "cxd,crypto_ram"`, `256` descriptors per ring, `CRYPTO_RAM_SCAT_NUM_MAX = 16`, priority `CRYPTO_RAM_ALG_PRIORITY = 10000`):

- **Linux Crypto API offload (`13` algorithms)**:
  - `skcipher`: `ecb(aes)`, `cbc(aes)`, `ctr(aes)` (128/256-bit keys)
  - `aead`: `gcm(aes)`, `ccm(aes)`, **`rfc7539(chacha20,poly1305)`**
  - `shash`: `md5`, `sha256`, `sha384`, `sha512`, **`sha3-256`, `sha3-384`, `sha3-512`**
- **Userspace ioctl interface**: Magic `'C'` commands `0..9` (`INIT`, `EXIT`, `SET_CRYPTO_PARAM`, `SET_ENC_PARAM`, `SET_DEC_PARAM`, `SET_AUTH_PARAM`, `EXECUTE`, `CANCEL`, `RELEASE_DRV`, `WAIT_COMPLETION`), supporting up to `255` (`CRYPTO_DATA_NUM_MAX`) batched scatter-gather items per request.

---

## 2. USB Ethernet NIC driver support (`R8152` and `AX88179`)

**Direct observation.** Sony ships two out-of-tree USB Ethernet drivers on `ILCE-7RM6` 1.02 (both absent from `ILCE-7RM5` 4.00's 14-archive OSS catalog):

- **Realtek `R8152-USB-ETHER-Driver.tar.gz`** (`114,881` B): Driver `r8152v.c` **`v2.19.2 (2024/10/21)`**, covering `RTL_VER_01..RTL_VER_17` (`RTL8152`, `RTL8153`, and **`RTL8156A`**) with **`SPEED_2500` (2.5 Gbps)** support.
- **ASIX `AX88179_178A-Driver.tar.gz`** (`70,606` B): Driver **`v3.4.0`**, covering `AX88179`, `AX88179A`, `AX88178A`, `AX88772D`, and including the `ax88279_programmer.c` utility for the 2.5 Gbps `AX88279` family.

---

## Verification & limits

- **Direct observation**: All register names, offsets, clock comments, UUIDs, command IDs, algorithm lists, and driver versions were extracted directly from Sony's official `ILCE-7RM6_Ver102` OSS tarballs.
- **Unverified**: Live throughput of `LDEC`, `NETSEC` `cryptoram`, and 2.5 Gbps USB-C Ethernet dongles (`RTL8156A`/`AX88279`) on a retail A7R VI body has not been measured on hardware.
