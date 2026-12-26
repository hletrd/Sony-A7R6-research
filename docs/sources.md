# External sources

These research candidates were collected on 2026-11-05. Their target cameras and features do not establish A7R VI compatibility. Each repository is managed as a Git submodule in the local source collection. Public research records identify the reviewed commit and its applicability.

| Repository | Research use |
| --- | --- |
| [ma1co/Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE) | Sony camera communication and PMCA implementations |
| [masterflai/pmca-re-reloaded](https://github.com/masterflai/pmca-re-reloaded) | PMCA tooling reimplementation |
| [voxivoid/recipe-lab-sony-pmca](https://github.com/voxivoid/recipe-lab-sony-pmca) | PMCA application source |
| [Hearts-Ace/sony-a7r5-custom-firmware](https://github.com/Hearts-Ace/sony-a7r5-custom-firmware) | A7R V modification research |
| [Erlla/sony-a7m4-custom-firmware](https://github.com/Erlla/sony-a7m4-custom-firmware) | A7 IV modification research |
| [YuuLuo/a7c2-camera-tools](https://github.com/YuuLuo/a7c2-camera-tools) | A7C II tooling |
| [DavidBuchanan314/ILCE-7M4-RE](https://github.com/DavidBuchanan314/ILCE-7M4-RE) | A7 IV hardware and firmware analysis |
| [QAQLeonard/a7c2-fl23-research](https://github.com/QAQLeonard/a7c2-fl23-research) | A7C II FL2/FL3 research |
| [q19032/Sony-firmware-unpacker](https://github.com/q19032/Sony-firmware-unpacker) | Sony firmware extraction implementation |
| [DavidBuchanan314/Sony-ILCE-7M4-Linux](https://github.com/DavidBuchanan314/Sony-ILCE-7M4-Linux) | A7 IV Linux source |
| [DavidBuchanan314/fwtool.py, a7iv](https://github.com/DavidBuchanan314/fwtool.py/tree/a7iv) | Firmware extraction tool used in validation |
| [EnglandLobster/sony-lut-camera](https://github.com/EnglandLobster/sony-lut-camera) | LUT processing in older Android/PMCA environments |

The source collection was refreshed on 2026-11-25. See the [A7R VI 1.02 follow-up](research/2026-11-25-r6-firmware-1.02.md), [fwtool experiment](research/2026-11-05-fwtool-a7iv.md), and [LUT applicability review](research/2026-11-05-sony-lut-camera.md) for the specific revisions and behavior checked.

## Public evidence reviewed on December 26

| Source | Coverage |
| --- | --- |
| [Arcane Lantern A7R V kit](https://github.com/ArcaneLantern/a7rv-open-gate-test) and [unified catalogue](https://github.com/ArcaneLantern/arcane-lantern-patch-kit) | R5 hardware reports and emulator records. The reviewed catalogues have no R6 profile. |
| [ArakiW A7R V source](https://github.com/ArakiW/sony-a7r5-custom-firmware) | R5 computational stills and monitoring features, with author-reported camera results. |
| [Yangzhihong23 A7R VI notes](https://github.com/Yangzhihong23/a7rvi-firmware-notes) | Independent static and emulator evidence about R6 1.02 lens, burst, AF, and storage behavior. |
| [Camset](https://github.com/camset-dev/camset) | Model- and firmware-specific settings coverage, with proofs for selected R5 settings. |
| [CineD camera database](https://www.cined.com/camera-database/) and [Atomos camera compatibility](https://www.atomos.com/compatible-cameras/) | Measured video timings and recorder-side RAW modes for both bodies. |

The [December 26 comparison](research/2026-12-26-a7rv-a7rvi-comparison.md) identifies pinned revisions, firmware versions, and outstanding checks.
