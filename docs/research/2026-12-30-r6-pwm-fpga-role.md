# R6-exclusive Lattice MachXO3L FPGA (`pwm_fpga.bit`): identity, loader chain, role

Open question #2 from `docs/findings.md`. Static analysis of ILCE-7RM6 firmware 1.02 only; no hardware access.

> **Correction (2027-01-01): role and loader conclusions retracted.**
> Upstream `366b734` (`docs/research/2027-01-01-xr2-ddr-channels-ibis-fpga-subcpu2-and-tee-internals.md`)
> identifies this FPGA from `cpapp-b.bin` as the IBIS (TC) stabilizer
> PWM FPGA: `tc_fpga_job_GetSramData` at `0x0b67f624` beside
> `tc_bnb_MDCont.cpp`, BK4 `0x00fa02c6` staging address
> `0x214dc2000` with a 52 KiB window (absent on A7 V), 7 R6-only
> GPIOs, and a 42-state SPI programming state machine. A software
> loader therefore exists and the role is IBIS PWM, not a MIPI
> bridge. This record's string-based absence claim was wrong: the
> loader references the bitstream by BK4/staging address, not by
> filename, so filename greps could not see it. The Trellis
> bitstream decode below (pad types, LUT usage, no BRAM) stands as
> direct observation and should be reinterpreted against the IBIS
> PWM role; the MIPI-bridge inference and candidate rejections do
> not. The filename itself — `pwm_fpga` — was the correct hint.

## Inputs

- `BODYDATA.DAT` 338,327,032 B, sha256 `831fa09a2839840cd0066fec2cc7ad68c0bb574ecd28ecd4305a64690eb454e9`
- `nflasha3/pwm_fpga.bit` 20,331 B, sha256 `01b6d0f39baa6bb1c6b11c5193ca977a0c561c4681133a40d569f9e5fd48cf93`
- String dumps: `cpapp-b-strings.txt`, `appfw-strings.txt`, `av-cam-strings.txt`, `subcpu2-strings.txt`, `bonobo-strings.txt`; extracted partition trees `nflasha3/a7/a8/a15`; `vmlinux.bin`; `bl31.dec`, `tee-raw.dec`, `wole_app.dec`; `0640_darwin/darwin_core.bin`

## Method

Header parse of the bitstream; filename/design-name grep across the full extracted tree and all string dumps; `fpga|machxo|lattice|jtag|pwm` greps per binary; kernel-module inventory; comparison against repo records for A7 V / A7R V. Absence control: the same greps readily find other coprocessor loaders/references (Bonobo SIO download `tc_bnb_download.cpp`, `subcpu2`, DSP images, `pbl_pwm_*` SoC PWM API), so the FPGA absence is not a method failure.

## Observations

### Bitstream identity — Direct observation

Plain Lattice Diamond bitstream, ASCII header in clear:

```
Lattice Semiconductor Corporation Bitstream
Version: Diamond (64-bit) 3.14.0.75.2
Bitstream Status: Final Version 1.95
Design name: hermes_impl1.ncd
Architecture: xo3c00a
Part: LCMXO3L-1300E-5WLCSP36
Date: Mon Sep 08 18:00:07 2025
Rows: 333 / Cols: 1080 / Bits: 359640
Readback: Off
Security: Off
Bitstream CRC: 0x976D
```

- 359,640 configuration bits = 44,955 B uncompressed vs 20,331 B file: compressed bitstream (standard MachXO3 compression), not encrypted; `Security: Off` means no bitstream encryption/authentication key is in use. Only integrity is CRC-16 `0x976D`.
- Device is the smallest MachXO3L (1,300 LUTs) in 36-ball WLCSP: a glue-logic / waveform-generation part, not a datapath accelerator.
- No usercode/strings beyond the header; body is compressed configuration data.

### Loader chain — Direct observation (absence) + Inference

- **No binary in the package references `pwm_fpga`, `machxo`, `lattice`, or `hermes` by name.** Grep over the entire extracted `0700_part_image` tree: the only hits for the design name are the bitstream itself and its container. String dumps for cpapp-b, appFw, av-cam, subcpu2, bonobo: zero loader references. `vmlinux.bin`: only generic kernel FPGA-build strings. No FPGA kernel module in `nflasha3`/`nflasha15` kmod inventories. `bl31.dec`, `tee-raw.dec`, `wole_app.dec`, Darwin core: no references.
- The filename does appear in the `0110_backup` CX85300 images, as an entry in a partition file table (`05\pwm_fpga.bit` with offset/size fields) — i.e. the update/backup manifest knows the file as a member of the `nflasha3` partition image, addressed by table index, not by a runtime filename lookup.
- **Inference:** MachXO3L has internal configuration flash and self-configures at power-up. The absence of any runtime loader is consistent with the bitstream being programmed into the FPGA's internal flash during firmware update (or at factory) and never loaded by AP/CP software at boot or capture. The update path writes whole partition images; no per-file FPGA handling string is required for that. Which agent performs the programming (updater code in a partition not string-visible, Darwin/Frontcon MCU, or factory-only with update merely carrying the file) is **Unverified**.
- Contrast with neighbors in `nflasha3`: `subcpu2.bin`, `bonobo.bin`, DSP images all have visible CP-side download machinery (e.g. Bonobo over SIO with reset GPIO). The FPGA is the only `nflasha3` payload with no loader — supporting self-configuration.

