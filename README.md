![TANGFPGA](assets/logos/tangfpga.png)

# TANGFPGA

TANGFPGA is a firmware project for Sipeed Tang FPGA boards. Each product targets
a specific board and has its own firmware, menu, core compatibility and release
history.

## TANGFPGA Arcade System

**TANGFPGA Arcade System r32** targets the **Sipeed Tang Nano 20K + BL616**.
The firmware and SD package now share revision r32. The exact included CPS1
VGA image was confirmed to resolve flashing during ROM loading and gameplay
on the tested setup. Core-check progress is visible during the initial read.

See the **[Arcade System installation and INI guide](docs/arcade-system/README.md)**
for firmware/SD installation, 480p/720p/15 kHz/VGA settings, source and validation
scope. This is a prerelease; the VGA result does not validate every output,
system or game. The flasher and ROMs are not included in the firmware package.

## Hardware and downloads

| Product | Target board | Project status | Firmware downloads |
| --- | --- | --- | --- |
| **TANGFPGA 9K** | Sipeed Tang Nano 9K | Planned | [Releases](https://github.com/retrodojo-co/TANGFPGA/releases?q=9k-v) · look for `9k-v…` |
| **TANGFPGA Entertainment System** | Sipeed Tang Nano 20K | Planned | [Releases](https://github.com/retrodojo-co/TANGFPGA/releases?q=20k-v) · look for `20k-v…` |
| **TANGFPGA Arcade System** | Sipeed Tang Nano 20K with BL616 | r32 prerelease; CPS1 VGA flashing fix confirmed | [Download r32](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r32) |
| **TANGFPGA 60K** | Sipeed Tang Console with Mega 60K SOM | Planned | [Releases](https://github.com/retrodojo-co/TANGFPGA/releases?q=60k-v) · look for `60k-v…` |

Arcade System r32 is available as a public prerelease. Other platform
firmware downloads will appear after their first approved releases.
Use the [hardware guide](docs/hardware/README.md) to identify your board and
module before selecting a package.

## FPGA cores

Arcade System development covers System 16A, System 16B and CPS1.
The included CPS1 profile targets Hyper Fighting USA 921209 with SNES-style
controllers. See [Arcade System compatibility and validation](docs/arcade-system/README.md#scope-and-validation)
for the limits of the current release.

## Installation

Start with the [installation guide](docs/installation/README.md). Verify the
package's SHA-256 checksum and follow the flashing and SD card instructions in
its release notes. The exact board and any required controller firmware are
specified per release.

## Release history

See the [release index](docs/releases/README.md) or browse
[all GitHub Releases](https://github.com/retrodojo-co/TANGFPGA/releases).
[Arcade System r32](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r32)
aligns firmware/SD revisions and includes the confirmed CPS1 VGA clock-forwarding
fix. [r27](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r27) remains
available as the earlier public prerelease. See release notes for tested scope.

## Known limitations

- Firmware packages are specific to their target board and hardware revisions.
- Hardware confirmation is limited to the combinations stated in each release;
  r32 records the CPS1 pc_vga flashing fix on the reported setup.

## Roadmap

- Validate the Arcade System firmware, menu and cores on Nano 20K hardware
  and document installation and recovery.
- Bring up independent boot and menu implementations for 9K and 60K.
- Publish per-board firmware packages and expand the compatibility matrices as
  validation is completed.

See [licensing](LICENSE) for the scope of this documentation repository.

## TangFPGA Flasher

TangFPGA Flasher is the desktop app for firmware installation and updates on
Sipeed Tang Nano 20K. The latest published version is **0.3.2**, available as a
**prerelease** for **macOS Apple Silicon** and **Windows x64**.

Version 0.3.2 checks an existing Arcade installation's firmware and recovery
layout on the board, enabling compatible updates across Mac and Windows.
It retains full flash backups, package validation and application-only Arcade
updates. Physical hardware testing remains pending. The Mac app is ad-hoc
signed and not notarized, and the Windows installer is unsigned.

Download the installers and SHA-256 checksums from the
[Flasher 0.3.2 release](https://github.com/retrodojo-co/TANGFPGA/releases/tag/flasher-v0.3.2).
Follow its release notes for installation and update requirements. Nano 9K
and Console 60K require separate Flasher support.
