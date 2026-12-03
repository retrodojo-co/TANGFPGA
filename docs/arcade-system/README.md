# TANGFPGA Arcade System

**Current public release: [r32](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r32)**
for Tang Nano 20K + BL616. Firmware and SD package revision numbers match.

- [Firmware + SD ZIP](https://github.com/retrodojo-co/TANGFPGA/releases/download/arcade-r32/TangFPGA-Arcade-System-r32.zip)
- [ZIP SHA-256](https://github.com/retrodojo-co/TANGFPGA/releases/download/arcade-r32/TangFPGA-Arcade-System-r32.zip.sha256)
- [Separate Flasher 0.3.2 installers](https://github.com/retrodojo-co/TANGFPGA/releases/tag/flasher-v0.3.2)

Ready-to-copy INI files: [HDMI 480p](presets/hdmi/tangfpga.ini),
[HDMI 720p](presets/720p/tangfpga.ini), [15 kHz RGB/SCART](presets/direct15/tangfpga.ini),
[31 kHz VGA](presets/direct31/tangfpga.ini). The release ZIP defaults to HDMI 720p.

For **Sipeed Tang Nano 20K + BL616**, using SNES-style controllers.
Firmware and SD release revisions are now both **r32**. No flasher application
or game ROMs are included. Original JTCORES MRA/Update_All ZIP loading remains.

## Changes

- CPS1 pc_vga: matched HDMI clock/data serialization resolves the flashing
  reported during Loading ROM and gameplay on the tested HP CRT/adapter setup.
  The included VGA bitstream is byte-for-byte the user-confirmed r32 image.
- Includes the loading-layout, complete-logo, floor and background rendering fixes.
- Firmware shows Checking core file progress during the initial full-file read,
  then Staging core image progress when required. Validation still takes time.
- Application banners and combined package/INI labels now say r32.
- VGA audio is enabled; the unsuccessful r30 audio-disabled diagnostic is not
  the selected SD image.

## Install or update

1. Download this complete ZIP and its .zip.sha256 file. Verify the SHA-256.
2. Use **TangFPGA Flasher 0.3.2 or later** with Arcade System support. Select this
   ZIP and follow the app's board connection, UPDATE-mode and backup instructions.
   Keep the backups. The Arcade updater writes the BL616 application only.
   The flasher itself is downloaded separately; it is not included here.
3. With board power off, back up your card and copy the CONTENTS of SD-card/
   onto its root. Existing game files are not supplied by this package.
4. Put your original USA 921209 JTCORES Hyper Fighting MRA and associated
   Update_All ZIPs in /cps1. No ROM conversion or replacement ZIP is needed.
5. Select a video preset below, eject the card and cold boot in normal mode.
   The CPS1 loading banner should say **TangFPGA CPS1 r32**. The supplied root
   INI defaults to **HDMI 720p60**; select direct31 for VGA.

If you already use the working r32 SD test, its pc_vga FPGA image is unchanged.
Install the included r32 firmware to align its banner; preserve your desired INI
settings or use the matching preset. The compatibility images in Compatibility/
allow recovery validation of earlier development installations; leave them in
the package for the flasher and do not copy them onto the SD card.

## tangfpga.ini settings

Copy the desired Presets/<mode>/tangfpga.ini to the SD root while powered off,
or edit the [video] section. All presets use save_boot_core=off so the selected
SD FPGA image is loaded each boot.

| Output | Preset | [video] settings |
| --- | --- | --- |
| HDMI 480p | Presets/hdmi | output=hdmi; hdmi_mode=480p60 |
| HDMI 720p (default) | Presets/720p | output=hdmi; hdmi_mode=720p60 |
| Direct RGB/SCART, about 15 kHz | Presets/direct15 | output=direct_video; direct_video=tv_rgb |
| Direct VGA, about 31 kHz | Presets/direct31 | output=direct_video; direct_video=pc_vga |

For the confirmed VGA setup:

```ini
[console]
system=cps1
save_boot_core=off
[cps1]
mra=Street Fighter II' Hyper Fighting (USA 921209).mra
verify_roms=on
[video]
output=direct_video
direct_video=pc_vga
hdmi_mode=480p60
aspect_ratio=4:3
video_info=off
```

hdmi_mode is ignored when output=direct_video. Use pc_vga, not vga_pc.
The direct VGA raster is 31.25 kHz / about 59.64 Hz, not exactly 33 kHz.
Only use the 15 kHz mode with a compatible display and connection.

## Scope and validation

This is a public **prerelease**. Hardware confirmation covers CPS1 pc_vga
flashing on the reported setup. The r32 application was rebuilt to align its
banner; physical verification of that exact firmware rebuild remains pending.
Other output/system binaries are unchanged from the previous full package;
the release does not establish support for every CPS1, CPS 1.5 or System 16 game.
The included CPS1 profile targets Hyper Fighting USA 921209 and SNES controllers.

The VGA core passes clock/data alignment with vendor OSER10/CLKDIV models,
loading coordinates/FIFO and sync regressions, storage/video pin checks and
routing with zero setup/hold violations at 48 MHz main and 32 MHz pixel clocks.
The new firmware builds and passes offline flasher-package/BFNP validation.
Prior r31 console/UART/cache progress and recovery tests remain applicable to
the unchanged progress logic. Validation reports and SHA256SUMS are included.

## Source and licences

Source.zip contains corresponding firmware/RTL inputs, prior compatibility
profile sources, build notes and regression tools. No game program data, ROM
ZIPs, personal recordings, board backups or flasher code are included.
The page-map HEX files describe address translation, not game ROM contents.
See Licenses/ and the source copyright/licence notices. The vendor simulation
library is not redistributed; supply it from a local Gowin installation.
