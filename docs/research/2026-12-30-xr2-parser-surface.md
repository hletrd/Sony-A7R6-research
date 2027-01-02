# XR2 parser and service surface inventory (A7R VI 1.02)

Defensive static inventory only: which external-input parsers exist, where
verification sits, and how reachability ranks. No exploit development, no
fuzzing, no hardware. Builds on
`2026-12-30-bionz-xr2-security-and-kernel-diff.md` (OP-TEE, RSA-3072 update
verification, SENSER v2) in the research repo.

## Inputs

Extracted 1.02 tree under `extracted/`, string dumps `appfw-strings.txt`
(130,879 lines), `cpapp-b-strings.txt`, rootfs
`0700_part_image/dev/nflasha15.gz_unpacked_unpacked/`. BODYDATA.DAT sha256
`831fa09a…454e9`.

## USB gadget modes (Direct observation)

Kernel modules present: `g_mass_storage`/`usb_f_mass_storage`,
`usbg_stillimage` (PTP still-image class), `g_webcam`/`usb_f_uvc` (USB
streaming), `g_audio`/`usb_f_uac2`, `usbg_iap` (iAP accessory), `usbg_sen`
(service/adjustment channel, see below), `usb_extcmd`, dual controllers
(dwc3+dwc2 per DTB record), `usb_insmod.sh` loads event/scd/ups/otgcore/
gadgetcore/portMonitor/`usbg_sen`/`usb_extcmd` at boot. Host-side modules
also ship (usb-storage, usbnet, cdc-ether/ncm, asix/ax88179 NICs, ipheth +
`usbmuxd`/`libusbmuxd` for iPhone tethering).

appFw mode strings: mass-storage sequences
(`sequence_prepare/post_mass_storage`, unmount-media requests), PC Remote
(`setting_pc_remote_func_t`), USB streaming, smartphone control. PTP is the
dominant control plane: 1,239 PTP-matching strings in appFw, a dedicated
`libptp.so`, `remote_presenter` property conversion layer, and operation
sequences including contents list/data/compressed-data, delete content,
playback control, FTP job list control, monitoring/stream settings,
firmware-update info, lens information, license info. **Inference:** vendor
PTP extensions (Sony SDIO-style property/operation set) carry essentially
full camera control; the parser + property-conversion layer in appFw/libptp
is the largest USB-reachable native-code surface. No MTP-specific strings
separated from PTP in this pass (Unverified whether MTP is distinct).

## SD-card file parsers (Direct observation)

- `SONY/SETTING/<model>/CAMSET/%s.DAT`, `CAMPR%02d%c.DAT`,
  `FTPSET/%s.DAT` path formats in appFw; FTPSET field validation strings
  (`Invalid FtpSettingInfo.*` for ~12 fields) show range checking on import.
  CAMSET container/checksum analysis is in `camset-diff-protocol.md`;
  checksums are integrity, not authentication (Inference from sibling-body
  format: no signature).
- Firmware update: `sequence_updater`, lens-update selection
  (`SELECT_LENS_UPDATE`), update-check states; verification per security
  record: RSA-3072 (`verify_key.pem`, `libupdatersec.so`
  `verifyFirmwareSignature_setfirm`, OP-TEE TA RSA-PSS-SHA256). Strongest
  verification of any surface here.
- Image playback: JPEG/HEIF handling in appFw + CP pipeline (830
  jpeg/heif/exif strings); EXIF parsing for playback/review. Codec libraries
  under `codec/`. No third-party image library names isolated in this pass
  (Unverified which decoder parses untrusted files vs hardware decode).

## Wireless services (Direct observation)

`wpa_supplicant`/`wpa_cli`, `dhcpcd` and `dhcpd` (AP mode), QCA2066
Wi-Fi/BT package per security record, `bt_stack.conf`, `startBTCore.sh`,
`libbluetoothdefault_qca.so`, wake-on-BLE binary in secure partition.
FTP client (`libInfraFtpClient.so`, root-cert status handling), libcurl,
nghttp2, dbus. Notably **`sbin/sshd` ships**, with `ssh-keygen`,
`create_host_key.sh`, `libInfraSSHManager.so`, `ssh_session_monitoring`,
`ssh_account_lock_recorder` — an SSH service with account-lockout and
session-monitoring wrappers (Inference: service/remote-support feature,
gated by settings not visible statically; whether it ever listens on a
user network is Unverified). `tcpdump` and `iperf` also ship (diagnostics).

## Service channel (Direct observation + repo record)

`usbg_sen` module + `000_main/adjust/senser.cpp` in appFw strings; SENSER
v2 RSA-4096 challenge-response, reply type 9, no v1 fallback (repo record,
static). XR-era comparison: A7 IV service mode gave root/self-signed
updates via USB traversal (Buchanan); XR2 strings/structure suggest that
class is closed by SENSER v2 + signed updates + OP-TEE, but the adjustment
channel still exists as a parser surface behind the challenge.

## Hardening (Direct observation)

appFw.so and libptp.so: PIE (DYN), NX stack (GNU_STACK RW), RELRO present,
stack canary (`__stack_chk`) present, BIND_NOW absent (partial RELRO,
Inference). One fortify `_chk` string match in appFw dump — fortify
coverage Unverified. Kernel 5.15.179 (EOL branch; patch level beyond
version string Unverified), no IOMMU claim carried from XR era is
**not** re-verified here.

## Reachability ranking (Inference)

1. **Wi-Fi/BLE + smartphone/tether control** — network-reachable without
   physical access; wpa_supplicant, DHCP, BT stack, remote-control
   protocol, FTP client. Largest unauthenticated-adjacent surface.
2. **USB PTP vendor extensions** — physical access, full control plane,
   biggest native parser; property conversion layer is the audit target.
3. **SD-card settings import (CAMSET/CAMPR/FTPSET)** — physical/card
   access, checksum-only integrity, field validation present for FTPSET.
4. **Image playback parsers (JPEG/HEIF/EXIF)** — card/USB-delivered files;
   decoder provenance Unverified.
5. **Mass storage / UVC / UAC gadget** — kernel gadget code, narrower
   parsers.
6. **Firmware/lens update** — RSA-3072 + TEE verification; strongest.
7. **SENSER adjustment channel** — behind RSA-4096 challenge; parser
   reachable only post-authentication (Inference).
8. **sshd** — present with lockout/monitoring; listen conditions
   Unverified, rank rises sharply if it binds on user networks.

## Limitations / next checks

Strings/modules only; no disassembly of libptp property handlers, no
sshd config recovery (no config found in rootfs etc/), no decoder
provenance, MTP-vs-PTP separation unresolved. Next: sshd enablement
conditions, libptp handler table inventory, CAMSET import validation
depth vs FTPSET.
