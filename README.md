![TANGFPGA](assets/logos/tangfpga.png)

# TANGFPGA

TANGFPGA is a firmware project for Sipeed Tang FPGA boards. Each product targets
a specific board and has its own firmware, menu, core compatibility and release
history.

## TANGFPGA Arcade System

**TANGFPGA Arcade System** is the arcade-focused TANGFPGA project for the
**Sipeed Tang Nano 20K with BL616**. Development covers System 16A, System 16B
and CPS1 arcade platforms. Firmware and game compatibility are under
validation. Installation requirements and validated compatibility will be
specified in the release notes for each approved Arcade System package.

## Hardware and downloads

| Product | Target board | Project status | Firmware downloads |
| --- | --- | --- | --- |
| **TANGFPGA 9K** | Sipeed Tang Nano 9K | Planned | [Releases](https://github.com/retrodojo-co/TANGFPGA/releases?q=9k-v) · look for `9k-v…` |
| **TANGFPGA Entertainment System** | Sipeed Tang Nano 20K | Planned | [Releases](https://github.com/retrodojo-co/TANGFPGA/releases?q=20k-v) · look for `20k-v…` |
| **TANGFPGA Arcade System** | Sipeed Tang Nano 20K with BL616 | r27 hardware-test prerelease | [Download r27](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r27) |
| **TANGFPGA 60K** | Sipeed Tang Console with Mega 60K SOM | Planned | [Releases](https://github.com/retrodojo-co/TANGFPGA/releases?q=60k-v) · look for `60k-v…` |

Arcade System r27 is available as a hardware-test prerelease. Other platform
firmware downloads will appear after their first approved releases.
Use the [hardware guide](docs/hardware/README.md) to identify your board and
module before selecting a package.

## FPGA cores

Arcade System development covers System 16A, System 16B and CPS1.
Core and game compatibility will be documented per approved firmware release.

## Installation

Start with the [installation guide](docs/installation/README.md). Verify the
package's SHA-256 checksum and follow the flashing and SD card instructions in
its release notes. The exact board and any required controller firmware are
specified per release.

## Release history

See the [release index](docs/releases/README.md) or browse
[all GitHub Releases](https://github.com/retrodojo-co/TANGFPGA/releases).
[Arcade System r27](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r27) is the first public Arcade firmware prerelease.
Hardware validation remains pending. See its release notes for installation
and known limitations.

## Known limitations

- Firmware packages are specific to their target board and hardware revisions.
- TANGFPGA has yet to publish a validated core, controller or display
  compatibility list.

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
