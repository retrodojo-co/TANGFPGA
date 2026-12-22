# TangFPGA Flasher 0.3.4 — boot-log identity fix

Fixes guided installation stopping at step 3 when a normal firmware boot adds
a valid trace record between USB reconnects. Only valid append-only FirmwareBoot
records are accepted; board identity, protected settings, full backups and
readback verification remain mandatory. The current trace is preserved.

Native Mac and Windows installers are built from the same commit. Packaging
checks execute the helper from each app/installer and require the
`boot-record-append-only-v1` policy. The Mac DMG includes the branded
Applications drag-to-install layout. Windows retains background-tool console
suppression. Automated validation does not claim physical Windows flashing.

# TangFPGA Flasher 0.3.3 — JTAG detection hotfix

Correction 2 removes `--external-flash` as well as `-f` from the FPGA identity
probe: either flag selects WR_FLASH and makes `--detect` return only the flash
chip. The corrected command was verified read-only against the connected Nano
20K: Gowin GW2A(R)-18(C), ID 0x81b. The test programmer now models both flags'
mode-switching behaviour. No hardware flash writes were made during diagnosis.

Step 2 now identifies the FPGA with `--detect`, then checks the external flash
with `--detect -f`. openFPGALoader 1.2.0 switches the latter command to flash-only
output, so requiring a GW2A(R)-18 model in that output rejected the correctly
detected Winbond W25Q64. Both identity checks remain mandatory before the full
FPGA backup and boot-image write. Existing `primary_verified` installations can
resume at step 2. Sixty Python tests pass, including realistic separate outputs,
wrong-FPGA/wrong-flash rejection and incomplete/corrupt backups. The Mac helper
is rebuilt and checked in an ad-hoc-signed copy of the installed 0.3.3 app.
Physical programming with the corrected helper remains pending.

# TangFPGA Flasher 0.3.3 — automatic system flashing candidate

A single Flash selected system action chooses a validated quick update or the
existing complete installation sequence. The operation selector is removed.
Board confirmation, complete backups, protected regions, FPGA identity checks
and explicit reconnect steps remain. Transport and verification failures stop
without falling back to a full installation.

