# BIONZ XR2 (`CXD90201`) `upm.ko` 29-Sensor Thermal BK4 Tables, Fractional DFS Gear Ladders, and MP/CP Clock & Genlock Architecture

**Date:** 2027-01-02  
**Scope:** Static disassembly of `upm.ko`, `av-cam.bin`, `cpapp-b.bin`, and `sio.tar.gz`, paired with full BK4 decoding (`0x009200ad..fe`, `0x0092001f..ed`, `0x00fa000b..1d3`) across `ILCE-7RM6` 1.02 (`CX85300_UC2`), `ILCE-7M5` 2.00 (`CX76800_UC2`), and `ILCE-7RM5` 4.00 (`CX89200_UC2`).  
**Structured dataset:** [2027-01-02-xr2-upm-thermal-bk4-dfs-gears-and-clock-trees.json](../../data/2027-01-02-xr2-upm-thermal-bk4-dfs-gears-and-clock-trees.json)

---

## Executive summary

**Direct observation.** Disassembling `upm.ko`'s `160` `Backup_*` call sites (`k_upm_res_heat_info`, `k_upm_res_env_heat_check_still`, `k_upm_senser_set_heat_info`, `k_upm_mp_Backup_read_dfs`, `upm_mp_dfs_mode_init`, and `k_upm_read_cp_backup`) and decoding those exact BK4 entries across all three bodies maps:

1. **All 29 `DEVICE_TEMP_ID_*` sensor indices (`0..28`)** in `k_upm_dump_heat_info`, exposing distinct per-body thermal monitoring topologies across A7R VI, A7 V, and A7R V plus an **A7R VI-exclusive 6-table thermal BK4 bank (`0x009200f9..0x009200fe`)**.
2. **Fractional DFS gear ladders**: `upm.ko` controls CPU scaling in **`16` steps of `1/16` (`6.25%` increments, `DFS_CPU_1_16..1_1`)** and AVB scaling in **`8` steps of `1/8` (`12.5%` increments, `DFS_AVB_1_8..1_1`)**, backed by XR2-only DFS BK4 tables (`0x009200d7`, `0x009200d8`, `0x009200ec`, `0x009200ed`), while `av-cam.bin` (`imola_common_dfs_control.cpp`) dynamically scales Imola3 VCD codec cores (`0`, `1`, or `2` cores).
3. **Reference clock & Genlock architecture**: Verified **`96 MHz` APB peripheral bus**, **`24 MHz CLK_SYS_IN`** and **`72 MHz CLK_CMOS_IN`** CP PLL references, Consumer vs Pro `VCXO` Genlock (`MTG_ULOCK`) across `30.00 / 29.97 / 25.00 / 24.00 / 23.98 Hz` (`LTC`/`VD`/`FLD`/`PPS`), and `av-cam.bin`'s MP clock domains (`12 MHz`, `54 MHz`, `192 MHz`, `dsp_high`, `vcd_ctrl`, `vcd_core`, `vcd_ctrl_mbp`, `avb`).

---

## 1. Exact 29-sensor `DEVICE_TEMP_ID` index map (`upm.ko`)

**Direct observation.** `k_upm_dump_heat_info` iterates indices `0..28` (`cmp w5, #0x1c`), printing both `ad_data` (`u16` at `+0x0`) and `dev_temp` (`u16` at `+0x2`) for each 10-byte sensor record:

