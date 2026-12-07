# Regional firmware and menu resource coverage

## Regional firmware downloads

**Direct observation.** Separate downloads from Sony's Japanese and mainland Chinese support pages were compared for three models. Each pair matched in byte length, SHA-256, and `cmp -s` (exit `0`). The A7R VI result comes from the [December 1 comparison](2026-12-01-r6-decryption-and-english-resources.md#regional-downloads). The A7 V and α6700 results are new measurements from December 7. The market labels refer to Sony's download pages.

| Body firmware | Bytes per download | SHA-256 of both downloads | Sony release pages |
| --- | ---: | --- | --- |
| A7R VI `ILCE-7RM6` 1.02 | 338,327,032 | `831fa09a2839840cd0066fec2cc7ad68c0bb574ecd28ecd4305a64690eb454e9` | [Japan](https://support.sony.jp/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/software/00413256) · [China](https://service.sony.com.cn/download/firm/00003255.html) |
| A7 V `ILCE-7M5` 2.00 | 376,540,720 | `098290778a84236a0f2be44ac8398fd428d522b5c2c6676f19df23d09ee293d6` | [Japan](https://support.sony.jp/electronics/support/software/00377433) · [China](https://service.sony.com.cn/download/firm/00003218.html) |
| α6700 `ILCE-6700` 2.00 | 1,024,017,848 | `d3c7db5b9b40c89b11ecf03addf0f6ff1d9b917acf9f55e46360462e86db847c` | [Japan](https://support.d-imaging.sony.co.jp/www/cscs/firm/?area=jp&lang=jp&mdl=ILCE-6700) · [China](https://service.sony.com.cn/download/firm/00003046.html) |

The A7 V links resolved to Sony CDN object `pHc079e9a9/BODYDATA.DAT`. The α6700 links resolved to `tF4c94033c/BODYDATA.DAT`. The α6700 digest also matches the independent download recorded by `mingwucn`. That comparison ties the present file analysis to the same official package the project collected. [Third-party acquisition record](https://github.com/mingwucn/Sony_research_6700/blob/55054b91319393c598246c2e8302f84c0f74eab0/research/MAINLAND_FIRMWARE_SOURCE.md)

**Direct observation.** The China α6700 package was unpacked with the unmodified `a7iv` branch of `DavidBuchanan314/fwtool.py` at `a2f77d6e471ab084b5c7af85e65a5f1fe64cbfc5`. The `unpack` command exited `0`. Its `config.yaml` reports decrypter `CXD90057_k8`, model ID `0x20030001`, and version `2.00`. The input SHA-256 matched after extraction. [Tested fwtool revision](https://github.com/DavidBuchanan314/fwtool.py/tree/a2f77d6e471ab084b5c7af85e65a5f1fe64cbfc5)

## Menu resource coverage

**Direct observation.** The four stock packages contain indexed UXC-v7 resources for English, Japanese, Simplified Chinese, and Korean. Within each model, all four languages have the same set of `(bank suffix, resource ID)` pairs across the tested banks. Record counts include each bank separately. A resource ID reused across banks counts once in the distinct-ID column. Empty strings count as indexed records and are shown for English.

| Model and version | Banks per language | Records per language | Distinct IDs per language | Empty English records |
| --- | ---: | ---: | ---: | ---: |
| α6700 2.00 | 4 | 11,917 | 11,917 | 23 |
| A7R V 4.00 | 6 | 12,763 | 10,090 | 136 |
| A7 V 2.00 | 6 | 13,018 | 10,336 | 130 |
| A7R VI 1.02 | 6 | 12,830 | 10,160 | 130 |

The read-only parser was `tools/uxc_readonly.py` from `mingwucn/Sony_research_6700` at `55054b91319393c598246c2e8302f84c0f74eab0`. Its SHA-256 was `f73e0fe5dff88a739a752f8960d8500e11793c596c868c8fff126f6d437da220`. It checked the indexed record format and decoded UTF-8 strings. The comparison used only the four `string_<language>*.uxc` families named above. [Parser source](https://github.com/mingwucn/Sony_research_6700/blob/55054b91319393c598246c2e8302f84c0f74eab0/tools/uxc_readonly.py)

The α6700 result reproduces the project's reported count and English-to-Simplified-Chinese index match for the official firmware. Our extraction yielded `string_english.uxc`, `_f.uxc`, `_func_j.uxc`, and `_g.uxc`, with respective counts of 2,445, 3,731, 3,767, and 1,974. The α6700's reported on-camera language change remains an [external owner result](https://github.com/mingwucn/Sony_research_6700/issues/1#issuecomment-6582710086).

Comparing English resource keys across models, the A7 V shares 12,829 of the R6's 12,830 keys. Of those shared keys, 12,740 carry identical English text. The A7R V shares 12,676 R6 keys, with identical text at 12,437. This is a comparison of numeric identifiers and decoded text in the stock assets.

## Interpretation

**Inference.** The R6 package distributed in Japan and China contains an English index with the same coverage as the Japanese, Simplified Chinese, and Korean indexes. The parallel α6700 result shows that the same resource coverage also exists in a stock package for a body with an externally reported language change. The comparison measures indexed resource coverage. Translation completeness, selection on a region-restricted R6, and persistence after a restart remain unverified.

**Direct source observation.** PMCA-RE Reloaded `main` at `b26bb53621c7886f82ba9f41bc6bf507daee7e48` still returns `SenserV2Unsupported` and marks the A7 V and A7R VI reports as disputed. This review used stock firmware and a static string parser. [Authentication behavior](https://github.com/masterflai/pmca-re-reloaded/blob/b26bb53621c7886f82ba9f41bc6bf507daee7e48/crates/pmca-usb/src/senser.rs#L403-L420) · [Device table](https://github.com/masterflai/pmca-re-reloaded/blob/b26bb53621c7886f82ba9f41bc6bf507daee7e48/crates/pmca-app/src/devices.rs#L608-L617)

## Reproduction

The run used macOS 27.2.1 arm64, CPython 3.14.2 managed with uv 0.13.5, pycryptodomex 3.24.1, and PyYAML 6.0.3. Get the four packages from the release links and [prior A7R V extraction record](2026-11-05-fwtool-a7iv.md). Save regional downloads separately. Compare them with `shasum -a 256` and `cmp -s` after the downloads complete. Preserve the input files and direct `fwtool` output to separate directories.

```sh
.venv/bin/python "$fwtool_dir/fwtool.py" unpack -f A6700_CN_2.00.DAT -o A6700
```

Save the pinned `uxc_readonly.py` next to the script below and run it with the four `firmware.tar_unpacked` directories in any order. It prints file counts, index coverage, and the size of each intersection. The same parser can count cross-model matches by comparing the English dictionaries returned by `inventory`.

```python
from pathlib import Path
import sys

from uxc_readonly import parse_uxc


def inventory(root, language):
    prefix = f"string_{language}"
    files = sorted(root.rglob(f"{prefix}*.uxc"))
    entries = {}
    suffixes = set()
    for file in files:
        suffix = file.stem.removeprefix(prefix)
        assert suffix not in suffixes, file
        suffixes.add(suffix)
        for resource_id, text in parse_uxc(file.read_bytes()).texts.items():
            entries[suffix, resource_id] = text
    assert entries, (root, language)
    return len(files), entries


for directory in map(Path, sys.argv[1:]):
    banks, english = inventory(directory, "english")
    unique_ids = {resource_id for _, resource_id in english}
    print(directory, banks, len(english), len(unique_ids), sum(not s for s in english.values()))
    for language in ("japanese", "simplifiedchinese", "korean"):
        _, other = inventory(directory, language)
        print(language, len(english.keys() & other.keys()), english.keys() == other.keys())
```
