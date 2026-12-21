# A7R VI public status on December 21

## Firmware and camera-side support

**Direct observation.** Sony's Japan and US support pages still list 1.02 as the latest body firmware for `ILCE-7RM6`. The R6 1.02 diagnostics issue #773 remains open with zero public replies. The region-restricted English-menu change remains unverified in the sources reviewed. [Sony Japan](https://support.sony.jp/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads) · [Sony US](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads) · [Diagnostic report](https://github.com/ma1co/Sony-PMCA-RE/issues/773)

**Direct source observation.** PMCA-RE Reloaded 1.20.0, released on December 18 at `f159288fa279b99bf828d65ed3498f407c006678`, still reports `SenserV2Unsupported` for the newer service authentication and lists the A7R VI as disputed. Camset 0.6.5 at `15a88a180d9465fefb41133da3b4a74fff6060e3` and the reviewed `main` definitions directory had no R6 definition. The R6 stills mapping issue remains open. [PMCA release](https://github.com/masterflai/pmca-re-reloaded/releases/tag/v1.20.0) · [PMCA authentication status](https://github.com/masterflai/pmca-re-reloaded/blob/f159288fa279b99bf828d65ed3498f407c006678/crates/pmca-usb/src/senser.rs#L403-L420) · [PMCA device table](https://github.com/masterflai/pmca-re-reloaded/blob/f159288fa279b99bf828d65ed3498f407c006678/crates/pmca-app/src/devices.rs#L610-L619) · [Camset 0.6.5 definitions](https://github.com/camset-dev/camset/tree/15a88a180d9465fefb41133da3b4a74fff6060e3/editor/definitions) · [Camset mapping issue](https://github.com/camset-dev/camset/issues/10)

**Direct source observation.** Arcane Lantern's unified Patch Kit catalogue contained 18 model directories at commit `f65c015886af7275da89562fbb7b0d4afcf83fac` on December 21. The catalogue had no `ILCE-7RM6` entry. R6 open gate remains unverified in the public project records reviewed. [Patch Kit catalogue](https://github.com/ArcaneLantern/arcane-lantern-patch-kit/tree/f65c015886af7275da89562fbb7b0d4afcf83fac/catalogue/cameras)

## RAW decoding and Bluetooth

**External reports.** Egami merged its Sony ARW6 Compressed RAW support on December 19 UTC. The contributor reported tests on 12 public R6 files and six A7 V files. On December 20 UTC, NarrativeApp merged its A7 V and A7R VI decoder changes onto its LibRaw 0.22.3 branch. These changes apply to software that reads photos on a computer. [Egami decoder PR](https://github.com/inexin/Egami/pull/632) · [NarrativeApp LibRaw PR](https://github.com/NarrativeApp/LibRaw/pull/7)

**External report.** Alpha GPS added the A7R VI to its documented compatibility list on December 20 UTC. The entry cites a user report on Android 17 with GrapheneOS covering successful Bluetooth pairing, GPS tagging, and remote shutter. The same report lists Wi-Fi as unsuccessful in that setup. [User report](https://github.com/Saschl/alpha-gps/issues/368) · [Compatibility documentation PR](https://github.com/Saschl/alpha-gps/pull/387)

## Daily review

The mac0 job produced all nine scheduled 09:00 KST reports from December 13 through December 21. The daily job tracks source changes. This review checked the corresponding public release notes, issues, and repository trees.
