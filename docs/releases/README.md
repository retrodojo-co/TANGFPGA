# Release history

## Arcade System RV2

[Download RV2](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-rv2)
for Tang Nano 20K + BL616. Includes paired runtime HDMI/direct video, the BL616
startup fix and corrected CPS1 HDMI image. The 480p picture was user-confirmed;
other runtime modes and switching remain under hardware validation.
See the [RV2 release notes](arcade-rv2.md) for INI settings, MRA/ZIP locations,
4:3 capture, source, checksums and rollback. No flasher or ROMs are bundled.

## Arcade System r32

[Download r32](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r32)
for Tang Nano 20K + BL616. Firmware and SD revision labels are aligned to r32.
Includes the user-confirmed CPS1 pc_vga clock-forwarding fix, loading-layout and
rendering corrections, initial core-check progress, source and checksums.
The exact working VGA bitstream is retained. The rebuilt firmware and other
output/game combinations still require physical testing; this is a prerelease.

See the [Arcade System installation and INI guide](../arcade-system/README.md).
No ROMs or flasher application are included in the firmware package.

## Earlier Arcade release

[r27](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r27) introduced
CPS1 HDMI 720p in the first public Arcade hardware-test prerelease. Its older VGA
image has known sync/clock-forwarding issues addressed in the r32 VGA image.

| Product | Release tags |
| --- | --- |
| TANGFPGA 9K | [`9k-vX.Y.Z`](https://github.com/retrodojo-co/TANGFPGA/releases?q=9k-v) |
| TANGFPGA Arcade System | [`arcade-rv2`](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-rv2) · [`arcade-r32`](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r32) · [earlier r27](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r27) |
| TANGFPGA 60K | [`60k-vX.Y.Z`](https://github.com/retrodojo-co/TANGFPGA/releases?q=60k-v) |

Each release identifies its board, tested scope, known issues, installation and
recovery steps, firmware ZIP, source and checksum files.
