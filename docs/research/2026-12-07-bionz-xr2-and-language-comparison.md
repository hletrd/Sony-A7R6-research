# BIONZ XR2 cameras and menu language evidence

The [regional firmware follow-up](2026-12-07-regional-menu-resource-coverage.md) adds the α6700 extraction, Japan-China byte comparisons, and per-language resource ID measurements.

## Camera lineup

Sony's November Alpha catalog and FX5 product materials identify three camera families using BIONZ XR2 as of 2026-12-07. The FX5B is the FX5 package without the XLR handle. [Sony Alpha catalog](https://www.sony.jp/products/catalog/ichigan-a1_a9_a7series_2611.pdf#page=8) · [Sony FX5 product page](https://pro.sony/ue_US/products/handheld-camcorders/ilme-fx5)

| Camera | Model | Material reviewed |
| --- | --- | --- |
| A7 V | `ILCE-7M5` | Sony Japan 2.00 body update, published kernel source, and public language reports |
| A7R VI | `ILCE-7RM6` | Sony Japan 1.02 body update, published kernel source, and the [regional download comparison](2026-12-01-r6-decryption-and-english-resources.md#regional-downloads) |
| FX5 / FX5B | `ILME-FX5` / `ILME-FX5B` | Sony Help Guides and the unversioned FX5 source catalog. The Japan download pages showed no body update for [FX5](https://support.sony.jp/electronics/support/products/ilme-fx5/downloads) or [FX5B](https://support.sony.jp/electronics/support/products/ilme-fx5b/downloads). |

Sony lists the A7R V, A1 II, A9 III, A7CR, α6700, FX3, FX3A, FX2, RX10 V, and RX1R III as BIONZ XR models. The A7R V serves as the previous-generation firmware control, and the α6700 serves as a comparison for a reported English-menu change. [Sony Alpha catalog](https://www.sony.jp/products/catalog/ichigan-a1_a9_a7series_2611.pdf#page=8) · [FX3](https://www.sony.jp/products/catalog/ILME-FX3.pdf#page=2) · [FX3A](https://www.sony.jp/products/catalog/ILME-FX3A.pdf#page=2) · [FX2](https://pro.sony/ue_US/pdf/products/handheld-camcorders/ilme-fx2#page=1) · [RX10 V](https://electronics.sony.com/imaging/compact-cameras/all-vlog-compact-cameras/p/dscrx10m5b) · [RX1R III](https://electronics.sony.com/imaging/compact-cameras/all-vlog-compact-cameras/p/dscrx1rm3b)

## A7 V firmware and language resources

**Direct observation.** The official Sony Japan A7 V 2.00 download measured 376,540,720 bytes and had SHA-256 `098290778a84236a0f2be44ac8398fd428d522b5c2c6676f19df23d09ee293d6`. The unmodified `a7iv` branch of `DavidBuchanan314/fwtool.py` at `a2f77d6e471ab084b5c7af85e65a5f1fe64cbfc5` exited `0`, with decrypter `CXD90201_k0`, internal model ID `0x50030020`, and internal version `2.00`. The input hash matched after extraction. The tested R6 package used the same decrypter label and reported model ID `0x50030030`. [Sony A7 V 2.00 release](https://support.sony.jp/electronics/support/software/00377433) · [Tested fwtool commit](https://github.com/DavidBuchanan314/fwtool.py/tree/a2f77d6e471ab084b5c7af85e65a5f1fe64cbfc5) · [R6 extraction](2026-12-01-r6-decryption-and-english-resources.md#offline-extraction)

A7 V 2.00, A7R VI 1.02, and A7R V 4.00 each contain the same six `string_english*.uxc` basenames. All six A7 V files and all six A7R V files differ in content from the corresponding R6 files. Each model's `string_english_func_j.uxc` contains the five tested English menu labels, including `White Balance` and `Focus Mode`. The A7 V sample measured 175,256 bytes with SHA-256 `a6730021ca412ff22c0a034857d8120fa40141691f2f302dc70c6ffaaf0eebeb`. This establishes shared resource naming and observable English text across both processor generations.

**External report.** `Sujygunsmoke` claimed an A7 V language change on June 6 and posted a photo on August 8. The photo shows a body marked `α7 V` with English selected and the NTSC/PAL menu visible. The photo and claim leave the original region, firmware version, and pre-change state unverified. The issue title names the R6 and FX5 as well. The body text and photo concern the A7 V. [Issue #716](https://github.com/ma1co/Sony-PMCA-RE/issues/716) · [Photo comment](https://github.com/ma1co/Sony-PMCA-RE/issues/716#issuecomment-5227655977)

## Published Linux source comparison

**Direct observation.** The three Sony kernel archives passed `gzip -t`, and each top-level `Makefile` identifies Linux 5.15.179. A streaming `tarfile` comparison matched regular files by path and SHA-256. All three archives contain 60,683 regular files with the same paths. The 4,259 remaining entries match by path, type, and link target. The comparison covers the published source archives. Build options, the kernel installed on an individual camera, and proprietary menu and service code remain outside this result.

| Sony source catalog | Archive bytes | SHA-256 | Regular files matching A7R VI 1.02 |
| --- | ---: | --- | ---: |
| [A7 V 2.00](https://oss.sony.net/Products/Linux/DI/ILCE-7M5_Ver200.html) | 151,536,976 | `a0bfc71e8ec4c2296fe736884ed6b0e8ca12ad0fa544089b5454c7f966584f80` | 60,666 of 60,683 |
| [A7R VI 1.02](https://oss.sony.net/Products/Linux/DI/ILCE-7RM6_Ver102.html) | 151,550,557 | `5593d21039d33342e0408eb5ccdebc628a0280217a0d2c56b990fffb0cba1b07` | Reference |
| [FX5, unversioned](https://oss.sony.net/Products/Linux/B2B/ILME-FX5.html) | 151,522,353 | `1e1cf32816e841462bd1d0f4e93c4897a44d0a9b95641387c74cafb6d6f44190` | 60,665 of 60,683 |

## FX5 and α6700 language evidence

**Direct documentation observation.** The FX5 and FX5B English Help Guide describes `Maintenance > Language`. The Japanese guide omits that section. Available languages on individual Japanese-market FX5 bodies, FX5 service authentication, and any language change after purchase remain unverified. [English Help Guide](https://helpguide.sony.net/ilc/2630/v1/en/contents/maintenance.html) · [Japanese Help Guide](https://helpguide.sony.net/ilc/2630/v1/ja/contents/maintenance.html)

**External report.** `mingwucn/Sony_research_6700` targets the mainland China α6700 (`ILCE-6700`, `CN1`, firmware 2.00). The November 2 issue update reports working native English on the modified camera and reports that the FTP menu was absent on the same camera. The repository's offline tests and release are separate evidence from the owner report. This review inspected the public record at `55054b91319393c598246c2e8302f84c0f74eab0`. The α6700 uses BIONZ XR. [Reviewed project](https://github.com/mingwucn/Sony_research_6700/tree/55054b91319393c598246c2e8302f84c0f74eab0) · [November 2 owner report](https://github.com/mingwucn/Sony_research_6700/issues/1#issuecomment-6582710086) · [Sony α6700 specifications](https://electronics.sony.com/imaging/interchangeable-lens-cameras/aps-c/p/ilce6700-b)

**Inference and limits.** The A7 V is the strongest available R6 firmware comparison because both official packages were extracted locally with the same tool revision and Sony publishes closely related Linux sources. The α6700 owner report shows that English resource presence and actual selection can be tested separately. PMCA-RE Reloaded still records disputed community support for the A7 V and R6 and reports the newer service authentication as unsupported. A reproducible English activation on a region-restricted R6 1.02, A7 V 2.00, or FX5 remains unverified. No camera was used in this review. [PMCA device table](https://github.com/masterflai/pmca-re-reloaded/blob/f77723e7c013f87f1ecfe9a1ef1b8d81c6f31da8/crates/pmca-app/src/devices.rs#L525-L535) · [Authentication status](https://github.com/masterflai/pmca-re-reloaded/blob/f77723e7c013f87f1ecfe9a1ef1b8d81c6f31da8/crates/pmca-usb/src/senser.rs#L403-L420)

## Reproduction

The A7 V run used macOS 27.2.1 arm64, CPython 3.14.2 managed with uv 0.13.5, pycryptodomex 3.24.1, and PyYAML 6.0.3. The following commands use the local `.venv` from the [R6 experiment](2026-12-01-r6-decryption-and-english-resources.md#reproduction).

```sh
set -e
result_dir=$(mktemp -d)
curl --proto '=https' --proto-redir '=https' -fsSL -o "$result_dir/A7V_2.00.DAT" \
  'https://support.d-imaging.sony.co.jp/download/NEX/pHc079e9a9/BODYDATA.DAT?fm=jp'
test "$(wc -c < "$result_dir/A7V_2.00.DAT")" -eq 376540720
shasum -a 256 "$result_dir/A7V_2.00.DAT"
git clone --branch a7iv https://github.com/DavidBuchanan314/fwtool.py.git "$result_dir/fwtool"
git -C "$result_dir/fwtool" checkout --detach a2f77d6e471ab084b5c7af85e65a5f1fe64cbfc5
.venv/bin/python "$result_dir/fwtool/fwtool.py" unpack -f "$result_dir/A7V_2.00.DAT" -o "$result_dir/A7V"
rg 'crypterName|model:|version:' "$result_dir/A7V/config.yaml"
rg --files --no-ignore "$result_dir/A7V/firmware.tar_unpacked" -g 'string_english*.uxc'
shasum -a 256 "$result_dir/A7V_2.00.DAT"
```

For the kernel check, download `linux-kernel.tar.gz` from each catalog above under a separate filename and confirm its size and hash. Read `linux-kernel/Makefile` with `tar -xOzf`. Stream each archive with Python `tarfile` in `r|gz` mode and compare a mapping of regular-file path to SHA-256. Compare other entries by path, type, and link target.
