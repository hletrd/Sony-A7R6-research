# BIONZ XR2 (`CXD90201`) Qualcomm `QCA2066` / Murata `2CX` Wi-Fi 6E, `2x2` Chainmask Precedence, and 21-Region 6 GHz Activation Matrix

**Date:** 2027-01-02  
**Scope:** Static source-code and binary audit of Sony's official `wlanDriver.tar.gz` (`14.77 MB`), `/lib/firmware/` (`amss.bin`, `m3.bin`, `regdb.bin`, `BDF/`, `qcom_cfg.ini`), `/lib/netconf/{db.txt,ccodeno.txt}`, `libWlanResource.so`, `libNetService.so`, and all 14 regional BK4 presets across `ILCE-7RM6` 1.02, `ILCE-7M5` 2.00, and `ILCE-7RM5` 4.00.  
**Structured dataset:** [2027-01-02-xr2-wifi6e-qca2066-2cx-chainmask-and-regional-6ghz.json](../../data/2027-01-02-xr2-wifi6e-qca2066-2cx-chainmask-and-regional-6ghz.json)

---

## Executive summary

**Direct observation.** This analysis resolves the static side of **Open Question #4** (`gEnable2x2=1` vs `gSet{Tx,Rx}Chainmask1x1=1` and regional 6 GHz activation):

1. **Exact wireless hardware & firmware**: Both A7R VI `1.02` (regulatory model `WW187397`) and A7 V `2.00` (regulatory model `WW486983`) run Qualcomm **`QCA2066`** (`wlanDriver_qca2066`, `amss.bin` `WLAN.HSP.1.1-04338-QCAHSPSWPL_V2_SILICONZ_CE-1`, `6490.wlanfw.eval_v2_TOQ`) on a **Murata Type `2CX`** module (`bdwlan_2cx_{HH,HS,SH,SS}.e8c`, compiled `20251006`). Every firmware blob (`amss.bin`, `m3.bin`, `Data.msc`, `regdb.bin`, `qcom_cfg.ini`, and all 8 BDFs) is **100% byte-identical** between A7R VI `1.02` and A7 V `2.00`.
2. **`2x2` MIMO vs `1x1` chainmask precedence solved in C source**: In `wlan_mlme_api.c:960`, `wlan_mlme_configure_chain_mask_supported()` **returns `false`** whenever `(enable2x2 && !enable_bt_chain_sep)` is true. Because `qcom_cfg.ini` sets `gEnable2x2=1` and leaves `gEnableBtChainSeparation` at default `0`, **`gSetTxChainmask1x1=1` and `gSetRxChainmask1x1=1` are never programmed into firmware** unless `gEnable2x2` is disabled or the BDF reports `num_rf_chains != 2` (`wlan_hdd_main.c:1906`).
3. **Complete 21-region 6 GHz matrix extracted from `/lib/netconf/db.txt` (`241203`)**: A7R VI `1.02` and A7 V `2.00` ship an identical `9,075`-byte `db.txt` enabling **6 GHz Wi-Fi 6E (`160 MHz`, `23 dBm`, `NO-OUTDOOR`, `NO-IR`)** in **`11` of `21` country profiles** (vs **`0` of `21`** on A7R V `4.00`), mapped directly to the 14 regional BK4 presets via `BK4 0x00a5000c` and `/lib/netconf/ccodeno.txt`.

---

## 1. Silicon, firmware, and `wlanDriver.tar.gz` findings

**Direct observation.**