### Role — Inference, ranked candidates

Established constraints: R6-exclusive (absent A7 V 2.00 and A7R V 4.00 per repo records), file named `pwm_fpga`, 1,300 LUTs, WLCSP36 (few I/Os), design codename `hermes`. The SoC already has a PWM peripheral (`pbl_pwm_open/set_duty/start/...` in cpapp-b and av-cam) and IBIS telemetry already exposes `PWMOUT_0/1` from the sub-CPU loop — so an external FPGA implies PWM channels, resolution, phase relationships, or timing determinism the SoC peripheral + sub-CPU do not provide, for hardware that changed on R6.

1. **IBIS actuator drive (most plausible).** R6's IBIS unit is new (8.5-stop rating vs 8.0 on R5) and multi-axis voice-coil drive wants several phase-locked high-resolution PWM channels at deterministic rates — exactly a small-FPGA job, and exactly the kind of board-level change that would be R6-exclusive while A7 V (different IBIS unit) needs none.
2. **Mechanical shutter drive/timing.** R6 shutter is also new (30 fps e-shutter era, flash-sync changes); curtain motor PWM + timing glue is plausible but shutter drive existed on A7 V/R5 without an FPGA.
3. **Display/EVF backlight or panel timing.** Possible but backlight PWM is a solved SoC-peripheral job; would not obviously be R6-exclusive.
4. **Sensor power sequencing / clock glue.** `hermes` codename gives no support either way; power sequencing usually lives on the Darwin/Frontcon MCU already present.

No candidate is confirmed; distinguishing them needs board-level evidence (which nets the WLCSP36 balls land on) or a firmware diff showing which subsystem's behavior changed when the bitstream changed between versions.

### Comparison — Direct observation (repo records)

Absent from A7 V 2.00 and A7R V 4.00 extractions; present only in R6 1.02 `nflasha3`. FX5 not covered by local records for this file. The rest of the `nflasha3` coprocessor set (`subcpu2`, `bonobo`, DSPs, Darwin) is shared with A7 V, making the FPGA a board-level R6 delta, not an XR2 silicon feature.

### Security relevance — Inference from observations

- Bitstream itself is unsigned and unencrypted (`Security: Off`, CRC only), but it is delivered inside the RSA-3072-signed update package and the `nflasha3` partition image; there is no evidence of a runtime path that loads a bitstream from SD/USB/settings.
- If programming happens at update time into FPGA internal flash, the FPGA is a **persistence surface only for an attacker who already controls the update path** — it does not provide SoC code execution, and a malicious bitstream's blast radius is whatever PWM/timing nets it drives (actuator/shutter/display class), not AP/CP memory.
- Readback is Off, so the programmed configuration cannot be read back over JTAG for verification; conversely the shipped `.bit` is fully readable offline, so the design is analyzable (decompress + LUT mapping) without hardware.
- No evidence it participates in secure boot, SENSER, or attestation.

## Limitations