| Index | `DEVICE_TEMP_ID_*` | Index | `DEVICE_TEMP_ID_*` | Index | `DEVICE_TEMP_ID_*` |
|---:|---|---:|---|---:|---|
| `0` | `SET_TEMP` | `10` | `BATT_INFO_2` | `20` | `ETHER_IC` |
| `1` | `CAB_TEMP` | `11` | `CFEX1` | `21` | `DFE` |
| `2` | `IMAGER` | `12` | `CFEX2` | `22` | `MP` |
| `3` | `SHUTTER` | `13` | `BOARD_TEMP_0` | `23` | `LENS` |
| `4` | `AS` (IBIS) | `14` | `BOARD_TEMP_1` | `24` | `SA_BATT1_CELL` |
| `5` | `EVF` | `15` | `BOARD_TEMP_2` | `25` | `SA_BATT1_CAB` |
| `6` | `MEDIA_SLOT_0` | `16` | `PNL` (LCD) | `26` | `SA_BATT2_CELL` |
| `7` | `MEDIA_SLOT_1` | `17` | `MAIN_BOARD` | `27` | `SA_BATT2_CAB` |
| `8` | `BATT_HOLDER` | `18` | `WLAN_IC` | `28` | `AI_ENGINE` |
| `9` | `BATT_INFO_1` | `19` | `EVF_EXT` | — | — |

---

## 2. Decoded `upm.ko` thermal & DFS BK4 tables (A7R VI vs A7 V vs A7R V)

**Direct observation.** Values below are raw 16-bit integer threshold pairs directly unpacked from each body's `UC2` BK4 preset (the exact NTC-to-°C calibration curve converting raw 16-bit `ad_data`/`dev_temp` units to degrees Celsius remains **Unverified** without hardware):

| BK4 ID | Bytes | Active Channel(s) & Raw Thresholds — **A7R VI `1.02`** | **A7 V `2.00`** | **A7R V `4.00`** |
|---|---:|---|---|---|
| `0x009200ae` | `132` | `0` (`SET_TEMP`): `250 / 260 / 240`; `3` (`SHUTTER`): `308 / 321 / 296`; **`18` (`WLAN_IC`): `284 / 295`** | `0` (`SET_TEMP`): `239 / 249 / 230`; `8` (`BATT_HOLDER`): `409 / 412 / 382`; `9` (`BATT_INFO_1`): `186 / 182` | `0` (`SET_TEMP`): `216 / 225 / 208`; `8` (`BATT_HOLDER`): `361 / 375 / 347`; `9` (`BATT_INFO_1`): `186 / 182` |
| `0x009200b0` | `76` | `3` (`SHUTTER`): `308, 333` (`p=6`) | `3` (`SHUTTER`): `280, 303` (`p=6`) | `3` (`SHUTTER`): `298, 310` (`p=10`) |
| `0x009200b1` | `76` | **`19` (`EVF_EXT`): `416, 447`** | `8` (`BATT_HOLDER`): `409, 440` | `8` (`BATT_HOLDER`): `385, 422` |
| `0x009200b2` / `b3` | `76` / `28` | Disabled (`-1`) | Disabled (`-1`) | **`2` (`IMAGER`): `337, 354`** |
| `0x009200ad` | `64` | Bytes `[18:20]` = `36, 37` (`0x24, 0x25`) | `38, 39` (`0x26, 0x27`) | `35, 37` (`0x23, 0x25`) |
| `0x009200bd` | `36` | `11, 1, 16, 18` (`0x0010, 0x0012`) | `11, 1, 16, 18` | `11, 1, 10, 12` |
| `0x009200d6` | `80` | All `0` / `-1` (still env heat) | Active (`1870, 100`, `2090, 100`) | Absent (`None`) |
| `0x009200f9..fe` | `32..192` | **R6-exclusive 6-entry bank** (`0x009200fd` active: `0x24, 0x25`, `304, 304, 371, 304`) | Absent (`None`) | Absent (`None`) |
| `0x009200d7` / `d8` | `36` each | **XR2-only** (`18 × 0x004d`) | Identical to R6 | Absent (`None`) |
| `0x009200ec` / `ed` | `192` / `128` | **XR2-only** MP DFS mode tables (`0x04`/`0x00` vectors) | Populated (192 B / 128 B) | Absent (`None`) |

**Key architectural observation:** On A7R VI, Sony explicitly shifts primary multi-channel thermal surveillance in `0x009200ae` and `0x009200b1` onto `DEVICE_TEMP_ID_SHUTTER (3)`, **`DEVICE_TEMP_ID_WLAN_IC (18)`**, and **`DEVICE_TEMP_ID_EVF_EXT (19)`**, adds six A7R VI-exclusive thermal BK4 records (`0x009200f9..fe`), and disables the legacy `0x009200b2/b3` `IMAGER` slots used on A7R V.

