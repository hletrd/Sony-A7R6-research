# BIONZ XR2 (`CXD90201`) `upm.ko` 29-sensor thermal governor, `HLG_VDSP` `CnnLse` role, `libmpr.so` broadcast/32-bit float audio, display/HDMI 8K 120Hz, and package audit

Date: 2027-01-01  
Classification: **Direct observation** (with **Inference** labeled explicitly)  
Structured dataset: [2027-01-01-xr2-upm-thermal-mpr-broadcast-and-display.json](../../data/2027-01-01-xr2-upm-thermal-mpr-broadcast-and-display.json)

## Research questions

1. How does the `upm.ko` thermal, power-budget, and DFS governor scale across the four bodies (`ILCE-7RM6` 1.02, `ILCE-7M5` 2.00, `ILCE-7RM5` 4.00, `ILCE-6700` 2.00), and which thermal sensors, power-load states, and codec budgets are exclusive to the A7R VI?
2. What application workload does `cpapp-b.bin` dispatch to `HLG_VDSP` (VeriSilicon `ZSP5000HS`), and how do `libmpr.so`, HDMI/EVF display controllers, NOR loader scripts, and `0650_prfile` OSS license notices evolve on BIONZ XR2?

## Inputs and environment

- Local read-only static inspection using Python `3.14+` (`re`, `hashlib`, `tarfile`, `json`) against four unpacked unmodified official firmware packages (`upm.ko`, `libmpr.so`, `cpapp-b.bin`, `appFw.so`, `0750_nor_loader/`, `nor_loader_writer.sh`, `0650_prfile/PMBP/LICENSE/`):
  - `ILCE-7RM6` `1.02`: `upm.ko` (`503,328` B, SHA-256 `71b518c15a59...`), `libmpr.so` (`4,762,720` B, SHA-256 `3aa93935c474...`).
  - `ILCE-7M5` `2.00`: `upm.ko` (`483,352` B, SHA-256 `48ea63d140db...`), `libmpr.so` (`4,758,576` B, SHA-256 `23a1cdbc1b93...`).
  - `ILCE-7RM5` `4.00`: `upm.ko` (`453,008` B, SHA-256 `ab9937e73571...`), `libmpr.so` (`3,541,784` B, SHA-256 `ba1aa289a142...`).
  - `ILCE-6700` `2.00`: `upm.ko` (`460,368` B, SHA-256 `df575dbfe8d5...`), `libmpr.so` (`3,180,832` B, SHA-256 `95756ae25a7c...`).
- No camera was connected, written to, or rebooted.

## 1. `upm.ko` 29-sensor thermal and power-budget governor

**Direct observation.** Across the four bodies, `upm.ko` acts as the Linux-side unified power, thermal, and DFS state broker (`DEVICE_TEMP_ID_*`, `BO_ID_*`, `BO_STATE_*`, `DFS_API_CMD_*`). A7R VI `1.02` is a **strict superset** of A7 V `2.00` (zero `BO_ID_*` or `BO_STATE_*` tokens exist in A7 V that are absent from R6):

| Metric | A7R VI (`1.02`) | A7 V (`2.00`) | A7R V (`4.00`) | α6700 (`2.00`) |
| --- | ---: | ---: | ---: | ---: |
| `upm.ko` size (bytes) | `503,328` | `483,352` | `453,008` | `460,368` |
| `DEVICE_TEMP_ID_*` sensors | **`29`** | `24` | `19` | `19` |
| `BO_ID_*` governor domains | **`102`** | `98` | `85` | `85` |
| `BO_STATE_*` states | **`406`** | `391` | `364` | `364` |
| `BO_STATE_POWER_LOAD_LEVEL_*` range | **`LEVEL_0..LEVEL_9` (10 levels)** | `LEVEL_0..LEVEL_1` (2 levels) | `LEVEL_0..LEVEL_1` (2 levels) | `LEVEL_0..LEVEL_1` (2 levels) |
| `DFS_API_CMD_*` commands | **`20`** | `18` | `13` | `13` |

### Thermal sensor progression (`19 -> 24 -> 29`)

