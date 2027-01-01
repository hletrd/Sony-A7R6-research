# BIONZ XR2 (`CXD90201`) hardware scenario modules, R6-exclusive False Color VDF pipeline, 36-file `sabin/` ISP/AI audit, and auxiliary firmware blobs

Date: 2027-01-02  
Classification: **Direct observation** (with **Inference** labeled explicitly)  
Structured dataset: [2027-01-02-xr2-scenarios-false-color-sabin-and-aux-blobs.json](../../data/2027-01-02-xr2-scenarios-false-color-sabin-and-aux-blobs.json)

## Research questions

1. What hardware display, HDMI, external RAW, and audio/MI-shoe pipelines are implemented across the `26` dynamically loaded `nflasha15/scenario/*.so` modules, and what differentiates A7R VI (`ILCE-7RM6` 1.02) from A7 V (`ILCE-7M5` 2.00), A7R V (`ILCE-7RM5` 4.00), and α6700 (`ILCE-6700` 2.00)?
2. How much of the `nflasha15/sabin/` ISP deconvolution, demosaic/filter-tap, and detection-dictionary archive changed between BIONZ XR and BIONZ XR2, and what are the exact formats of the unmined blobs (`cpImg.dat`, `mpImages.dat`, `OldAmtCL.bin`, `SysSound.bin`, `facedmy.bin`, `ulogio.bin`)?

## Inputs and environment

