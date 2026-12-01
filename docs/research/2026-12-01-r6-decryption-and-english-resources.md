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

**Inference.** English menu text ships in the official Japan update package. Its presence makes a regional availability restriction more plausible than an update package with no English menu text. The installed resources and language selection behavior of a restricted body remain unverified.

## Language change evidence

- **Direct source observation.** PMCA-RE Reloaded `v1.16.0` at `b4b1eb113d176fa32fae08188044bc04bba26f75` still returns `SenserV2Unsupported` and marks the R6 community report as disputed. [Release](https://github.com/masterflai/pmca-re-reloaded/releases/tag/v1.16.0) · [Authentication code](https://github.com/masterflai/pmca-re-reloaded/blob/b4b1eb113d176fa32fae08188044bc04bba26f75/crates/pmca-usb/src/senser.rs#L403-L420) · [Device table](https://github.com/masterflai/pmca-re-reloaded/blob/b4b1eb113d176fa32fae08188044bc04bba26f75/crates/pmca-app/src/devices.rs#L529-L535)
- **External report.** On July 19, `menega` reported that a Korean-market R6 on **1.01** returned its model and firmware over USB and then failed service authentication with `Invalid response: 9`. This report concerns an earlier firmware version and a specified market. The response payload and the user's own 1.02 behavior remain unverified. [Sony-PMCA-RE fork issue](https://github.com/LAK132/Sony-PMCA-RE/issues/1)
- **External report.** On November 28, `rohanpandula` reported mapping 211 still-photo settings on an R6 running **1.02** with Camset. The issue describes still-photo settings. Sony's documentation lists `Language` as excluded from its `Save/Load Settings` feature. [Camset report](https://github.com/camset-dev/camset/issues/10) · [Sony Help Guide](https://helpguide.sony.net/ilc/2620/v1/en/contents/0601_save_load_settings.html)
- **External claims.** An August 4 post in issue #722 claims a Japan-market R6 language unlock without a firmware version or verification. The Camera Language service lists the R6 as requiring a compatibility inquiry. Its public listing gives no 1.02 result. [Issue #722](https://github.com/ma1co/Sony-PMCA-RE/issues/722#issuecomment-5179594570) · [Service compatibility list](https://cameralanguage.com/en/)

**Unverified.** No reproducible public report reviewed here demonstrated activating English on a region-restricted R6 running 1.02 and retaining it after a restart. All local checks used firmware files and source code.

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
