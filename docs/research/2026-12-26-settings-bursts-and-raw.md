# A7R V and VI settings, burst rates, and RAW dimensions

December 26, 2026. The camera references are ILCE-7RM5 4.00 and ILCE-7RM6 1.02. The measurements here cover published settings definitions and RAW analysis files. Camera firmware versions for the individual RAW samples are unspecified. The [earlier comparison](2026-12-26-a7rv-a7rvi-comparison.md) covers the stock video modes and recording tests.

## Which A7R V settings have evidence?

**Direct observation.** Camset 0.7.1 and the December 26 main branch have identical setting keys and proof data for R5 4.00. Of 2,842 records, 2,531 explicitly carry the unverified flag. The other 311 comprise 301 value lists and 10 sampled controls. This agrees with the published model page. An earlier issue comment reported 317. Use the count for the pinned version when interpreting an export. [Camset model page](https://github.com/camset-dev/camset/blob/58438ff8dec4665502541c29992828e650814319/docs/models/ILCE-7RM5_fw4.00.md), [December 10 issue comment](https://github.com/camset-dev/camset/issues/27#issuecomment-7595930877)

| Question | Evidence |
| --- | --- |
| Does the stock R5 select a subject class automatically? | The measured Recognition Target list has seven choices. Sony documents Auto within the Animal/Bird priority setting. On the R6, Auto is also a top-level target that can choose among multiple enabled classes. [R5 guide](https://helpguide.sony.net/ilc/2230/v1/en/contents/TP1000669441.html), [R6 guide](https://helpguide.sony.net/ilc/2620/v1/en/contents/211h_recognition_target.html) |
| Does Camset prove R5 Pre-Capture or LUT support? | Pre-Capture, Pre-Capture Rec Time, Pre-Capture Shutter Rel, Auto Framing, Select LUT, Display LUT, and De-Squeeze Display all carry the unverified flag. Even a complete-looking On/Off list can carry that flag. [R5 definition](https://github.com/camset-dev/camset/blob/58438ff8dec4665502541c29992828e650814319/editor/definitions/ILCE-7RM5_fw4.00.json) |
| What about the custom AF port? | Hearts-Ace reported implementing Auto in 4.78 on December 17. Both 4.78 and 4.85 receipts say `device_acceptance_tested: false`. The reported implementation and its behavior while tracking moving subjects require different evidence. The reviewed receipts contain no AF hit-rate measurement. [Author comment](https://github.com/Hearts-Ace/sony-a7r5-custom-firmware/issues/5#issuecomment-7809320481), [4.78 receipt](https://github.com/Hearts-Ace/sony-a7r5-custom-firmware/blob/8f675a58c66e34837fb63084ee71001c18a2a0f2/publication/4.78/validation.json), [4.85 receipt](https://github.com/Hearts-Ace/sony-a7r5-custom-firmware/blob/a6dec4bce5acfb8f12c6cd87169fda7704564b2a/publication/4.85/validation.json) |

**External reports on Open Gate.** ArakiW removed its own 3:2, 2.35:1, and de-squeeze changes in 4.25 after reporting 25p recording freezes and USB storage lockups. The December 25 documentation still lists these reversions for 4.39. The successful 59.94p clip came from lynchseattle's separate Arcane Lantern contribution. PR #10 remained open at the check. Its 3168 × 2112 input scales by 40/33 on each axis to 3840 × 2560. The 46.9% increase in pixel count comes from resampling. [Removal commit](https://github.com/ArakiW/sony-a7r5-custom-firmware/commit/ef69da52042e3f3c94795df8f7aa6922ab9b10d5), [4.39 feature limits](https://github.com/ArakiW/sony-a7r5-custom-firmware/blob/767ce766604aa39b4552cd80d898617fe2f1669b/README_EN.md), [59.94p report](https://github.com/ArcaneLantern/a7rv-open-gate-test/pull/10)

## Language evidence by market

Sony Japan distinguishes Japanese-only domestic models from its multilingual overseas models. Yodobashi lists the overseas **ILCE-7RM5 BQJE3** and **ILCE-7RM6 BQJE3** with English and Korean. A Japanese purchase and an English menu can therefore coexist on a factory overseas unit. To assess a reported language change, the evidence needs to identify the original market variant, firmware, initial language choices, and menu after a restart. [Sony Japan Alpha FAQ](https://support.sony.jp/electronics/support/articles/S1110278024681), [R5 overseas listing](https://www.yodobashi.com/product/100000001007506697/), [R6 overseas listing](https://www.yodobashi.com/product/100000001009925316/)

**Unverified.** No new public confirmation appeared in the [R6 1.02 issue](https://github.com/ma1co/Sony-PMCA-RE/issues/773). Neither reviewed Camset revision contains an R6 definition. Both Sony guides exclude Language from Save/Load. The [earlier four-language comparison](2026-12-07-regional-menu-resource-coverage.md) measures resources in the update package. A persistent change on a restricted R6 remains unverified. [R5 Save/Load](https://helpguide.sony.net/ilc/2230/v1/en/contents/TP0002927434.html), [R6 Save/Load](https://helpguide.sony.net/ilc/2620/v1/en/contents/0601_save_load_settings.html)

## Burst speed and AF tracking

**Sony documentation.** The R6 electronic Hi+ example uses AF-C, 1/250 to 1/8000 s, and an aperture of f/22 or wider. The lens groups give maximum rates with tracking. Lens version, AF priority, and aperture also matter. Sony includes the SEL14TC and SEL20TC combinations in the entries for both 70–200 mm F2.8 GM generations and the 200–600 mm G. [Sony Canada lens table](https://www.sony.ca/en/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/articles/DITU26200501)

| R6 electronic AF-C maximum | Selected Sony lens codes |
| --- | --- |
| 30 fps | SEL70200GM2, SEL70200G2, SEL85F14GM2, SEL200600G, SEL400800G |
| 20 fps | SEL70200GM, SEL85F14GM, SEL50F14Z, SEL50M28 |
| 15 fps | SEL70200G, SEL70300G, SEL90M28G, SEL2470Z |
| Conflicting entries | Sony USA and Canada both list SEL50F18F in the 20 and 15 fps groups. Its exact maximum remains unresolved here. [Sony USA table](https://www.sony.com/electronics/support/articles/DITU26200501) |

Sony explicitly caps the R6's **20 fps setting** at 15 fps with Lossless Compressed or Compressed (HQ) RAW. That footnote is specific to the selected speed. Pre-Capture offers 0.03–1.0 s with the electronic shutter, subject to image quality, recording speed, and temperature. [Continuous shooting](https://helpguide.sony.net/ilc/2620/v1/en/contents/0407C_drivemode_continuous.html), [Pre-Capture](https://helpguide.sony.net/ilc/2620/v1/en/contents/231h_pre_capture.html)

For the R5, Sony quotes about 583 compressed, 547 lossless L, or 135 uncompressed RAW frames in Hi+ on a CEA-G160T and notes that the latter two formats slow the burst. ArakiW's electronic Hi+ option lacks a published sustained 61 MP burst sequence with target-tracking results in the reviewed feature table. A frame count, shutter exposure time, and tracked frames per second each answer a different question. [Sony R5 burst table](https://helpguide.sony.net/ilc/2230/v1/en/contents/TP0002911187.html), [ArakiW 4.39](https://github.com/ArakiW/sony-a7r5-custom-firmware/blob/767ce766604aa39b4552cd80d898617fe2f1669b/README_EN.md)

## RAW decoder coverage and dimensions

**Direct source observation.** DNGLab 0.8.0 lists both cameras. Its R6 contributor chairman2s tested lossless files in August. The separate ARW6 decoder by abbradar merged October 26, after the August 30 release. The reviewed December 17 main revision has eight R6 analysis records in `arw6` and four in `raw_modes`. A feature list naming the camera alone leaves the compressed variant ambiguous. [Release](https://github.com/dnglab/dnglab/releases/tag/v0.8.0), [Lossless tests](https://github.com/dnglab/dnglab/pull/796), [ARW6 contribution](https://github.com/dnglab/dnglab/pull/825), [R6 test records](https://github.com/dnglab/dnglab/tree/f8be5298db0e481df0207c52df33fc82cfb43962/rawler/data/testdata/rawdb/Sony/ILCE-7RM6)

**Direct measurement of published metadata.** All 21 recorded crop rectangles fit their decoded arrays and match a Sony 3:2 still-image size for that model. The R5 lossless M pair is especially instructive. Full-frame and Super 35 samples share the same decoded dimensions and crop size, with different crop origins. Dimensions alone cannot identify the sensor mode. The recorded decoder bit-depth field also gives no measurement of sensor readout precision. [R5 test records](https://github.com/dnglab/dnglab/tree/f8be5298db0e481df0207c52df33fc82cfb43962/rawler/data/testdata/rawdb/Sony/ILCE-7RM5), [R5 specifications](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm5/specifications), [R6 specifications](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/specifications), [All 21 measurements](../../data/2026-12-26-dnglab-geometry.csv)

| Selected records | Decoded array | Crop origin (x, y) | Output crop |
| --- | --- | --- | --- |
| R5 full-frame lossless L | 9728 × 6656 | 32, 20 | 9504 × 6336 |
| R5 full-frame lossy or uncompressed | 9600 × 6376 | 32, 20 | 9504 × 6336 |
| R5 lossless M full-frame / Super 35 | 6656 × 4608 | 20, 12 / 16, 10 | 6240 × 4160 |
| R6 full-frame raw_modes / arw6 | 10240 × 7168 / 10016 × 6672 | 12, 8 | 9984 × 6656 |
| R6 APS-C raw_modes / arw6 | 6656 × 4608 / 6592 × 4372 | 16, 10 | 6528 × 4352 |

## Reproduction

Read-only source inspection on Darwin arm64 with GitHub CLI 2.108.0, jq 1.7.1-apple, and Node.js 26.15.1. The Camset JSON files have SHA-256 `1340faa8c0e7573b4371f8a8c21398905e187552157e92228edf1283b9e83b21` for 0.7.1 and `fe0aa71a3d833661108fad45c671dfde098b427bba90787e41c70dfa1743a9c4` for main. Both commands below produced `c5babba4cff7b714d161804452d7fb519e529d0ad08b20df71dce3775b07e831` for the sorted key/proof pairs. Exit status was 0.

```sh
for ref in 58438ff8dec4665502541c29992828e650814319 0bde5934035cb6bb9b5fd3a7ca2bd047edc53747
do
  gh api -H 'Accept: application/vnd.github.raw+json' \
    "repos/camset-dev/camset/contents/editor/definitions/ILCE-7RM5_fw4.00.json?ref=$ref" |
    jq -cS '[.settings[] | [.key, .proved]] | sort' |
    shasum -a 256
done
```

For the CSV, enumerate the `*.analyze.yaml` files under the two linked DNGLab model directories at `f8be5298db0e481df0207c52df33fc82cfb43962`. Each fixture path is relative to `rawler/data/testdata/rawdb/Sony/`. Read `rawWidth`, `rawHeight`, `cropArea.p.x`, `cropArea.p.y`, `cropArea.d.w`, and `cropArea.d.h` from each analysis file. The read-only queries returned 9 R5 and 12 R6 records. The comparison used published metadata only. Independent decoding of the original ARWs, real-camera AF testing, and recording in newly integrated menu modes remain open.