**Direct observation.**
- **Baseline 19 sensors (all 4 cameras)**: `AS` (Anti-Shake / IBIS), `BATT_HOLDER`, `BATT_INFO_1`, `BATT_INFO_2`, `BOARD_TEMP_0..2`, `CAB_TEMP`, `CFEX1`, `CFEX2`, `EVF`, `IMAGER`, `MAIN_BOARD`, `MEDIA_SLOT_0..1`, `PNL`, `SET_TEMP`, `SHUTTER`, `WLAN_IC`.
- **+5 sensors added on BIONZ XR2 (`A7 V` & `A7R VI`, 24 total)**: `DEVICE_TEMP_ID_DFE` (Digital Front-End), `DEVICE_TEMP_ID_ETHER_IC`, `DEVICE_TEMP_ID_EVF_EXT`, `DEVICE_TEMP_ID_LENS`, `DEVICE_TEMP_ID_MP` (Application CPU die sensor).
- **+5 R6-exclusive sensors (`A7R VI`, 29 total)**:
  - **`DEVICE_TEMP_ID_AI_ENGINE`** — dedicated thermal sensor ID for the on-die AI/NPU block.
  - **`DEVICE_TEMP_ID_SA_BATT1_CAB`**, **`DEVICE_TEMP_ID_SA_BATT1_CELL`**, **`DEVICE_TEMP_ID_SA_BATT2_CAB`**, **`DEVICE_TEMP_ID_SA_BATT2_CELL`** — four Smart-Auth (`SA_BATT`) cabinet and cell thermal telemetry channels for dual battery packs, aligning directly with R6's exclusive NIST P-256 `libInfraBattAuth.so` and `darwin_core.bin` SMBus PEC/I2C battery authentication stack ([FM3 & battery auth record](2027-01-01-xr2-darwin-fm3-c2pa-afc-and-appfw-diff.md)).

### R6-exclusive power-load, still-heat, codec, and DFS extensions

**Direct observation.**
- **10-tier thermal power-load governor**: R6 introduces **`BO_ID_POWER_LOAD_LEVEL_THERMAL`** alongside **`BO_STATE_POWER_LOAD_LEVEL_2..9`** (expanding the legacy binary `LEVEL_0..1` scale to a 10-step thermal throttling ladder), **`BOX_HEAT_ALERT_STILL`** (still-shooting thermal alert alongside `BOX_HEAT_ALERT` and `BO_STATE_HEAT_ALERT_LEVEL_{0,1,2}`), and **`TA_TEMP_LEVEL_{0..3}`**.
- **R6-only codec, resolution, BLE, and microphone domains**: **`BO_ID_CODEC_XOCN`** (power-budget domain for on-chip `HLG_LLVC` / X-OCN), **`BO_ID_BT_WOLE`** (Wake-on-BLE power domain), **`BO_ID_MIC_SPEC`** (`BO_STATE_MIC_SPEC_{10,20,NONE}`), and movie image-size states **`BO_STATE_MOV_IMAGE_SIZE_5K_2880`** / **`BO_STATE_CAM_MOV_SIZE_5K_2880`** and **`BO_STATE_MOV_IMAGE_SIZE_3_8K_2160`** / **`BO_STATE_CAM_MOV_SIZE_3_8K_2160`** (joining shared `4K_2160`, `6K_3240`, `7K_3780`, `8K_4320`, and bitrates up to `BO_STATE_MOV_BITRATE_520MBPS` and `BO_STATE_MOV_BITRATE_600MBPS`). Shared Cinema Line active-cooling states (`BO_ID_FAN_MODE`: `AUTO`, `MINIMUM`, `OFF`, `OFF_IN_REC`) are compiled into all four bodies.
- **XR2 & R6 DFS kernel commands**: XR2 adds 5 DFS commands over BIONZ XR (`DFS_API_CMD_GET_FACTOR_STEP`, `DFS_API_CMD_SET_CLOCK_GEAR`, `DFS_API_CMD_SET_DDR_SLEEP_STATE`, `DFS_API_CMD_SET_MODE_AVB`, `DFS_API_CMD_SET_MODE_FOR_MON`), matching XR2's 16/8/8-gear DFS architecture; R6 further adds **`DFS_API_CMD_GET_DFS_FREQ`** and **`DFS_API_CMD_SEND_VPH_ERR`** (supply-voltage `VPH` error notification).

## 2. `HLG_VDSP` (`ZSP5000HS`) application role: `CnnLse` Bayer deep-learning AWB

