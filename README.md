# Sony-A7R6-research

Public research into Sony A7R VI (ILCE-7RM6) firmware and A7R V (ILCE-7RM5) feature ports, with the FX3 and A1 II as additional reference platforms. This repository records reproducible methods and observed results.

## Current status

As of 2026-12-26, Sony lists **4.00** for the A7R V and **1.02** for the A7R VI. The previously measured A7R VI Japanese download matches the local research copy byte for byte. [Firmware and feature comparison](docs/research/2026-12-26-a7rv-a7rvi-comparison.md)

| Target | Result | Evidence |
| --- | --- | --- |
| A7R VI 1.02 | The updated `a7iv` branch decrypted and extracted the official package. Internal model ID `0x50030030` and version `1.02` were verified. | [Offline extraction](docs/research/2026-12-01-r6-decryption-and-english-resources.md#offline-extraction) |
| A7R VI English menu | The English, Japanese, Simplified Chinese, and Korean menu resources match on all 12,830 index keys. Sony excludes the language setting from CAMSET exports. Activation on a region-restricted body remains unverified. | [Regional packages and resources](docs/research/2026-12-07-regional-menu-resource-coverage.md) · [CAMSET and PMCA review](docs/research/2026-12-09-r6-camset-and-pmca-review.md) |
| A7R VI open gate | Sony lists 16:9 rasters for 8K and 4K recording. Neither the current Arcane Lantern catalogue nor its December 26 development branch lists the R6. | [December 26 development review](docs/research/2026-12-26-a7rv-a7rvi-comparison.md#a7r-vi-modification-evidence) |
| BIONZ XR2 comparison | A7 V 2.00 extraction and English resources verified. Sony's A7 V, A7R VI, and FX5 source archives contain closely related Linux 5.15.179 trees. | [Comparison and α6700 report](docs/research/2026-12-07-bionz-xr2-and-language-comparison.md) |
| A7R V 4.00 | Decryption with `CXD90057_k8` and file extraction succeeded. Internal model ID `0x11030080` and version `4.00` were verified. | [Offline validation](docs/research/2026-11-05-fwtool-a7iv.md) |
| A7R V video experiments | Public A7R V 4.00 tests cover 3840 × 2560 open gate at 23.98p, 25p, and 59.94p, plus Big 6 and de-squeeze. The 59.94p recording uses a binned readout and has unreliable in-camera playback. | [December 26 review](docs/research/2026-12-26-a7rv-public-feature-status.md) |
| RAW software and camera control | Darktable 5.8.0 lists R6 support with a LibRaw requirement for lossy ARW 6.0. Sony's Camera Remote SDK supports both models, and Camset 0.7.1 ships an R5 4.00 definition. | [Software compatibility](docs/research/2026-12-26-a7rv-a7rvi-comparison.md#raw-software-and-camera-control) |
| A7 IV video and stills experiments | Public hardware reports cover 29.97p open gate, 5.8K-oversampled 4K 50p, RAW video, USB-C SSD recording, and faster electronic-shutter bursts. These results apply to the cited ILCE-7M4 builds. | [December 26 review](docs/research/2026-12-26-a7-iv-public-feature-status.md) |
| Sony LUT Camera | Direct installation on A7R V or A7R VI is unverified. The project reports A6300 validation. | [LUT applicability](docs/research/2026-11-05-sony-lut-camera.md) |

## Research records

- [A7R V and VI settings evidence, AF-C lens limits, and RAW dimensions](docs/research/2026-12-26-settings-bursts-and-raw.md)
- [A7R V and A7R VI firmware, shooting, and software comparison](docs/research/2026-12-26-a7rv-a7rvi-comparison.md)
- [A7R V 59.94p open gate and custom firmware](docs/research/2026-12-26-a7rv-public-feature-status.md)
- [A7 IV open gate, RAW video, and burst tests](docs/research/2026-12-26-a7-iv-public-feature-status.md)
- [A7R VI public status on December 21](docs/research/2026-12-21-r6-public-status.md)
- [A7R VI CAMSET and language support](docs/research/2026-12-09-r6-camset-and-pmca-review.md)
- [Regional firmware and menu resource coverage](docs/research/2026-12-07-regional-menu-resource-coverage.md)
- [BIONZ XR2 cameras and menu language evidence](docs/research/2026-12-07-bionz-xr2-and-language-comparison.md)
- [A7R VI 1.02 decryption and English resources](docs/research/2026-12-01-r6-decryption-and-english-resources.md)
- [A7R VI 1.02 release and static analysis](docs/research/2026-11-25-r6-firmware-1.02.md)
- [R6 firmware access and English-menu status](docs/research/2026-11-16-r6-access-and-language-status.md)
- [FX3-related components found in R5 firmware](docs/research/2026-11-16-r5-fx3-static-audit.md)
- [A7R V feature-port candidates](docs/research/2026-11-05-a7rv-feature-port-candidates.md)
- [fwtool a7iv validation](docs/research/2026-11-05-fwtool-a7iv.md)
- [Sony LUT Camera applicability](docs/research/2026-11-05-sony-lut-camera.md)
- [External sources](docs/sources.md)
- [Firmware identification metadata](data/firmware-manifest.json)
- [Repository instructions](AGENTS.md)

## Daily public-source review

The mac0 user crontab runs the review script once a day at 09:00 KST. It checks Sony's firmware listing, the tracked GitHub issues and releases, the Camset definitions directory, and recent GitHub activity for `ILCE-7RM6`. Dated Markdown summaries go to `sony-camera/artifacts/daily-r6-review/` in the companion workspace. The reports record source failures and leave interpretation of new claims to research review. [Review script](tools/daily_r6_review.py)

## Local analysis

Original firmware and extracted files are excluded from this repository. Identify inputs by their recorded filenames, sizes, and SHA-256 hashes. Use the recorded tool commits and generate outputs in a separate directory.

```sh
git clone https://github.com/hletrd/Sony-A7R6-research.git
cd Sony-A7R6-research
```

## Official references

- [Sony A7R V 4.00 release information](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm5/software/00292267)
- [Sony A7R VI 1.02 release information](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/software/00413269)