---

## 3. Fractional DFS ladders, VCD core scaling, and clock / Genlock trees

**Direct observation.**

- **MP/CP DFS frequency-divider ladders (`upm.ko`)**:
  - **CPU (`16` fractional steps)**: `DFS_CPU_1_16`, `2_16`, `3_16`, `1_4`, `5_16`, `6_16`, `7_16`, `1_2`, `9_16`, `10_16`, `11_16`, `12_16`, `13_16`, `14_16`, `15_16`, `1_1`.
  - **AVB bus (`8` fractional steps)**: `DFS_AVB_1_8`, `1_4`, `3_8`, `1_2`, `5_8`, `3_4`, `7_8`, `1_1`.
  - **DFS API commands**: `DFS_API_CMD_SET_CLOCK_GEAR`, `SET_DDR_SLEEP_STATE`, `CONVERT_MODE_TO_FREQ`, `GET_DFS_FREQ`, `SET_MODE`, `SET_MODE_AVB`, `LOCK_MODE`/`UNLOCK_MODE`.
- **Imola3 dynamic codec core scaling (`av-cam.bin`, `common/imola_common_dfs_control.cpp`)**: Drives UPM FMC core gating across `SET_NO_CORE`, `SET_CORE0_USED`, `SET_CORE1_USED`, and `SET_2CORE_USED` via `upm_fmc_usecore_table`.
- **MP clock-tree layers (`av-cam.bin`)**: `htp_ck_ckdt_12m_mp` (`12 MHz`), `htp_ck_54_mp` (`54 MHz`), `htp_ck_192_mp` (`192 MHz`), `htp_ck_dsp_high_mp`, `htp_ck_vcd_ctrl_mp`, `htp_ck_vcd_core_mp`, `htp_ck_vcd_ctrl_mbp_mp`, `htp_ck_avb_mp`, three clock layers (`1st`/`2nd`/`3rd_Layer_mp`), and `htp_pll0_{on,on_forced,off}_mp`.
- **CP PLL references & Genlock `MTG_ULOCK` (`cpapp-b.bin`)**:
  - `SELECT_PLL`: `0` = **`24 MHz CLK_SYS_IN`**, `1` = **`72 MHz CLK_CMOS_IN`**.
  - `MTG_ULOCK_SELECT_PLLCLK`: `0` = `SYS_CLK (24 MHz)`, `1` = `VCXO (Cons setting)`, `2` = `VCXO (Pro setting)`.
  - `MTG_ULOCK_START_MASTER`: `30.00 Hz`, `29.97 Hz`, `25.00 Hz`, `24.00 Hz`, `23.98 Hz` over `LTC`, `VD`, or `FLD`; `MTG_ULOCK_START_SLAVE` adds **`PPS`** (1-PPS pulse-per-second sync).
  - `CHG_CLK`: `60P`, `60I`, `30P`, `24P`, `120P_PSEUDO`, `240P_PSEUDO`, `50P`, `50I`, `25P`, `100P_PSEUDO`, `200P_PSEUDO`, and `24P_PURE`.
- **APB peripheral clock (`sio_lin.c`)**: `96 MHz` (`10.4 ns`).

---

## Verification & limits

- **Direct observation**: All 29 `DEVICE_TEMP_ID` indices, all thermal/DFS/CP BK4 tables, DFS fractional step enums, Imola3 core scaling, MP clock-tree layers, CP PLL references (`24 MHz` / `72 MHz`), `MTG_ULOCK` Genlock modes, and the `96 MHz` APB clock were verified directly from local firmware and Sony OSS source.
- **Unverified**: Peak absolute MHz ceilings for `MP_CA53` and `CP_CA55` at `DFS_CPU_1_1` (`16/16`) and the exact NTC thermistor-to-°C conversion table for the raw 16-bit BK4 thermal thresholds remain **Unverified** without hardware clock/thermal telemetry.
