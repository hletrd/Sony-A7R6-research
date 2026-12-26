# A7 IV public feature status on December 26, 2026

Sony lists version 6.02 for the ILCE-7M4. This review checked Sony's listing, GitHub release metadata, project documentation, and contributor reports through December 26 KST. The recording and stills results below are external reports from physical A7 IV bodies. No camera or firmware artifact was tested in this workspace. [Sony update listing](https://www.sony.com/electronics/support/e-mount-body-ilce-7m4-series/ilce-7m4/downloads)

## Arcane Lantern

The project reports 3840 × 2560 open gate at 24p in 10-bit 4:2:2 XAVC S and XAVC HS, and 5760 × 3840 at 24p in XAVC HS at about 300 Mb/s. Its overview reports 3:2 preview, anamorphic de-squeeze, and in-camera playback at 3840 × 2560. In-camera playback at 5760 × 3840 remains unavailable in that report. [Project results and sample footage](https://github.com/ArcaneLantern#current-state-of-open-gate-for-the-a7iv)

| Feature | Evidence and scope |
| --- | --- |
| NTSC 29.97p open gate | On December 12, Max-Sum reported four smooth recording sizes on 6.02, up to 5376 × 3520 in 10-bit 4:2:2 XAVC S. The same test showed severe stutter at 5760 × 3840 at 29.97p. The contribution remains open. [PR #36](https://github.com/ArcaneLantern/a7iv-open-gate-test/pull/36) |
| PAL 1080p 100p | On December 12, Max-Sum reported 12-bit sensor readout and 10-bit 4:2:2 internal recording on 6.02. The captured test clips decoded with even 10 ms frame intervals and no duplicated frames. The contribution remains open, and the report covers PAL 100p. [PR #37](https://github.com/ArcaneLantern/a7iv-open-gate-test/pull/37) |
| Big 6 | Crusel2302 reported on December 21 KST that an assigned Big 6 HOME key worked after a cold boot on their PAL 6.02 body. Open gate recording reverted to 3840 × 2160 after the same boot. This is one body report. [Issue #41](https://github.com/ArcaneLantern/a7iv-open-gate-test/issues/41) |
| 200 and 300 Mb/s 4K Long-GOP | Maximapple's December 3 report covers ARM64 emulation. Hardware validation on the A7 IV remains open. [PR #24](https://github.com/ArcaneLantern/a7iv-open-gate-test/pull/24) |

Kit 2.5 changes how the 5.7K and larger presets handle a setting that older builds could leave saved. Kit 2.6, published to main on December 24 KST, drops the temporal noise-reduction step from its desktop option and keeps the spatial adjustment. The project describes the revised 5.7K step and the cleanup routines as emulated only. The older 5.7K hardware recording result applies to the earlier path. [Kit 2.5 commit](https://github.com/ArcaneLantern/a7iv-open-gate-test/commit/d6a0c4bce6c2738a33176607eb92ec03bf93290c), [Kit 2.6 documentation](https://github.com/ArcaneLantern/a7iv-open-gate-test/blob/0d7753f2a18b070d534b4029c8f45c7bbf0d8444/README.md#the-saved-noise-reduction-setting-clear-it-once-kit-26)

## xcsilent video extensions

The following results come from xcsilent's development builds documented in main as of December 24. The December 17 GitHub release contains companion Android and Windows tools. [Pinned project overview](https://github.com/xcsilent/a7iv-video-extensions/blob/e3582f924993228cf2cc4713be601ab7b184b08d202291553c90a2557b171193/README_EN.md), [December 17 release](https://github.com/xcsilent/a7iv-video-extensions/releases/tag/v0.2-release)

| Mode | Recorded output and reported checks |
| --- | --- |
| 5.8K oversampled PAL 50p | 5760 × 3240 readout at about 1.22× crop, scaled to 3840 × 2160 HEVC or 1920 × 1080 AVC. The author reports a 648-frame 4K recording and publishes a matched scene comparison against the full-width mode. [5.8K validation](https://github.com/xcsilent/a7iv-video-extensions/blob/e3582f924993228cf2cc4713be601ab7b184b08d202291553c90a2557b171193/features/en/5k8-oversampled.md) |
| Full-width 4K 50p / 59.94p | 16:9 UHD HEVC upscaled from a 3.5K readout. The author reports a decodable 270-frame 59.94p dark clip and matched-scene 10-bit clips. Exact field of view, independent exposure cadence, and long-run thermal stability remain open. [Full-width 4K validation](https://github.com/xcsilent/a7iv-video-extensions/blob/e3582f924993228cf2cc4713be601ab7b184b08d202291553c90a2557b171193/features/en/4k-full.md) |
| 3.5K open gate at 50p / 59.94p | 3456 × 2304 HEVC. The author reports hardware checks for main recording, 3:2 playback, and 3:2 framing. Proxy aspect ratio and long recording remain open. The project separately documents cropped 3840 × 2560 S35 at PAL 50p. [3.5K open gate](https://github.com/xcsilent/a7iv-video-extensions/blob/e3582f924993228cf2cc4713be601ab7b184b08d202291553c90a2557b171193/features/en/open-gate.md), [S35 4K 3:2](https://github.com/xcsilent/a7iv-video-extensions/blob/e3582f924993228cf2cc4713be601ab7b184b08d202291553c90a2557b171193/features/en/s35-4k-32.md) |

## Erlla custom firmware

Erlla's December 18 v0.1.7-alpha1 firmware release (custom build 6.74) lists USB-C SSD recording, real-time waveform, an electronic level overlay, 12-bit CinemaDNG or compressed SRAW video, and 12-bit electronic-shutter bursts at 20 fps full frame or 30 fps APS-C. The burst tests cover compressed RAW, lossless RAW S/M/L, and JPEG in electronic Hi+. A v0.1.6 user measured 10 fps in both sensor areas. Erlla attributed the discrepancy to v0.1.7 features appearing in v0.1.6 documentation. [Alpha release](https://github.com/Erlla/sony-a7m4-custom-firmware/releases/tag/A7M4-ToolKit-v0.1.7-alpha1), [Burst test scope](https://github.com/Erlla/sony-a7m4-custom-firmware/blob/10b9e9647aebdc919b467fbd0349d43f57182488/methods/22-high-speed-burst-20-30fps/README.en.md#validation-scope--boundaries), [Issue #96](https://github.com/Erlla/sony-a7m4-custom-firmware/issues/96)

Erlla documents native video menu entries for 4K, 5.7K, and 3.5K open gate. The alpha lists 3.5K open gate up to 50p in CinemaDNG, up to 60p in SRAW, and 7K open gate at 24/25p in SRAW. The maintainer reports on-camera RAW and SSD tests and warns that throughput can limit high-frame-rate RAW on SSD. These are format- and media-specific results. [Open gate report](https://github.com/Erlla/sony-a7m4-custom-firmware/issues/38#issuecomment-7474507760), [Pinned feature list](https://github.com/Erlla/sony-a7m4-custom-firmware/blob/10b9e9647aebdc919b467fbd0349d43f57182488/README.en.md), [RAW video validation](https://github.com/Erlla/sony-a7m4-custom-firmware/blob/10b9e9647aebdc919b467fbd0349d43f57182488/methods/23-internal-raw-video-cinemadng-sraw/README.en.md#validation-scope--boundaries)

Main published M4 Agent 1.04 resources on December 24 and added standby power changes, USB-SSD and RAW video fixes, and a Gamma Display Assist LUT correction on December 25. These entries are source updates after the alpha. [Agent resources](https://github.com/Erlla/sony-a7m4-custom-firmware/commit/b983c481a4a3d7043edcdcdeab40a50ba1b1cb1b), [SSD and RAW changes](https://github.com/Erlla/sony-a7m4-custom-firmware/commit/7741a1d13612a1cede1346cd885facaefb0caedc), [LCD correction](https://github.com/Erlla/sony-a7m4-custom-firmware/commit/10b9e9647aebdc919b467fbd0349d43f57182488)

## Applicability

Erlla credits the Hearts-Ace A7R V project for the waveform and histogram level work. The A7R V has its own [open gate reports](2026-11-05-a7rv-feature-port-candidates.md#december-12-arcane-lantern-reports). A7R V and A7R VI compatibility for the A7 IV-specific modes in this review remains unverified. [Erlla project credits](https://github.com/Erlla/sony-a7m4-custom-firmware/blob/10b9e9647aebdc919b467fbd0349d43f57182488/README.en.md)