- **Build target & memory allocator**: `wlanDriver/driver/wlanDriver_qca2066/wlanDriver/Kbuild` checks `# if Build target is diadem-pro, use wlanMemoryAllocator`. `wlanMemoryAllocator.c` pre-allocates **`4 × 64 KiB = 256 KiB`** (`GFP_ATOMIC`) at module load to guarantee contiguous DMA buffers.
- **Standard vs GlobalFoundries BDF copies**: `cnss2/qmi.c` loads `bdwlan.e8c` (standard silicon) or `bdwlang.e8c` (`GF_ELF_BDF_FILE_NAME_PREFIX`, GlobalFoundries silicon). Inside `/lib/firmware/BDF/`, all four `bdwlang_2cx_{HH,HS,SH,SS}.e8c` files (`59,956` B each, ARM32 ELF wrapping a `0xe344`-byte `.data` payload, embedded symbol `_binary_bdwlan_2cx_*_20251006_bin_start`) are **byte-identical** to their corresponding `bdwlan_2cx_*.e8c` files.
- **BDF power-profile selection (`libWlanResource.so`)**: Disassembling `WlanResourceQCA2066::bdf_table` (`0x764c..0x7794`) and `setting_powermode_ccode()` maps the 2-bit power-mode index to the four BDF files:
  - `0` -> `BDF/bdwlan_2cx_SS.e8c` (`2,309` bytes different from `HH`)
  - `1` -> `BDF/bdwlan_2cx_HH.e8c`
  - `2` -> `BDF/bdwlan_2cx_SH.e8c` (`638` bytes different from `HH`)
  - `3` -> `BDF/bdwlan_2cx_HS.e8c` (`1,808` bytes different from `HH`)
