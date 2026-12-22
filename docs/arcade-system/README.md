# TANGFPGA Arcade System — RV2 installation and INI guide

Runtime-video prerelease for **Sipeed Tang Nano 20K + BL616**, using SNES-style
controllers. Firmware and package revision: **RV2**. Includes System16A,
System16B and the fixed **Street Fighter II': Hyper Fighting USA 921209 CPS1**
profile. The flasher, game ROMs and MRA files are supplied separately.

## Changes

- Fixes RV1's startup crash that left “Checking SD card” visible. The runtime
  transport is initialized in the linked firmware instead of depending on
  discarded BL616 C++ startup constructors.
- Includes the exact corrected CPS1 HDMI image tested by the user. Its
  framebuffer address adder uses logic instead of the previous DSP path,
  removing the reported horizontal repetition on the tested 480p setup.
- Implements runtime selection between HDMI 480p/720p, or between direct
  RGB/SCART and VGA, using **two images per arcade core**. Four-mode unified
  prototypes exceeded resource limits or missed timing.
- Retains original JTCores MRA and associated Update_All ZIP loading.
- Defaults to **HDMI 480p60, intended 4:3**, with `save_boot_core=off`.

If you already installed the local RV2 firmware and the corrected HDMI test
core, their bytes are unchanged in this public package. No new firmware flash
is needed for those exact local builds.

## Install or update

1. Download `TangFPGA-Arcade-System-RV2.zip` and its `.sha256` file. Verify the
   checksum and keep a copy of your working firmware/SD card.
2. For an existing compatible Arcade installation, use the separately supplied
   **[TangFPGA Flasher 0.3.4](https://github.com/retrodojo-co/TANGFPGA/releases/tag/flasher-v0.3.4) or later**, select this complete ZIP and follow its
   UPDATE-mode and backup instructions. The existing-system update writes only
   the BL616 application. Keep the backup.
3. Guided first-installation/conversion requires Flasher **0.3.4 or later**
   because earlier guided installers can reject a normal boot-log append
   between USB steps. Download the flasher separately from the link above;
   it is not bundled with the Arcade System.
4. With board power off, merge the **contents of `SD-card/`** into the card root.
   Keep your existing game files and controller settings. Review the supplied
   INI before replacing your own; the example selects CPS1 Hyper Fighting.
5. Put the original USA 921209 JTCores MRA and all ZIPs named by it directly in
   `/cps1`. Keep ZIPs compressed. No conversion or `_p256` replacement is needed.
   System16 MRAs and associated ZIPs go directly in `/system16`.
6. Eject the card and cold boot normally, with UPDATE released. The loading
   banner should show **RV2**.

`Compatibility/` contains recovery reference images, including the previous
runtime HDMI image so existing local RV1/RV2 caches remain recognizable. Do not
copy this folder to the card. The video-specific folders under `SD-card/cps1`
and `SD-card/system16` retain r32 fixed images for legacy fallback. Normal
runtime loading uses the six files in `SD-card/cores`.

## tangfpga.ini

Keep your game/controller sections. Select video using the following settings:

| Output | `[video]` settings | Runtime image |
|---|---|---|
| HDMI 480p, default | `output=hdmi`, `hdmi_mode=480p60` | `cores/<family>.bin` |
| HDMI 720p | `output=hdmi`, `hdmi_mode=720p60` | `cores/<family>.bin` |
| RGB/SCART, about 15 kHz | `output=direct_video`, `direct_video=tv_rgb` | `cores/<family>-direct.bin` |
| VGA, about 31 kHz | `output=direct_video`, `direct_video=pc_vga` | `cores/<family>-direct.bin` |

`<family>` is `cps1`, `system16a` or `system16b`. Only use the 15-kHz option
with a suitable display. The accepted VGA spelling is `pc_vga`.
`hdmi_mode` is ignored for direct output. Presets are included for all four modes.

Example for Hyper Fighting:

```ini
[console]
system=cps1
save_boot_core=off
[cps1]
mra=Street Fighter II' Hyper Fighting (USA 921209).mra
verify_roms=on
[video]
output=hdmi
hdmi_mode=480p60
aspect_ratio=4:3
video_info=off
```

For System16, use `[console] system=system16` with your existing `[system16]`
section, `core=auto` (or `system16a`/`system16b`) and `mra=<exact filename>`.
The MRA and ROM profile must be compatible with the included core; this is not
a claim of support for every CPS1, CPS1.5 or System16 game.

### Runtime menu

Hold **Select + L + R** for one second, choose with Up/Down and press A to
preview. Press A again to keep the picture or B to revert. An unconfirmed
preview automatically rolls back after 15 seconds. Changes are session-only;
the INI selects the next boot's mode.

The HDMI image offers 480p/720p. The direct image offers RGB/VGA. Changing
between HDMI and direct output requires an INI change and cold boot. The menu
never reprograms the FPGA or reloads ROMs to cross between image groups.
Runtime switching and game-state retention still need physical validation.

### 4:3 capture

480p is **640 × 480**, already 4:3. A capture device may stretch it to a 16:9
frame. For a 1280 × 720 OBS canvas, use a 960 × 720 source positioned at
X=160, Y=0; for 1920 × 1080, use 1440 × 1080 at X=240, Y=0.
720p carries a centered 960 × 720 viewport with 160-pixel sidebars inside its
1280 × 720 signal. Intended game proportions are fixed to 4:3; the legacy
aspect field remains parseable but cannot select stretch or 16:9 in runtime cores.

## Scope and validation

**User-confirmed:** RV2 starts the game after the constructor fix; the exact
included CPS1 HDMI core removes the horizontal repetition on the reported
480p capture setup. Correct 4:3 appearance was confirmed after adjusting OBS.

**Still awaiting physical validation:** the revised core's 720p output,
runtime mode switching/rollback and state retention, direct RGB/VGA images,
adapter audio, and System16A/B runtime images. The working r32 fixed VGA result
does not establish that the new runtime direct-video images are validated.

All six selected runtime images have recorded zero internal setup/hold
violations and matching storage/HDMI pin checks. The CPS1 HDMI image achieves
48.210 MHz against 48 MHz main and 74.251 MHz against 74.25 MHz pixel constraints;
its pixel margin is very narrow. These internal checks do not validate external
SDRAM electrical timing or every physical setup.

Included evidence covers the prior 34 component regressions, RV2 protocol and
boot tests, initialized callback addresses in the linked ELF, a full HDMI RGB
path regression with over three million samples, and cycle-equivalent logic/DSP
address generation. Reports identify simulation, routing and manual results.

Compressed permanent core storage is not implemented. The cores load from SD
through the existing staging path; measured compression of all six variants
exceeds the proposed protected flash-bank capacity.

## Rollback, source and licences

Restore the complete working r32 SD copy and install the original
[Arcade r32 firmware package](https://github.com/retrodojo-co/TANGFPGA/releases/tag/arcade-r32)
through the flasher. Keep `save_boot_core=off` during runtime-video testing.

`Source.zip` includes firmware, framework development source and each selected
FPGA image's exact staged inputs. Use the per-image snapshots for reproducible
build inputs: the preserved HDMI milestones predate the later native framework.
`snapshots/cps1-hdmi-logic-address` corresponds to the corrected selected HDMI
core; `snapshots/cps1-stopped-reset` corresponds to its compatibility reference.
A rebuild can change placement and must pass timing/pin checks again.

Existing source copyright and licence notices are retained under `Licenses/`
and in the source. Vendor simulation libraries are not redistributed. No game
ROMs, MRA files, personal recordings, board backups or flasher code are included.

Previous package: [r32 installation guide](r32.md).
