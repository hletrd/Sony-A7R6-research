# BIONZ XR2 (`CXD90201`) USB-C PD (`CYPM1321-97BZXI` PDOs), `upm.ko` hardware FCS MMIO, `adsp.ko` / `AUDIO_DSP1`, and GStreamer streaming, UVC, MFi, and AWS cloud stack

Date: 2027-01-02  
Classification: **Direct observation** (with **Inference** labeled explicitly)  
Structured dataset: [2027-01-02-xr2-usb-pd-fcs-adsp-streaming-and-cloud.json](../../data/2027-01-02-xr2-usb-pd-fcs-adsp-streaming-and-cloud.json)

## Research questions

1. What exact USB-C Power Delivery (PD) Source/Sink PDO voltages, currents, and wattage profiles are flashed into the Infineon `CYPM1321-97BZXI` (`1050_i2c/*.cyacd2`) controller and managed by `usb_pmg1.ko`?
2. Which hardware registers does `upm.ko` drive for MP DFS transitions, why does `AUDIO_DSP1` (`dsp1_txt.bin`) differ between R6 and A7 V, and how are SRT/RTMP live streaming, USB UVC/UAC2 streaming, Apple MFi, IPTC, and Creators' Cloud (`IPF`) implemented on XR2?

## Inputs and environment