**Direct observation.** While [our prior DSP record](2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.md) identified `nflasha3/vdsp/image.vbf` as **VeriSilicon `ZSP5000HS`** (`ZView-5.22.1`), inspecting `cpapp-b.bin` across all four bodies resolves its concrete camera workload:
- Both XR2 cameras (`R6` and `A7 V`) contain an identical set of **`73` VDSP / `CnnLse` symbols** (vs **`0`** on R5 and α6700): `CnnLsePreVdspRequest`, `cc_vdsp_cnn_lse_pre`, `GetVdspCNNLsePreCb`, `GetVdspCNNLsePostCb`, `InitAdamProcess_CNNLSE`, `GetAdamCmdIDCnnLSE`, `GetAdamProcessRequest_CNNLSE`, `SetRecogCmdCnnLseRecognitionParam`, `ConvCetusVA2VdspPHYS`, `ID_TSK_VDSP_SEQ`, `MTG_REG_SYNCSEL_VDSP`, `PG_VDSP`, `pbl_clkctl_vdsp_clock_{on,off}`, and `VdspSeqDmacMemcpyWrapper`.
- **Inference**: `HLG_VDSP` (`ZSP5000HS`) acts as the dedicated vector pre- and post-processor for **`CnnLse`** (Convolutional Neural Network Light Source Estimation / deep-learning AWB), preparing raw Bayer input tensors and consuming output spatial maps around Vivante VIP NPU **Slot 18** (`64×64×4` UINT8 -> 3 spatial maps, previously documented in [2026-12-30 NPU models](2026-12-30-xr2-npu-models-and-storage.md)).

## 3. `libmpr.so` broadcast container and 32-bit float audio expansion

**Direct observation.** Between BIONZ XR (`R5` `3.54 MiB`, `α6700` `3.18 MiB`) and BIONZ XR2 (`R6` `4.76 MiB`, `A7 V` `4.76 MiB`), Sony's media-pipeline library `libmpr.so` adds broadcast MXF wrappers, embedded LUT storage, and 32-bit float audio buffers:

| Feature / Token | A7R VI (`1.02`) & A7 V (`2.00`) | A7R V (`4.00`) & α6700 (`2.00`) |
| --- | --- | --- |
| `libmpr.so` size | `4,762,720` B (R6) / `4,758,576` B (A7 V) | `3,541,784` B (R5) / `3,180,832` B (α6700) |
| XAVC MP4 profile string | **`XAVC-M4@2.40.00`** | `XAVC-M4@2.00.00` |
| Broadcast MXF & MPEG-HD wrappers | **`XAVC-MXF`** (`libXavcMxf`, `LOG_ID_LIBXAVCMXF_{IF,META,MIF,MUX,SBUFF,SMEDIA}`), **`XAVC-INTRA`**, **`XAVC-LONG`**, **`MPEG-HD422`**, **`MPEG-HD420`** | Absent |
| 32-bit float LPCM audio | **`LPCM_FLOAT`**, **`FLOAT32`**, **`audioFloatEsBuffer:`** (paired with `appFw.so` `AUDIO_FORMAT_48KHZ_32BITFLOAT_4CH` & `AUDIO_FORMAT_96KHZ_32BITFLOAT_4CH`) | Absent in `libmpr.so` |
| Embedded LUT support | **`MPR_EMBEDDED_LUT_DATA`**, **`LOG_ID_LIBBINARYLUT`** | Absent |

This expansion reflects Sony's unified XR2 media stack serving both Alpha stills/hybrid bodies and Cinema Line bodies (`ILME-FX5` / broadcast MXF workflows); actual availability of MXF or 32-bit float audio recording on a given retail body remains gated by body configuration and `appFw.so` menus.

## 4. Display / HDMI 8K 120Hz, OLED EVF `EVD`, NOR loader deprecation, and OSS license audit

