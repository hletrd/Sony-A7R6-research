# A7R VI CAMSET and language support

## Firmware and service access

**Direct observation.** On 2026-12-09, Sony's Japan and US download pages still listed 1.02 as the latest A7R VI body firmware. The `fwtool` `a7iv` branch remained at the revision used for the [verified stock extraction](2026-12-01-r6-decryption-and-english-resources.md#offline-extraction). A new search of public reports found no reproducible English activation on a region-restricted R6 1.02. [Sony Japan](https://support.sony.jp/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads) · [Sony US](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads) · [fwtool branch](https://github.com/DavidBuchanan314/fwtool.py/tree/a7iv) · [R6 language issue](https://github.com/ma1co/Sony-PMCA-RE/issues/722)

**Direct source observation.** PMCA-RE Reloaded's latest stable release was `v1.19.0` at `db4ba7c8ed5983210c1f6c8113635fe17bd7e8e0`. Both that release and the reviewed `main` commit `743fd53e0eca255f1adb0ad975e51f944d7d9cfd` return `SenserV2Unsupported` for newer service authentication and mark R6 community support as disputed. The release notes' Japanese-to-English result refers to the `HDR-TG5V` camcorder. [Release notes](https://github.com/masterflai/pmca-re-reloaded/releases/tag/v1.19.0) · [Release authentication code](https://github.com/masterflai/pmca-re-reloaded/blob/db4ba7c8ed5983210c1f6c8113635fe17bd7e8e0/crates/pmca-usb/src/senser.rs#L403-L420) · [Current device table](https://github.com/masterflai/pmca-re-reloaded/blob/743fd53e0eca255f1adb0ad975e51f944d7d9cfd/crates/pmca-app/src/devices.rs#L608-L617)

**External report.** Later on December 9, `Yangzhihong23` reported two observations of a SENSER type 9 reply on the same A7R VI running **1.02**. The capture stopped after the first reply, and the camera remained in USB Mass Storage mode. The issue was open with no public replies at review time. This adds a reported type 9 observation on 1.02 to the earlier [Korean-market 1.01 report](https://github.com/LAK132/Sony-PMCA-RE/issues/1). A completed service session and an English-menu change remain unverified. [December 9 diagnostic report](https://github.com/ma1co/Sony-PMCA-RE/issues/773)

**Official documentation.** Sony added `ILCE-7RM6` support in Camera Remote SDK and Camera Remote Command 2.02.00. Sony describes remote camera controls, shooting, and image transfer in these public overviews. The pages contain no documented service authentication or regional language change for the R6. This review covers the public overviews. [Camera Remote SDK](https://support.d-imaging.sony.co.jp/app/sdk/en/) · [Camera Remote Command](https://support.d-imaging.sony.co.jp/app/cameraremotecommand/en/index.html)

## CAMSET scope

PMCA 1.19.0 adds reading CAMSET files over USB in PC Remote mode. The maintainer reports that the result matched the card export on an A7CR (`ILCE-7CR`). Sony's A7 V and A7R VI Help Guides list `Language` among the settings excluded from Save/Load Settings. Sony also limits loading to the same camera model and warns that firmware version differences can prevent loading. The USB transport gives another way to read the standard settings export. A language change using that export remains unverified. [PMCA CAMSET release notes](https://github.com/masterflai/pmca-re-reloaded/releases/tag/v1.19.0) · [A7 V Help Guide](https://helpguide.sony.net/ilc/2540/v1/en/contents/0601_save_load_settings.html) · [A7R VI Help Guide](https://helpguide.sony.net/ilc/2620/v1/en/contents/0601_save_load_settings.html)

**External report.** `rohanpandula` reported mapping 211 stills settings with 875 named choices on A7R VI 1.02 and a final restore with zero differences against the original settings backup. On December 7, `camset-dev` pointed to the A7 V definition as a reference for that mapping. Camset 0.5.1 (`1d4cec0636ef41a047ba759e33550842868e8240`) includes definitions for A7 V 2.00 and A7R V 4.00. Its published definitions directory had no R6 entry. [R6 mapping report](https://github.com/camset-dev/camset/issues/10) · [Maintainer follow-up](https://github.com/camset-dev/camset/issues/10#issuecomment-7496109322) · [Camset 0.5.1 release](https://github.com/camset-dev/camset/releases/tag/v0.5.1) · [Published definitions](https://github.com/camset-dev/camset/tree/1d4cec0636ef41a047ba759e33550842868e8240/editor/definitions)

**Direct source observation.** The A7 V and A7R V definition JSON files each contain 42 My Menu slot entries whose choice lists include the `Language` label. Neither definition contains a setting with `language` in its `.settings[].name` field. The 42 entries describe menu shortcuts. They supply no evidence of an editable display-language value in CAMSET. [A7 V definition](https://github.com/camset-dev/camset/blob/1d4cec0636ef41a047ba759e33550842868e8240/editor/definitions/ILCE-7M5_fw2.00.json) · [A7R V definition](https://github.com/camset-dev/camset/blob/1d4cec0636ef41a047ba759e33550842868e8240/editor/definitions/ILCE-7RM5_fw4.00.json)

## December 12 follow-up

**External report.** On December 10 UTC, `camset-dev` accepted the proposed scope for an initial stills-only A7R VI 1.02 definition and invited a pull request. The contribution would document the reported still-photo settings, with video modes available for later work. [Maintainer reply](https://github.com/camset-dev/camset/issues/10#issuecomment-7596361982)

**Direct observation.** On December 12, the latest Camset release was 0.5.3 at `3638286fc31625715a2394beb1a14b108223c170`. Its definitions directory and the current `main` directory had no R6 entry. The public pull-request search for `ILCE-7RM6` in the Camset repository returned zero results. The SENSER diagnostic issue #773 still had zero public replies. Sony still listed firmware 1.02, and PMCA-RE Reloaded's latest stable version remained 1.19.0. English-menu activation on a region-restricted R6 remains unverified. [Camset release](https://github.com/camset-dev/camset/releases/tag/v0.5.3) · [Definitions](https://github.com/camset-dev/camset/tree/3638286fc31625715a2394beb1a14b108223c170/editor/definitions) · [Diagnostic issue](https://github.com/ma1co/Sony-PMCA-RE/issues/773) · [Sony downloads](https://support.sony.jp/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads) · [PMCA release](https://github.com/masterflai/pmca-re-reloaded/releases/tag/v1.19.0)

## A7R VI video and RAW follow-up

**Direct observation.** On December 12, the Arcane Lantern organization listed 20 public repositories. None listed the A7R VI in its repository name. The organization's GitHub issue and pull-request search for `ILCE-7RM6` also returned zero results. Sony lists 7680 × 4320 for the R6's 8K recording and 3840 × 2160 for its 4K recording. A 3:2 open-gate recording on an R6 remains unverified in the sources reviewed. [Arcane Lantern repositories](https://github.com/orgs/ArcaneLantern/repositories) · [Sony R6 recording specifications](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/specifications) · [A7R V reports](2026-11-05-a7rv-feature-port-candidates.md#december-12-arcane-lantern-reports)

**External report.** On December 7, `puzza007` submitted an open PR in NarrativeApp's LibRaw fork carrying its A7 V and A7R VI ARW 6.0 changes onto LibRaw 0.22.3. The author reported identical decoded output before and after the port on 12 R6 and six A7 V files. This concerns decoding files on a computer. A separate open dnglab PR proposes an R6 lens-ID metadata fix and reports a hardware sample from the A7 V. It leaves R6 sample validation open. [NarrativeApp LibRaw PR](https://github.com/NarrativeApp/LibRaw/pull/7) · [dnglab PR](https://github.com/dnglab/dnglab/pull/1021)

## Reproduction

Inspect the pinned definitions using GitHub CLI and `jq`. The command prints settings counts and labels. It makes no camera connection.

```sh
for model in ILCE-7M5_fw2.00 ILCE-7RM5_fw4.00; do
  gh api -H 'Accept: application/vnd.github.raw+json' \
    "repos/camset-dev/camset/contents/editor/definitions/$model.json?ref=1d4cec0636ef41a047ba759e33550842868e8240" |
    jq '{model, settings: (.settings | length),
      named_language_settings: [.settings[].name | strings | select(test("language"; "i"))],
      names_with_language_choice: [.settings[] |
        select([.values | .. | strings | select(. == "Language")] | length > 0) | .name]}'
done
```
