# A7R VI 1.02 decryption and English resources

## Firmware release

Sony's Japan and US download pages still listed 1.02 as the latest ILCE-7RM6 body firmware on 2026-12-01. The input was the official Japan `BODYDATA.DAT` downloaded and compared on November 25. It is 338,327,032 bytes with SHA-256 `831fa09a2839840cd0066fec2cc7ad68c0bb574ecd28ecd4305a64690eb454e9`. This identifies the tested package. The user's camera market remains unconfirmed. [Sony Japan](https://support.sony.jp/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads) · [Sony US](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads) · [November 25 comparison](2026-11-25-r6-firmware-1.02.md#package-identity-and-analysis)

## Offline extraction

**Direct observation.** The unmodified `a7iv` branch of `DavidBuchanan314/fwtool.py` at `a2f77d6e471ab084b5c7af85e65a5f1fe64cbfc5` decrypted and extracted the official R6 1.02 package. The branch added `CXD90201` and DRF support on November 29. The R5 4.00 input served as a positive control in the same run. [Tested revision](https://github.com/DavidBuchanan314/fwtool.py/tree/a2f77d6e471ab084b5c7af85e65a5f1fe64cbfc5) · [CXD90201 commit](https://github.com/DavidBuchanan314/fwtool.py/commit/03da27f0a44208d1178ee6b97de2bf70d6358b2a) · [Firmware manifest](../../data/firmware-manifest.json)

| Input | Exit code | Decrypter reported by fwtool | Internal model ID | Internal version |
| --- | ---: | --- | --- | --- |
| A7R VI 1.02, Sony Japan | `0` | `CXD90201_k0` | `0x50030030` | `1.02` |
| A7R V 4.00, local control | `0` | `CXD90057_k8` | `0x11030080` | `4.00` |

The R6 output contained `firmware.fdat` (337,004,544 bytes), `firmware.tar` (336,750,080 bytes), and `updater.img` (253,952 bytes), with extracted files and `config.yaml`. The R6 SHA-256 matched the November 25 record before and after the run. The earlier `No decrypter found` result applies to the previous tool commit. The decrypter label describes the successful tool path. Repacking, camera signature validation, installation, and runtime behavior remain unverified.

## English menu resources

**Direct observation.** Six `string_english*.uxc` files are present in the R6 application resources. `string_english_func_j.uxc` contains the ASCII labels `White Balance`, `Shutter Speed`, `Focus Mode`, `Image Quality`, and `Movie Settings`. The resource is 171,856 bytes with SHA-256 `a917b7dcf9797b49465c2c124ba2f50f707e4ec5de8b17d2440dc889f7b6a038`.

## Regional downloads

**Direct observation.** Sony China's ILCE-7RM6 1.02 download, article `00003255`, completed with HTTP 200 and redirected to the same Sony CDN object as Sony Japan's 1.02 download. Both full files were 338,327,032 bytes and had the same SHA-256. `cmp -s` returned `0`. The English resources verified in the Japan package are therefore also present in the China package. [Sony Japan release](https://support.sony.jp/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/software/00413256) · [Sony China release](https://service.sony.com.cn/download/firm/00003255.html) · [Firmware manifest](../../data/firmware-manifest.json)

Sony Japan and Sony China also link to the same `SCREADER.DAT` CDN object. HTTP HEAD requests followed both regional links to the same URL and returned HTTP 200, a matching ETag, and a content length of 2,377,576,088 bytes. The screen-reader check used response headers. [Sony Japan screen-reader download](https://support.sony.jp/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/software/00384399) · [Sony China screen-reader download](https://service.sony.com.cn/download/firm/00003231.html)

## Sony language settings

- **Initial setup.** The English Help Guide places language selection on the camera before Creators' App pairing. The Japanese guide begins with accessibility and privacy settings. Both guides list date and time, automatic power-off temperature, and device name as the settings handled by Creators' App during initial setup. [English setup guide](https://helpguide.sony.net/ilc/2620/v1/en/contents/211h_initial_settings.html) · [Japanese setup guide](https://helpguide.sony.net/ilc/2620/v1/ja/contents/211h_initial_settings.html)
- **Screen reader.** The English, Korean, and Simplified Chinese guides describe adding an available screen-reader language and optionally changing the display language with it. They say available languages vary by country or region. The Japanese guide describes updating screen-reader data and omits the add-language option. Sony Asia's support article describes language-setting restrictions for Japanese purchases and limits English selection for Chinese purchases. Availability on a specific restricted R6 remains unverified. [English guide](https://helpguide.sony.net/ilc/2620/v1/en/contents/202h_screen_reader.html) · [Korean guide](https://helpguide.sony.net/ilc/2620/v1/ko/contents/202h_screen_reader.html) · [Chinese guide](https://helpguide.sony.net/ilc/2620/v1/zh-cn/contents/202h_screen_reader.html) · [Japanese guide](https://helpguide.sony.net/ilc/2620/v1/ja/contents/202h_screen_reader.html) · [Sony Asia restrictions](https://www.sony-asia.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/articles/00007605)

**Inference.** Identical body firmware files coexist with different language options documented by Sony. This supports a body-dependent availability restriction. The location and behavior of that restriction on the user's camera remain unverified.

## Language change evidence

- **Direct source observation.** PMCA-RE Reloaded `v1.16.0` at `b4b1eb113d176fa32fae08188044bc04bba26f75` still returns `SenserV2Unsupported` and marks the R6 community report as disputed. [Release](https://github.com/masterflai/pmca-re-reloaded/releases/tag/v1.16.0) · [Authentication code](https://github.com/masterflai/pmca-re-reloaded/blob/b4b1eb113d176fa32fae08188044bc04bba26f75/crates/pmca-usb/src/senser.rs#L403-L420) · [Device table](https://github.com/masterflai/pmca-re-reloaded/blob/b4b1eb113d176fa32fae08188044bc04bba26f75/crates/pmca-app/src/devices.rs#L529-L535)
- **External report.** On July 19, `menega` reported that a Korean-market R6 on **1.01** returned its model and firmware over USB and then failed service authentication with `Invalid response: 9`. This report concerns an earlier firmware version and a specified market. The response payload and the user's own 1.02 behavior remain unverified. [Sony-PMCA-RE fork issue](https://github.com/LAK132/Sony-PMCA-RE/issues/1)
- **External report.** On November 28, `rohanpandula` reported mapping 211 still-photo settings on an R6 running **1.02** with Camset. The issue describes still-photo settings. Sony's documentation lists `Language` as excluded from its `Save/Load Settings` feature. [Camset report](https://github.com/camset-dev/camset/issues/10) · [Sony Help Guide](https://helpguide.sony.net/ilc/2620/v1/en/contents/0601_save_load_settings.html)
- **External claims.** An August 4 post in issue #722 claims a Japan-market R6 language unlock without a firmware version or verification. The Camera Language service lists the R6 as requiring a compatibility inquiry. Its public listing gives no 1.02 result. [Issue #722](https://github.com/ma1co/Sony-PMCA-RE/issues/722#issuecomment-5179594570) · [Service compatibility list](https://cameralanguage.com/en/)

**Unverified.** No reproducible public report reviewed here demonstrated activating English on a region-restricted R6 running 1.02 and retaining it after a restart. All local checks used firmware files and source code.

## December 7 compatibility review

The [BIONZ XR2 comparison](2026-12-07-bionz-xr2-and-language-comparison.md) records the A7 V 2.00 extraction, FX5 source and Help Guide comparison, and the α6700 language report.

**Direct observation.** Sony's Japan, US, and South Korea support listings still showed body firmware 1.02. The `fwtool` `a7iv` branch and PR #52 both pointed to the revision tested above. [Sony Japan](https://support.sony.jp/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads) · [Sony US](https://www.sony.com/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads) · [Sony Korea](https://www.sony.co.kr/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads) · [fwtool PR #52](https://github.com/ma1co/fwtool.py/pull/52)

**Direct source observation.** PMCA-RE Reloaded's latest stable release, `v1.18.2` at `93dc56a7d568b2b9a4a931a0c36cd90a7c86e2fd`, and its latest prerelease, `v1.19.0-rc.4` at `e330c9b724f72dd3a830893304e18760ff33a349`, both return `SenserV2Unsupported`. Their `senser.rs` and `devices.rs` files matched byte for byte across the two revisions. The device table continued to mark the R6 community report as disputed. [Stable release](https://github.com/masterflai/pmca-re-reloaded/releases/tag/v1.18.2) · [Prerelease](https://github.com/masterflai/pmca-re-reloaded/releases/tag/v1.19.0-rc.4) · [Authentication code](https://github.com/masterflai/pmca-re-reloaded/blob/e330c9b724f72dd3a830893304e18760ff33a349/crates/pmca-usb/src/senser.rs#L403-L420) · [Device table](https://github.com/masterflai/pmca-re-reloaded/blob/e330c9b724f72dd3a830893304e18760ff33a349/crates/pmca-app/src/devices.rs#L529-L535)

**External specification.** Yodobashi Camera's product listing identifies `ILCE-7RM6 BQJE3` as an Overseas Model offered since June 5, 2026, and lists English and Korean among its factory menu languages. Sony Japan's general Alpha language FAQ also distinguishes domestic and Overseas Models. These sources describe retail configurations. The market of the user's body remains unconfirmed. [Yodobashi product specifications](https://www.yodobashi.com/product/100000001009925316/) · [Sony Japan language FAQ](https://support.sony.jp/electronics/support/articles/S1110278024681)

**Unverified.** A new search using `ILCE-7RM6`, `A7R VI`, and `A7RVI` found no reproducible English activation report on a region-restricted 1.02 body. Issue #722 still contained the single August claim. The Camera Language service continued to list the model as requiring a compatibility inquiry. MenuLang Unlock's public list included the A7R V and had no entry for the A7R VI. [Issue #722](https://github.com/ma1co/Sony-PMCA-RE/issues/722) · [Camera Language model list](https://cameralanguage.com/en/) · [MenuLang Unlock model list](https://menulangunlock.com/en/cameras/)

## Reproduction

The run used macOS 27.2.1 arm64, CPython 3.14.2 managed with uv 0.13.5, pycryptodomex 3.24.1, and PyYAML 6.0.3. Run from a local workspace containing the two verified inputs and this Python environment at `.venv`. Place the Sony Japan package at `BODYDATA.DAT`.

```sh
set -e
result_dir=$(mktemp -d)
git clone --branch a7iv https://github.com/DavidBuchanan314/fwtool.py.git "$result_dir/fwtool"
git -C "$result_dir/fwtool" checkout --detach a2f77d6e471ab084b5c7af85e65a5f1fe64cbfc5
shasum -a 256 BODYDATA.DAT A7R5_4.00.DAT
.venv/bin/python "$result_dir/fwtool/fwtool.py" unpack -f BODYDATA.DAT -o "$result_dir/R6"
.venv/bin/python "$result_dir/fwtool/fwtool.py" unpack -f A7R5_4.00.DAT -o "$result_dir/R5"
rg 'crypterName|model:|version:' "$result_dir/R6/config.yaml" "$result_dir/R5/config.yaml"
rg --files --no-ignore "$result_dir/R6/firmware.tar_unpacked" -g 'string_english*.uxc'
resource="$result_dir/R6/firmware.tar_unpacked/0700_part_image/dev/nflasha15.gz_unpacked_unpacked/share/app/string_english_func_j.uxc"
shasum -a 256 "$resource"
rg -a -o 'White Balance|Shutter Speed|Focus Mode|Image Quality|Movie Settings' "$resource" | sort -u
shasum -a 256 BODYDATA.DAT A7R5_4.00.DAT
```

For the regional check, fetch both support-page download URLs into separate files. After both downloads complete, check the byte lengths and SHA-256, then compare with `cmp -s`.

```sh
set -e
result_dir=$(mktemp -d)
for market in jp cn; do
  curl --proto '=https' --proto-redir '=https' -fsSL \
    -o "$result_dir/BODYDATA-$market.DAT" \
    "https://support.d-imaging.sony.co.jp/download/NEX/by48483927/BODYDATA.DAT?fm=$market"
  wc -c < "$result_dir/BODYDATA-$market.DAT"
  shasum -a 256 "$result_dir/BODYDATA-$market.DAT"
  curl --proto '=https' --proto-redir '=https' -fsSIL \
    -w 'Effective URL: %{url_effective}\n' \
    "https://support.d-imaging.sony.co.jp/download/NEX/Oh4511df38/SCREADER.DAT?fm=$market"
done
cmp -s "$result_dir/BODYDATA-jp.DAT" "$result_dir/BODYDATA-cn.DAT"
```