**Direct observation.**
- **HDMI 8K `120 Hz` capability tables in `cpapp-b.bin`**: Both R6 and A7 V add `smpte_8k` (`8192×4320`) and `uhd` (`7680×4320`) to all HDMI EDID/output check tables including **`type120hz`** and **`type120hz_420`** (`type120hz d1[%d], ..., qfhd[%d], smpte_4k[%d], uhd[%d], smpte_8k[%d]`), absent from R5 and α6700.
- **OLED EVF SIO probing and R6-only `EVD` hooks**: All four cameras detect EVF hardware dynamically over SIO (`disp_evf_read_evf_type_det_by_sio`, `ADJ_CMD_AVBB_PANELEVF_OLED_EVF_THERMISTOR_ADJ_*`, `PANELEVF_EVF_OLED_CALDAC`). R6 adds two R6-exclusive commands absent from A7 V, R5, and α6700: **`ADJ_CMD_AVBB_PANELEVF_PORT_WRITE_EVD`** and **`ADJ_CMD_AVBB_PANELEVF_TEST_VFCN_EEPROM_EVD`** (`50` panel/EVF tokens on R6 vs `48` on A7 V and `45` on R5/α6700).
- **NOR loader deprecation on XR2**: BIONZ XR packages (`R5`, `α6700`) carry `0750_nor_loader/loader_nor.tar`, whose `pformat_config.txt` flashes six NOR/DDR boot payloads (`DGU.bin` @ `0xFE040800`, `LdrBkup.bin` @ `0xFE048800`, `loader_nor.bin` @ `0xFE049000`, `MIS.bin` @ `0xFE080000`, `pcie_phy_fw.bin` @ `0xFE0A0000`, `cpapp-b.bin` @ `0x00108000`). Both XR2 packages omit `0750_nor_loader/` completely, and R6's `udtrbody.bin` updater script `bin/nor_loader_writer.sh` immediately aborts with `echo disabled nor writer; exit 0` (while retaining legacy `OSPI_MODE_SPI/OCTAL96/OCTAL192` constants).
- **`0650_prfile/PMBP/LICENSE/` OSS notice consolidation**: License notices drop from `47` files (`R5`) and `40` files (`α6700`) to an identical `31`-file set on both R6 and A7 V, retaining `CP_TOPRS.txt` (TOPPERS), `iAP2Link.txt` (Apple MFi), `kvspic.txt`/`producer.txt` (Amazon KVS), `webrtc.txt`, `usrsctp.txt`, `awsiot.txt`, `coreMQTT.txt`, and adding XR2-specific notices `ldec.txt`, `sio.txt`, `t-chain.txt`, `dlmalloc.txt`, `GPL_cmmc.txt`, `kernel.txt`, and `license.rst`.

## Conclusions, limitations, and next checks

- **A7R VI thermal & power-budget differentiation (Direct observation)**: R6 `upm.ko` expands beyond A7 V with 5 additional temperature sensors (`AI_ENGINE` + 4 `SA_BATT` cabinet/cell sensors), a 10-step `BO_ID_POWER_LOAD_LEVEL_THERMAL` governor (`LEVEL_0..9`), `BOX_HEAT_ALERT_STILL`, `BO_ID_CODEC_XOCN`, `5K_2880` / `3_8K_2160` image-size budgets, and `DFS_API_CMD_GET_DFS_FREQ` / `SEND_VPH_ERR`.
- **Unified XR2 media & VDSP architecture (Direct observation + Inference)**: `HLG_VDSP` (`ZSP5000HS`) is wired specifically to `CnnLse` pre-/post-processing alongside Vivante NPU Slot 18, while `libmpr.so` upgrades to `XAVC-M4@2.40.00` with `XAVC-MXF`, `MPEG-HD422/420`, embedded binary LUTs, and 32-bit float audio buffers.
- **Limitations & Unverified items**: Exact °C thermal trip thresholds for `TA_TEMP_LEVEL_{0..3}` and `BO_STATE_POWER_LOAD_LEVEL_{0..9}`, retail HDMI 8K 120Hz output enablement, and the physical IC addressed by `VFCN_EEPROM_EVD` remain **Unverified** without runtime register dumps or PCB teardown telemetry.

## Sources

- Local unpacked unmodified firmware (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILCE-7RM5` `4.00`, `ILCE-6700` `2.00`).
- Structured dataset: [2027-01-01-xr2-upm-thermal-mpr-broadcast-and-display.json](../../data/2027-01-01-xr2-upm-thermal-mpr-broadcast-and-display.json).
- Related records: [`bonobo.bin` H8S/2600 & OSS PCIe/memmap](2027-01-01-xr2-bonobo-h8s-and-oss-kernel-pcie-memmap.md) · [`DmmCfg`, `Imola3` & DSPs](2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.md) · [`darwin_core` FM3, C2PA, AF-C & `appFw`](2027-01-01-xr2-darwin-fm3-c2pa-afc-and-appfw-diff.md) · [Consolidated findings](../findings.md).