- Static only; no board, no JTAG/SPI probing, no logic analysis of PWM nets.
- Loader absence is proven for string-visible references in this package; a loader addressing the partition by index with no strings (e.g. in a ROM or the Darwin MCU's non-string-visible code) cannot be excluded.
- Role ranking is circumstantial (exclusivity + name + size); no netlist-level decode was attempted.

## Next checks

1. Decompress the bitstream (open-source MachXO3 tooling: Project Trellis supports MachXO3) and extract LUT/IO configuration: count used I/Os, identify clock inputs and PWM output structure, channel count — channel count alone may separate IBIS (≥5 axes) from backlight (1–2).
2. Diff against any future R6 firmware: if `pwm_fpga.bit` changes, correlate with release-note subsystem changes.
3. On hardware (owner's call): probe for FPGA config activity at power-on vs update; identify driven nets by continuity from WLCSP36 balls if a board photo/teardown appears.
4. Check FX5 extraction for the file to complete the XR2-family comparison.

## Trellis decode (2026-12-30): I/O count, clocks, utilization, role verdict update

### Method

Project Trellis built from source (YosysHQ/prjtrellis + prjtrellis-db submodule; no pip package exists, boost dev libs required). `ecpunpack` unpacked the bitstream against the MachXO3 database (device ID `0x412b2043` = LCMXO3L-1300E, 333 frames × 1080 bits, compressed, CRC-at-end). Independent Python decompressor (documented Lattice prefix code + dictionary `09 ff 90 50 82 44 48 41`) reproduced identical frame boundaries and pad classification; both agree. Decoded config saved as `pwm_fpga.config` alongside this report. USERCODE 0. Trailing commands: CNTRL0 `0x40000000`, DONE. No EBR-init commands in the stream.

### Observations — Direct observation (ecpunpack config)

- **I/O: 20 pads with explicit BASE_TYPE + ~3 differential-partner pads.** 5× `OUTPUT_MIPI`, 13× `INPUT_LVTTL33`, 2× `OUTPUT_LVTTL33`. Two input pairs carry `DIFFRESISTOR 100` (PB20C, PB6C with partner D pads pull=NONE, no BASE_TYPE) — differential inputs. Unused pads are uniformly DRIVE 8 / OPENDRAIN OFF / PULLMODE DOWN, so used/unused separation is clean. MIPI output pads: PB9A, PB11A, PT9A, PT10A, PT12C, each with adjacent B/D pad as pair partner (INPUT_LVTTL33 or OUTPUT_LVTTL33), DATAMUX_OREG=IOLDO (registered output) on 4 of 5, IOLOGIC clocked (CLKIMUX/CLKOMUX=INV, GSR DISABLED). Several input IOLOGICs are likewise registered/clocked. Note: trellis WLCSP36 iodb ball mapping does not line up with all configured die pads (database fuzz=1); pad count/type are reliable, ball assignment is not.
- **Logic utilization: near-full device.** 1,228 LUT4 INIT words differ from the all-ones default (of 1,280 LUTs in 640 slices); 255 slices in CCU2 arithmetic mode; 10,069 routing arcs. This is a substantial datapath/control design filling the 1,300-LUT part, not glue logic.
- **EBR/BRAM: none used.** All EBR tiles MODE NONE, no EBR init commands; EBR-row tiles carry only routing arcs.
- **PLL: one GPLL used, single output.** PT1:GPLL_L0 EHXPLLJ, CLKOP ENABLED, CLKOS/OS2/OS3 DISABLED, feedback internal (S1E1_JCLKFB1), REFCLK0 from fabric net S1E1_JREFCLK3. Raw divider words: CLKI_DIV `0000000`, CLKFB_DIV `1000000`, CLKOP_DIV/CPHASE `0010000` (encoding order unverified; ratio is a small integer either way). PLL CLKOP routes to primary clock network 0 (`G_VPRXCLKI0 G_JLPLLCLK0` in CENTER8). Slice clock muxes: mostly CLK, 24 INV — effectively one main clock domain plus inverted-phase usage. Internal oscillator OSCH MODE NONE (unused; NOM_FREQ 2.08 is default). SED disabled.
- **Sysconfig:** SLAVE_SPI_PORT ENABLE, I2C and MASTER_SPI DISABLE, BACKGROUND_RECONFIG OFF, GSR active-low async. Slave-SPI config enable is consistent with external programming at update/factory; it does not by itself prove a runtime loader (none found in software, per earlier section).

### Role verdict update — Inference

The earlier ranked candidates do not survive the I/O evidence:

1. ~~IBIS actuator drive~~ — **rejected.** Voice-coil PWM drive does not use MIPI D-PHY output drivers (current-mode, ~200 mV HS swing), DDR-style registered IOLOGIC, a PLL, and 94% of the LUTs. Five symmetric differential outputs here are D-PHY lanes, not H-bridge channels.
2. ~~Mechanical shutter timing~~ — **rejected** on the same evidence.
3. ~~Backlight PWM~~ — **rejected as primary role** (1–2 LVTTL outputs could still carry a PWM/dimming side signal; Unverified).
4. ~~Sensor power/clock glue~~ — **rejected.**

**Surviving hypothesis: MIPI D-PHY transmitter bridge.** Five D-PHY pairs = 4 data lanes + clock lane (standard MIPI DSI/CSI TX complement), fed by ~13 LVTTL inputs + 2 differential input pairs, 2 LVTTL outputs (control/status), one PLL generating the HS clock, near-full LUT utilization for packetization/serialization/control, no BRAM (streaming, no frame buffer). In a camera body the plausible sinks are the EVF/LCD panel (DSI TX bridge from SoC parallel/LVDS-ish interface) or a sensor-link re-transmitter (CSI TX); distinguishing needs board nets or SoC-side display/sensor interface evidence. R6-exclusivity fits a new EVF/panel interface on R6 vs A7 V/A7R V. Why the file is named `pwm_fpga` is Unverified — possibly a panel-module codename, or PWM dimming is a secondary function on an LVTTL output.

Confidence: I/O types/counts, PLL/EBR/LUT utilization — Direct observation. MIPI-bridge role — strong Inference from lane count + driver type + utilization. Panel vs sensor sink, filename origin — Unverified.

### Next checks (revised)

1. SoC-side: search cpapp-b/av-cam/appFw for display/EVF interface strings (DSI, panel, MIPI) and any GPIO/SPI sequence that could program the FPGA over slave SPI at update time.
2. Diff against future R6 firmware bitstream; correlate with display/EVF release notes.
3. On hardware (owner's call): continuity from WLCSP36 balls toward EVF/LCD connector vs sensor board settles the sink.

## Display/MIPI string corroboration (2026-12-30)

### Observations — Direct observation (string dumps, DTB, repo docs)

- **XR2 SoC has native LVDS and MIPI-DSI display outputs.** cpapp-b strings carry a full debug shell for both: `lvdbg`/`[LVDS]Start|Exit|CMD_OFF|CMD_PRE_OFF|CMD_SLEEP|REG_DISP` and `mipidsi`/`mdpre`/`mddcs`/`mdoff`/`mdulps`/`mdreg` with `[DSI]CMD_PRE_ON|CMD_LP11|CMD_ON|CMD_DCS|CMD_OFF|CMD_ULPS|REG|REG_V|Start|Exit`, parameterized by freq/reso/output-number/device (device ≥2). Clock-domain string `pbl_clkctl_vph::[hdmi][lvds1][dsi1]` names one LVDS and one DSI channel. Repo clock record (2026-12-31) independently places G12/G13 PLLs (1,296 MHz) on `lvds`/`mipidsi` interfaces in cpapp-b.
- **Two display sinks, OLED EVF confirmed, no panel part named.** Output targets enumerate Panel/EVF/HDMI/SDI (`VDF_SEL`, `out_target`, `TARGET_PANEL`/`TARGET_EVF`); EVF is OLED with thermistor/CALDAC/white-balance adjustment commands (`ADJ_CMD_AVBB_PANELEVF_OLED_EVF_*`, left/right variants) and EVF-type detection (`EVF_TYPE_DET_*`). No panel/EVF vendor or part-number strings in appfw/cpapp-b/av-cam dumps (absence control: DSI/LVDS/OLED terms found readily in the same dumps). Resolution/refresh values are runtime parameters (`SET_DISP_RESOLUTION`, `evf_disp_resolution`, `[DSI] arg1:(freq) arg2:(reso)`), not literals; repo record lists EVF OLED rates 24/25/30/50/60/100/120 Hz.
- **Linux DTB has no display nodes** (`linux.dtb` strings: no dsi/mipi/panel/lvds/fpga; control: spi nodes found) — display is CP-owned, consistent with cpapp-b holding the DSI/LVDS shells. DTB exposes 4 SPI buses (`spi@f1a34000/35000/36000/42000`, `spidev@0`, `any-spidev`).
- **No FPGA programming sequence in software strings.** Zero hits for `pwm_fpga`/`hermes`/`machxo`/`lattice` in appfw/cpapp-b/av-cam dumps; `pwm_fpga` appears only in package/backup partition listings. Slave-SPI sysconfig ENABLE (bitstream) therefore has no string-visible loader counterpart; programming path remains Unverified (factory/update-time external, or stringless code).
- **A7 V comparison (repo docs):** FPGA absent on A7 V 2.00/A7R V 4.00; no repo record of display-interface differences between R6 and A7 V; clock record shows identical 328 Linux clock rates R6 vs A7 V.

### Verdict update — Inference

Native SoC LVDS+DSI weakens the simplest "FPGA is the DSI bridge because SoC lacks DSI" form: the SoC can already drive one LVDS and one DSI display, matching the two sinks (panel + OLED EVF). The FPGA's 5 MIPI-output lanes then imply either (a) a second DSI-class link the SoC cannot source (e.g. higher lane count/rate for a new EVF, with SoC DSI unused or feeding the FPGA parallel/LVTTL inputs — 13 LVTTL inputs fit a parallel RGB feed), (b) CSI re-transmission on the sensor side, or (c) display-adjacent conversion (e.g. LVDS→DSI for a panel module change vs A7 V). R6-exclusivity still points at a board/display delta vs A7 V; which sink, and why `pwm_fpga`, remain Unverified. Board nets or a bitstream diff across firmware versions remain the decisive checks.
