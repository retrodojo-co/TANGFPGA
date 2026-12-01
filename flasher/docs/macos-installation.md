# Mac drag-to-install disk image

Open the DMG, drag TangFPGA Flasher into the Applications shortcut, then open
TangFPGA Flasher from Applications. Eject the mounted image after copying.

The image saves its icon view, fixed app/Applications positions, installation
background and arrow in `.DS_Store`. The Applications shortcut is a native
Finder alias. Background aliases use canonical paths so they still resolve
after the temporary build volume is detached. No Finder or AppleScript session
is needed during packaging.

To repackage an existing signed app on macOS:

```sh
python -m pip install -r scripts/requirements-macos-dmg.txt
python scripts/package_macos_dmg.py --app "/path/TangFPGA Flasher.app" --output "/path/TangFPGA-Flasher-mac-arm64.dmg"
```

The release workflow applies this layout after the normal Tauri build. The app
bundle remains intact. The background PNG is checked in; regenerating its
code-defined artwork requires Pillow 11.3.0 and `render_dmg_background.py` on Mac.

The 0.3.1 Mac download was refreshed with this layout as packaging revision 2.
The application executable is the same one from the successful native build at
`731dc7094b50efda579e3a0ee1a6a0e202e17b47`. Windows 0.3.1 is unaffected.

![Verified Finder installation layout](mac-install-preview.png)