- Local read-only static inspection using Python `3.14+`, Apple `objdump`, and `openssl x509` against unpacked unmodified firmware (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILCE-7RM5` `4.00`):
  - `1050_i2c/RS_GM2_20250617_CYPM1321-97BZXI_SONY-DSC_0p4_08_fw{1,2}.cyacd2`, `usb_pmg1.ko` (`122,048` B), `upm.ko` (`503,328` B), `adsp.ko` (`345,432` B R6 / `345,416` B A7 V), `nflasha8/dsp1_txt.bin`, `libInfra{SrtLiveStreaming,RtmpLiveStreaming,StreamingUsb,MFiUsbConnectionManager,IPTC}.so`, and `share/network/cert/*.pem`.
- No camera was connected, written to, or rebooted.

## 1. USB-C PD (`CYPM1321-97BZXI` flash PDO tables & `usb_pmg1.ko`)

**Direct observation.** Both R6 `1.02` and A7 V `2.00` ship byte-identical dual-bank Infineon EZ-PD PMG1-S3 (`CYPM1321-97BZXI`) firmware images (`0p4_08`, dated `20250617`, `fw1` `182,578` B / `fw2` `182,579` B -> `89,344` B decoded flash payload; replacing R5's legacy Cypress `.cyacd` `fw2_normal_{app,cfg}.cyacd`). Decoding the EZ-PD configuration tables embedded at flash offsets `+0x15160` and `+0x15258` (two identical port configuration blocks) extracts the exact default USB-PD descriptors:

| Field | Offset (`Port 0` / `Port 1`) | Raw 32-bit LE word | Decoded specification |
| --- | --- | --- | --- |
| USB VID / PID | `+0x15160` / `+0x15258` | `0x0fc6054c` | VID `0x054C` (**Sony Corporation**), PID `0x0FC6` |
| Vendor & config tag | `+0x15178..0x15183` | `"Sony"` / `"CSDP"` | Sony PD config block |
| **Source PDO #1** | `+0x151bc` / `+0x152b4` | `0x3401900a` | **Fixed `5.0 V / 100 mA` (`0.50 W`)**, Dual-Role Power + USB Comm + Dual-Role Data |
| **Sink PDO #1** | `+0x151d8` / `+0x152d0` | `0x24019032` | **Fixed `5.0 V / 500 mA` (`2.50 W`)**, Dual-Role Power + Dual-Role Data |
| **Sink PDO #2** | `+0x151dc` / `+0x152d4` | `0x0002d0a7` | **Fixed `9.0 V / 1,670 mA` (`15.03 W`)** |
| Sink max-current table | `+0x151f4` / `+0x152ec` | `0x00a70032` | `500 mA` (PDO #1) / `1,670 mA` (PDO #2) |

In Linux, `usb_pmg1.ko` (`122,048` B, `/proc/udm/usb_pmg1`) bridges the PD IC across **both** the FM3 Frontcon MCU and the main SoC (`usb_buspwric_ConnectBusPowerICWithDarwin` and `usb_buspwric_ConnectBusPowerICWithMira`), exposes `usb_buspw_ic_set_alt_mode` (pairing with R6-only `libInfraAltModeUsb.so`), reads `VBUS`/`PDO`/`PD_STATUS`/`CC_POLARITY`, and drives dynamic current-limit states across `100 / 500 / 900 / 1,500 / 3,000 mA` (`5,000 mV` Type-C / PD fallback and `SELECT_SINK_PDO` runtime selection).

## 2. `upm.ko` hardware Frequency Change Sequencer (`FCS`) MMIO

**Direct observation.** Disassembling `k_upm_mp_dfs_driver_set_mode` (`0x9fb4` in R6 `upm.ko`) reveals that MP-side DFS directly programs a dedicated hardware **Frequency Change Sequencer (FCS)** peripheral mapped at `0xfc5e5400..0xfc5e5530` (immediately adjacent to `fsn,boot@0xfc5e2400` in `cxd90xxx.dtsi`):
- Writes `0x101` to `0xfc5e5410` (with `dmb oshst`),
- Polls bit 8 of status register `0xfc5e5530` (`tbnz w0, #0x8`),
- Writes packed `(mode | (param << 8))` to `0xfc5e5520`,
- Triggers the hardware clock-gear transition by writing `0x1` to `0xfc5e5500`.

Meanwhile, `k_upm_env_calc_heat_alert` and `k_upm_env_calc_heat_alert_still` load runtime thermal thresholds from kernel-initialized state buffers populated via BK4/frontcon telemetry rather than hardcoding static °C constants in `.rodata`.

## 3. `adsp.ko` and `AUDIO_DSP1` (`dsp1_txt.bin`) R6 vs A7 V comparison

**Direct observation.**
- `adsp.ko` (`345,432` B on R6 vs `345,416` B on A7 V, `16`-byte delta) drives the Cadence Tensilica **Fusion F1** audio graph (`fusion_acodec_open`/`execute` stages: `PCM`, `VOL`, `VOL-6db`, `SRC`, and `CODEC` supporting `LC3`, `AAC-LC`, `SBC`, and `LPCM`, with 240-sample framing and `DMM` ring-buffer synchronization).
- `nflasha8/dsp1_txt.bin` (`AUDIO_DSP1`, Xtensa `XOS`, live `888 MHz`) is `176,412` B on R6 vs `176,716` B on A7 V (`+304` bytes on A7 V). Sliding 64-byte chunk alignment produces sharp peaks at offset shift **`0` bytes** (`101` blocks) and **`+304` bytes** (`103` blocks), with smaller intermediate shifts (`+32`, `+192`, `+256`). **Inference**: R6 and A7 V run the same `AUDIO_DSP1` Xtensa `XOS` codebase with a localized `+304`-byte code/data insertion on A7 V `2.00` (built later than R6 `1.02`), rather than diverging DSP architectures.

## 4. GStreamer live streaming (SRT/RTMP), USB UVC, Apple MFi, IPTC, and AWS IPF cloud stack

**Direct observation.** Inspecting Sony's connectivity libraries and X.509 certificate stores under `nflasha15/share/network/cert/` maps the full streaming and cloud architecture on XR2:

| Subsystem | Binary / Asset | Verified protocol & capabilities |
| --- | --- | --- |
| **SRT Live Streaming** | `libInfraSrtLiveStreaming.so` (`94,336` B) | **GStreamer** (`PipelineGstSrt`, `srtsink`, `srt://`), elementary stream sources `srtvideoessrc` (H.264/AVC), **`srtvideoessrch265` (H.265/HEVC)**, `srtaudioessrc`, plus `SRT_MSRTT` / `SRT_MSSNDBUF` / `SRT_PKTDROP` / `SRT_PKTLOSS` telemetry |
| **RTMP / RTMPS Streaming** | `libInfraRtmpLiveStreaming.so` (`90,048` B) + `RTMPcert.pem` (`231,212` B) | **GStreamer** (`PipelineGstRtmp`, `rtmp://` and TLS `rtmps://`, `rtmpvideoessrc`, `rtmpaudioessrc`), backed by a **149-root public CA bundle** (`GlobalSign`, etc.) |
| **USB UVC / UAC2 Streaming** | `libInfraStreamingUsb.so` (`114,880` B) + `usb_f_uvc.ko` / `usb_f_uac2.ko` | `V4L2_PIX_FMT_MJPEG`, `V4L2_PIX_FMT_NV12`, `V4L2_PIX_FMT_YUYV`; explicit modes **`4K 30p`**, **`FHD 60p`**, **`FHD 30p`**, **`HD 720p 30p`** |
| **Apple MFi USB** | `libInfraMFiUsbConnectionManager.so` (`139,256` B) | `USBiAP2` (`iAP2Link`) state machine & buffer pool for wired iOS connectivity |
| **IPTC Metadata** | `libInfraIPTC.so` (`106,432` B) | Multi-slot XMP metadata manager stored at `/setting/IPTC_001.XMP` |
| **Creators' Cloud / Sony IPF** | `IPF_{CON,MQTT,WEB,WEBRTC}_certification.pem` (`5,889` B each) + `HTTPS_AUTH_certification.pem` (`1,424` B) | All four IPF TLS bundles carry an **identical 5-root AWS CA chain**: **Starfield Services Root CA - G2** (`2037-12-31`) + **Amazon Root CA 1–4** (`2038–2040`), confirming AWS hosting for Sony's IPF control, MQTT, Web, and WebRTC/KVS services |

## Conclusions and limitations

- **Direct observation**: `CYPM1321-97BZXI` flashes dual identical Sony (`0x054C`/`0x0FC6`) PD config tables (`5V/100mA` source; `5V/500mA` and `9V/1.67A` 15W default sink PDOs) while `usb_pmg1.ko` bridges Darwin/Mira with up to `3,000 mA` current-limit APIs; `upm.ko` drives hardware FCS MMIO at `0xfc5e5410..0xfc5e5530`; `AUDIO_DSP1` shares a common Xtensa codebase (`+304` B shift on A7 V); and XR2 runs GStreamer for HEVC/AVC SRT and RTMP/RTMPS streaming alongside AWS-hosted IPF WebRTC/MQTT/KVS endpoints.
- **Unverified**: Dynamic runtime negotiation of higher USB-PD sink contracts (e.g., `9V/3A` `27W` via `SELECT_SINK_PDO` or host-updated PDOs) and exact °C thermal cutoff tables populated into `upm.ko` at runtime require physical USB-PD analyzer or live telemetry measurements.

## Sources

- Unpacked official firmware (`ILCE-7RM6` `1.02`, `ILCE-7M5` `2.00`, `ILCE-7RM5` `4.00`).
- Structured dataset: [2027-01-02-xr2-usb-pd-fcs-adsp-streaming-and-cloud.json](../../data/2027-01-02-xr2-usb-pd-fcs-adsp-streaming-and-cloud.json).
- Related records: [`upm.ko` thermals, VDSP & `libmpr`](../research/2027-01-01-xr2-upm-thermal-mpr-broadcast-and-display.md) · [`DmmCfg`, `Imola3` & DSPs](../research/2027-01-01-xr2-dmmcfg-imola3-dsps-and-aux-subsystems.md) · [Consolidated findings](../findings.md).