- **R6 vs A7 V `libWlanResource.so` diff**: Both libraries are `77,168` B and differ by only **`23` bytes** — the 20-byte ELF BuildID plus a 1-slot BKID index shift (`0x02cf00d4`/`0x02cf00d5` on A7R VI vs `0x02cf00d5`/`0x02cf00d6` on A7 V in `convertPowerModeToPowerModeEachFreq()` and `IsStartableOnInit()`).
- **BayHub bridge flag (`BK4 0x00f90af3`)**: `WlanResourceQCA2066::isUseBayhub_qca2066()` reads `BK4 0x00f90af3` and returns `val != -1`. Decoded values: **`0x00000042` (active) on A7R VI**, **`0x0000000b` (active) on A7 V**, and **`0xffffffff` (disabled) on A7R V `4.00`**.
- **Clarifying `oem_6g_support_disable=0`**: In `core/hdd/src/wlan_hdd_cfg.c:547-555`, `hdd_set_oem_6g_supported()` passes `oem_6g_support_disable` exclusively to `ucfg_wifi_pos_set_oem_6g_supported()` (Qualcomm's Wi-Fi Positioning / RTT 6 GHz flag), rather than acting as the global 6 GHz Wi-Fi switch. Regional 6 GHz availability is controlled by `/lib/netconf/db.txt`, `regdb.bin` (`208` country records, `55` 6 GHz frequency rules spanning `5925–7125 MHz`), and `BK4 0x00a5000c`.

---

## 2. Complete 21-entry `/lib/netconf/db.txt` (`241203`) 6 GHz matrix

**Direct observation.** `/lib/netconf/db.txt` (`9,075` B, byte-identical between A7R VI `1.02` and A7 V `2.00`; expanded from `7,302` B on A7R V `4.00` which had `0` 6 GHz entries) defines GO (Group Owner / AP) and STA (Station / Client) regulatory pairs keyed by `/lib/netconf/ccodeno.txt` (`1..39`):

| Country Code | `ccodeno` | Sony Sales Region Label | Role | 5 GHz | 6 GHz (Wi-Fi 6E) | 6 GHz Band & Limit (`NO-OUTDOOR`, `NO-IR`) |
|---|---:|---|---|---:|---:|---|
| `US` / `UM` | `18` / `25` | `UC2` (North America) | GO / STA | Yes | **Yes** | **`5945–7125 MHz @ 160 MHz` (`23 dBm`, UNII-5/-6/-7/-8)** |
| `JP` / `XA` | `3` / `23` | `J1` (Japan) | GO / STA | Yes | **Yes** | **`5945–6425 MHz @ 160 MHz` (`23 dBm`, UNII-5)** |
| `AF` (`XA` STA) | `14` (`23`) | `CEC` / `AP2` (Europe / Asia-Pacific) | GO (STA) | Yes | **Yes** | **`5945–6425 MHz @ 160 MHz` (`23 dBm`, UNII-5)** |
| `AX` / `AL` | `19` / `26` | `E38` | GO / STA | Yes | **Yes** | **`5945–6425 MHz @ 160 MHz` (`23 dBm`, UNII-5)** |
| `BS` / `BH` | `36` / `37` | `E38 / NEW2` | GO / STA | Yes | **Yes** | **`5945–6425 MHz @ 160 MHz` (`23 dBm`, UNII-5)** |
| `AG` / `AR` | `30` / `31` | `KR2` (South Korea) | GO / STA | Yes | **Yes** | **`5945–6425 MHz @ 160 MHz` (`23 dBm`, UNII-5)** |
| `DZ` / `AS` | `27` / `29` | `CN1 / CN2` (China) | GO / STA | Yes | No | — |
| `AI` (`AS` STA) | `28` (`29`) | `JE3` (Overseas / Tourist) | GO (STA) | Yes | No | — |
| `AM` / `AU` | `32` / `33` | `IN5 / NEW1` (India / FS1) | GO / STA | Yes | No | — |
| `AT` / `AZ` | `34` / `35` | `LA5 / NEW2` | GO / STA | Yes | No | — |
| `AE` / `AN` | `38` / `39` | `LA5 / NEW2` (Latin America) | GO / STA | Yes | No | — |
| `AD` | `9` | `AF1` | GO / STA | **No** | **No** | **2.4 GHz only (`2402–2482 MHz @ 20 MHz`, `20 dBm`)** |

---

## 3. All 14 A7R VI regional BK4 presets mapped to STA Wi-Fi bands

**Direct observation.** Reading `BK4 0x00a5000c` across all 14 `CX85300_*` / `CX85301_*` BK4 presets in A7R VI `1.02` (`0x00a50007 = 0x00`, `0x00a50009 = 0x00`, `0x00a5000a = 0x01`, `0x00f90af3 = 0x42` across all 14 presets):

| A7R VI BK4 Presets | `0x00a5000c` | STA Code | Enabled STA Bands |
|---|---:|---|---|
| `CX85300_UC2`, `CX85300_ALLLANG`, `CX85301_ALLLANG` | `25` | `UM` | 2.4 GHz + 5 GHz + **6 GHz full UNII-5/-6/-7/-8 (`5945–7125 MHz`)** |
| `CX85300_J1`, `CX85301_CEC`, `CX85301_AP2` | `23` | `XA` | 2.4 GHz + 5 GHz + **6 GHz UNII-5 (`5945–6425 MHz`)** |
| `CX85300_E38` | `37` | `BH` | 2.4 GHz + 5 GHz + **6 GHz UNII-5 (`5945–6425 MHz`)** |
| `CX85300_KR2` | `31` | `AR` | 2.4 GHz + 5 GHz + **6 GHz UNII-5 (`5945–6425 MHz`)** |
| `CX85301_CN2`, `CX85301_JE3` | `29` | `AS` | 2.4 GHz + 5 GHz (6 GHz disabled) |
| `CX85301_FS1`, `CX85301_IN5` | `33` | `AU` | 2.4 GHz + 5 GHz (6 GHz disabled) |
| `CX85300_LA5` | `39` | `AN` | 2.4 GHz + 5 GHz (6 GHz disabled) |
| `CX85301_AF1` | `9` | `AD` | 2.4 GHz only (5 GHz and 6 GHz disabled) |

---

## Verification & limits

- **Direct observation**: Chainmask precedence (`wlan_mlme_api.c:960`, `wlan_hdd_main.c:1906`), `oem_6g_support_disable` consumer (`wlan_hdd_cfg.c:547-555`), `bdf_table`, BayHub BK4 flag, `/lib/netconf/db.txt`, `regdb.bin`, and all 14 regional BK4 presets were verified directly from local firmware and Sony OSS source.
- **External report**: Regulatory model codes `WW187397` (`ILCE-7RM6`) and `WW486983` (`ILCE-7M5`) appear in public Sony support/KC regulatory documentation.
- **Unverified**: Live over-the-air MIMO spatial-stream count (`1x1` vs `2x2`, dependent on the runtime `num_rf_chains` value reported by `bdwlan_2cx_*.e8c` to QCA2066 firmware) and real-world 6 GHz throughput require hardware RF/association observation.