The production frontend build, 14 frontend tests and 56 Python tests pass.
Both native Mac and Windows builds and packaged-helper capability checks pass
in [run 47579076853](https://github.com/retrodojo-co/TANGFPGA/actions/runs/47579076853).
The actual Entertainment System OLED r1 and Arcade r32 packages also pass
software models for blank-board setup, quick updates and switching in both
directions. See [validation report](automatic-system-switch-validation.json).
Physical board testing remains pending. These are candidates, not a published
0.3.3 release.

# TangFPGA Flasher 0.3.2 — release candidate

Arcade updates use on-device firmware/recovery compatibility rather than a
per-computer application whitelist/history. Mac and Windows builds verify this
policy in the packaged native helper. Backup, firmware integrity, recovery
image/protocol checks and protected-region preservation remain mandatory.
Console update rules and the Windows no-console-window fix are unchanged.

Targets: macOS Apple Silicon DMG and Windows x64 NSIS installer. CI checks
software and installer payloads. Physical flashing and installer UI tests must
be reported separately.

---

# TangFPGA Flasher 0.3.1 — Windows console windows

Fixes the terminal that briefly appears during background USB polling (every
six seconds), release selection and programming. All background native tools
use Windows CREATE_NO_WINDOW, including the Python helper's FPGA programmer.
Captured diagnostics, progress reporting and failure status remain available.
The helper retains its console subsystem so its stdout protocol still works.

Adds a native Windows test that launches a child process, checks that
GetConsoleWindow returns no console, and verifies stdout, stderr and a nonzero
exit code. Python tests cover the nested programmer launch and failure handling.
Native builds and Windows verification are pending for this patch. Firmware
write ranges, backup checks and the three-step installation flow are unchanged.

# TangFPGA Flasher 0.3.0 — first installation and conversion

Adds an explicit three-step Nano 20K first-install/switch-system flow, full
controller and FPGA backups, pinned vendor primary programmer, verified FPGA
boot programming and final controller/system installation. Supports an empty
user-flash board, console → Arcade, and Arcade → console. Existing update-only
mode stays conservative and is the default.

Local checks: production frontend build, nine frontend tests, 24 Rust desktop
tests, and 46 Python tests pass. Synthetic two-chip tests cover blank → console,
blank → Arcade → console → Arcade, protected regions, exact write bounds,
confirmation gates, wrong devices, partial backups, mismatched controller
serials and corrupted readback. The browser completes all three stages without
hardware access. Native Mac and Windows builds both pass in [run 45436585725](https://github.com/retrodojo-co/TANGFPGA/actions/runs/45436585725). Both installer SHA-256 checksums match. The Mac package passes signature, version/minimum-OS and bundled helper/programmer hash checks; its frozen helper validates both actual console and local Arcade first-install profiles without accessing hardware. Windows packaging verifies x64 executable architecture, hashes and standalone programmer startup without the MSYS2 build tools in PATH.

Version 0.3.0 release packages and checksums are in `artifacts/release/v0.3.0/`.

Hardware boot/first-install/conversion tests and Windows install/uninstall tests
remain pending. This release is a prerelease candidate; Mac is ad-hoc signed and
not notarized, Windows is unsigned. See [first-installation instructions](first-installation.md).

# TangFPGA Flasher 0.2.0 — Arcade support

Adds automatic `TANGFPGA_ARCADE_V1` package detection and application-only updates
for an existing Tang Nano 20K + BL616 Arcade installation. Protocol-28 recovery
cache validation is required; no blank-board bootstrap or console-to-Arcade
conversion is performed. SD-card files must be installed separately.

Validation: eight frontend tests, 24 local Rust desktop tests, 38 Python tests
and the production frontend build pass. Local r16 folder/manifest and private r17 folder/ZIP selection
and write plans match their respective reference updaters exactly, using synthetic
flash captures with the real reference images. No private ROM data or captures
are included in source or installer distributions. Physical flashing remains
untested. Both native build/test/package paths pass in
[run 45400672411](https://github.com/retrodojo-co/TANGFPGA/actions/runs/45400672411).
The downloaded Mac DMG passes signature, integrity, version and helper-hash checks.
Its frozen helper successfully selects the local r17 ZIP and produces the exact
expected application-only offline plan without hardware access. Windows
app/helper x64 architecture and helper checksum checks pass on the native runner.

Installers, source, usage notes and SHA-256 checksums are in
`artifacts/release/v0.2.0/`. See [Arcade preview](arcade-preview.jpg).

# TangFPGA Flasher 0.1.1 branding update

Uses the supplied white/red TangFPGA wordmark with RGB stripes, a black/red
interface, and matching desktop icons. Firmware update behavior is unchanged.
Both Mac Apple Silicon and Windows x64 installers passed the native build,
test and packaging workflow: [run 45307154228](https://github.com/retrodojo-co/TANGFPGA/actions/runs/45307154228).
The Mac ad-hoc signature, DMG integrity, version and bundled helper checksum
were also verified locally. Hardware testing remains pending.

Version 0.1.1 packages and checksums are in `artifacts/release/v0.1.1/`.

# TangFPGA Flasher 0.1.0 release status

Prepared 24 November 2026. Public release remains unpublished.

| Platform | State |
| --- | --- |
| Mac Apple Silicon | `.app` and `.dmg` built locally. Ad-hoc signature, disk-image integrity, app identifier/version and bundled helper SHA-256 verified. Not notarized. |
| Windows x64 | Native NSIS installer built on Windows 2022. Windows x64 app/helper PE architecture and helper SHA-256 checks passed. Installer UI and hardware testing remain pending. |
| Intel Mac / Windows ARM64 | Not included in this version. |

Local validation: TypeScript/Vite production build, seven frontend simulation
tests, 24 Rust desktop tests, 31 Python helper tests and the frozen Mac helper
self-check passed. The browser preview completed a simulated install at the
440 × 820 desktop window size; see [preview](preview.jpg).

No physical flashing has been performed for this fork. Windows install/uninstall
and USB/driver behavior require testing on a Windows machine. Firmware support
remains the inherited 20K BL616/NBCRXZ01 layout with all four console cores.
9K, 60K and alternate Arcade layouts are not added by this branding change.

Both native jobs passed in [GitHub Actions run 45304547725](https://github.com/retrodojo-co/TANGFPGA/actions/runs/45304547725).

Generated installers and checksums are staged in ignored `artifacts/release/`.
A Windows source/build kit is not a prebuilt Windows installer.

The workflow uses native macOS 15 ARM64 and Windows 2022 x64 runners, per
[GitHub's runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).
