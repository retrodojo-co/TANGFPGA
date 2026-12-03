# Core compatibility

| Core | TANGFPGA 9K | TANGFPGA 20K | TANGFPGA 60K |
| --- | --- | --- | --- |
| NES / Famicom | No release | Development baseline | No release |
| Master System / Game Gear | No release | Development baseline | No release |
| Game Boy / Game Boy Colour | No release | Development baseline | No release |
| SNES | No release | Experimental baseline | No release |

Release notes will list supported regions, tested peripherals, known issues
and validation coverage for the firmware version being downloaded.

## Arcade System r32

The [r32 guide](../arcade-system/README.md) covers the separate Arcade firmware
for Nano 20K + BL616. Its CPS1 profile targets Street Fighter II' Hyper Fighting
USA 921209 from the original JTCORES MRA and associated Update_All ZIPs, using
SNES-style controllers. The exact included pc_vga image was confirmed to resolve
flashing during ROM loading and gameplay on the reported HP CRT/adapter setup.
This does not establish support for every CPS1/CPS 1.5 game or validate all
System 16 games, output modes or the rebuilt r32 application on hardware.