- Local read-only static inspection using Python `3.14+` (`re`, `struct`, `hashlib`, `json`) and Apple `objdump`/`nm` against unmodified unpacked firmware trees (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILCE-7RM5` `4.00`, `ILCE-6700` `2.00`).
- No camera was connected, written to, or rebooted. Internal build-host path strings present in scenario binary metadata are omitted.

## 1. `nflasha15/scenario/` (`26` `.so` modules) and R6-exclusive False Color

**Direct observation.** All four bodies ship the exact same set of `26` dynamically loaded `scenario_run`-entry `.so` modules spanning AVBB display/HDMI/audio (`16` modules), Camera capture/EE/zoom/face/external-RAW (`8` modules), and MPR factory/Wi-Fi tests (`2` modules). Between R6 `1.02` and A7 V `2.00`, `5` modules are byte-identical (`CAMERA_SCN_EE_START_STOP.so`, `CAMERA_SCN_EXTERNAL_RAW_RECORD.so`, `CAMERA_SCN_FACE_REC_DATA.so`, `MPR_SCN_EXEC_FACTORY_MODE.so`, `MPR_SCN_EXEC_WIFI_TEST.so`) while `21` modules differ in size and compiled symbol tables.

### R6-exclusive False Color VDF pipeline (`AVBB_SCN_START_PANELEVF.so`)

**Direct observation.** Diffing `AVBB_SCN_START_PANELEVF.so` (`290,824` B on R6 vs `287,072` B on A7 V, `265,184` B on R5, `268,208` B on α6700) reveals a **22-symbol False Color display-overlay pipeline present exclusively on A7R VI `1.02`** (`0` symbols on A7 V, R5, and α6700):
- Service & internal IPC messages: `MSG_ID_VDF_SRVC_SET_FALSE_COLOR`, `MSG_ID_VDF_SRVC_SET_FALSE_COLOR_COMP`, `MSG_ID_VDF_SRVC_SET_FALSE_COLOR_TABLE`, `MSG_ID_VDF_SRVC_SET_FALSE_COLOR_TABLE_COMP`, `MSG_ID_VDF_INTERNAL_SET_FALSE_COLOR`, `MSG_ID_VDF_INTERNAL_SET_FALSE_COLOR_TABLE`.
- C++ structures & callbacks: `VDF::VDF_FALSE_COLOR_SETTING`, `VDF::VDF_FALSE_COLOR_TABLE`, `VDF::VDF_PRM_SRVC_SET_FALSE_COLOR`, `VDF::VDF_PRM_SRVC_SET_FALSE_COLOR_TABLE`, `InternalSetFalseColor`, `InternalSetFalseColorTable`, `SetFalseColorComp`, `SetFalseColorTableComp`, `TRIGGER_DEV_FALSE_COLOR_COMP`, `TRIGGER_DEV_FALSE_COLOR_TABLE_COMP`.
- Additional R6-only symbols in `AVBB_SCN_START_PANELEVF.so` reinforce R6's dedicated hardware surface: `C_FPGA_FREQ_SEL_PORT_CHK` (MachXO3L IBIS PWM FPGA clock/port check), `FAN_SET_SPEED_2`, `GET_FG_DATA_2`, `IOEXP_INIT_PORT`, `A_DUALPD_PSD_DATA_{READ,WRITE}`, `A_ZIT_2PD_EMBEDDED_{HL,WHITE}_PT2`, `EXEC_COLOR_BAR_ON_OFF`, `BO_ID_POWER_LOAD_LEVEL_THERMAL`, `DEVICE_TEMP_ID_AI_ENGINE`, and all four `DEVICE_TEMP_ID_SA_BATT{1,2}_{CAB,CELL}` sensors.

### Shared Cinema/Pro video & audio scenario architecture

**Direct observation.** Across all four bodies, the `AVBB` scenario suite retains Cinema/Pro hooks (`AVBB_SCN_START_HDMI_SDI`, `AVBB_SCN_START_HDMI_INPUT` / `HDMI_INPUT_AU_{HP,LINE,SP}`, `AU_MIC_PIROSHKI`, `BEAUNE_AUDIO_LOOPBACK`). `CAMERA_SCN_EXTERNAL_RAW_RECORD.so` (`12,240` B, byte-identical between R6 and A7 V) is a thin `scenario_run` dispatch stub; actual external HDMI RAW raster tables live in `cpapp-b.bin` and `av-cam.bin`, while `CAMERA_SCN_EE_SETUP_START_STOP.so` (`187,272` B) wires `DUALGAIN_MODE_{NONE,OFF,ON}` directly into XR2's Electronic-Eye live-view setup.

## 2. Four-camera `nflasha15/sabin/` ISP & AI parameter archive (`36` files)

**Direct observation.** Hashing every file in `nflasha15/sabin/` across all four bodies shows remarkable cross-generational reuse across BIONZ XR and BIONZ XR2:

| Category | Files | Count | 4-camera byte identity |
| --- | --- | ---: | --- |
| Subject / Scene / Eye detection dictionaries | `aed_dic{1,2}`, `aed2_dic{1,2}`, `aed2_dic{a,b}_s2f`, `bed_dic{1,2}`, `fdn_{front,side}_dict`, `pdn_dic`, `scd_dic{1,2,3}`, `udrt_dic{1,2}` | `16` | **16/16 byte-identical across R6, A7 V, R5, α6700** |
| Movie optical PSF deconvolution tables | `dcv_psf_table_movie_{2k,3k,4k,6k,8k}.bin` (`33,408` B each, ASCII header `"imager_test"`) | `5` | **5/5 byte-identical across all 4 cameras** |
| `spica_cetus` Y/C multi-tap ISP filters | `spica_cetus_{mov,mov_bining,still}_{y,c}_tap_step{1,2}.bin` (`42,504` B C / `51,000` B Y) | `12` | **12/12 byte-identical across all 4 cameras** |
| Starlight / Star kernel parameters | `star_kernel_param.bin` (`19,338` B) | `1` | **Byte-identical across all 4 cameras** |
| **XR2-updated still PSF & post-proc** | `dcv_psf_table_still.bin` (`63,608` B) and `sa_sabin_cp_cam_post.bin` (`SP` magic `0x00015053`, shrunk from `1,909,504` B on R5/α6700 to `697,344` B on XR2) | `2` | **Byte-identical R6 == A7 V; differs from R5/α6700** |
| **Retired legacy R5/α6700 files** | `dcv_psf_table_movie.bin`, `dcv_psf_table_movie_hdmiraw.bin` (R5-only), `sa_sabin_{cp,mp}_zima_post.bin`, `sa_sabin_mp_cam_post.bin`, `sa_zoom_nr.bin` | `6` retired | Present on R5 (`42` total) / α6700 (`41` total); **absent on XR2 (`36` total)** |

In short, **`34/36` XR2 `sabin/` files are bit-for-bit identical across all four cameras**, while XR2 updates still PSF deconvolution, shrinks the CP post-processing SA-BIN archive by `63.5%`, and retires the legacy `zima` and `sa_zoom_nr` archives.

## 3. Auxiliary firmware blobs (`nflasha8`, `nflasha3`, `0800_appli`, `share/pmbp`)

**Direct observation.** Parsing the previously unexamined binary blobs completes the partition-level inventory of `nflasha8` and `0800_appli`:

| File | Path | Size (bytes) | Format & verified contents |
| --- | --- | ---: | --- |
| `cpImg.dat` & `mpImages.dat` | `nflasha8/`, `nflasha3/` | `2,104,064` | **Byte-identical copy pair** (`SHA-256` identical); `"CPIR"` (`0x52495043`) v1 bitmap resource container with `713` entries (`stride = 20` B) |
| `OldAmtCL.bin` | `nflasha8/` | `161,766` | `"II"` (`0x4949`) v`0x0100` header + `32`-entry offset table (`0x108..`) — legacy **A-mount lens correction/AF table**, **100% byte-identical between R6 and R5** |
| `SysSound.bin` | `nflasha8/` | `727,040` | `181,760` 32-bit LE frames with `0` non-zero low-16-bit words -> **16-bit signed PCM left-aligned in 32-bit slots** (`3.79 s` at `48 kHz`) for camera UI/AF/shutter tones |
| `facedmy.bin` | `0800_appli/setting/` | `51,200` | Repeating `0x80 0x21` fill (`160 × 160 × 2` B) — dummy YUV422 face-registration buffer |
| `ulogio.bin` | `0800_appli/setting/` | `3,016` | Sony `LGNM191H_Dslr-Diadem(MP)` unified binary logger configuration (`ulogio_{blog,dlog}.dat`, `ulogio_{klog,tlog}.txt`, `/setting/filter.bin`, `/log/escapelog.bin`) |
| `DeviceInfo.xml` | `nflasha15/share/pmbp/` | `517` | Apple-plist XML `DeviceInfoXML` v`1.3.00.19200`, `AVIndex` DB v`1.0.00` |

## Conclusions and limitations

- **Direct observation**: A7R VI `1.02` uniquely compiles a 22-symbol False Color VDF overlay pipeline into `AVBB_SCN_START_PANELEVF.so` (`0` symbols on A7 V, R5, α6700), reuses `34/36` `sabin/` ISP/detection files bit-for-bit from BIONZ XR while retiring 6 legacy `zima`/`zoom_nr` archives, and pairs byte-identical `CPIR` (`713` bitmaps), legacy `OldAmtCL.bin` (`32` A-mount lens groups), and left-aligned 16-bit PCM `SysSound.bin`.
- **Unverified**: Whether retail R6 `1.02` exposes False Color in stock user menus or reserves the VDF hooks for Cinema/service modes (and the exact OLED EVF hardware panel part number probed dynamically via SIO) remains **Unverified** without runtime menu/SIO telemetry.

## Sources

- Unpacked official firmware (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILCE-7RM5` `4.00`, `ILCE-6700` `2.00`).
- Structured dataset: [2027-01-02-xr2-scenarios-false-color-sabin-and-aux-blobs.json](../../data/2027-01-02-xr2-scenarios-false-color-sabin-and-aux-blobs.json).
- Related records: [`upm.ko` thermals, VDSP, `libmpr` & display](../research/2027-01-01-xr2-upm-thermal-mpr-broadcast-and-display.md) · [Consolidated findings](../findings.md).
