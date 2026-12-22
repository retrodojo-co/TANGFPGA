"""Check Windows packaging outputs without accessing a board or flashing it."""
import hashlib
import json
from pathlib import Path
import struct
import shutil
import subprocess
import tempfile
from verify_packaged_helper import verify

ROOT = Path(__file__).resolve().parents[1]


def require_x64_pe(path):
    data = path.read_bytes()
    assert data[:2] == b'MZ', f'Not a Windows executable: {path}'
    pe = struct.unpack_from('<I', data, 0x3C)[0]
    assert data[pe:pe + 4] == b'PE\0\0', f'Invalid PE header: {path}'
    assert struct.unpack_from('<H', data, pe + 4)[0] == 0x8664, f'Not x64: {path}'


def main():
    resources = ROOT / 'src-tauri/resources/bl616'
    helper = resources / 'nanoblast-bl616/nanoblast-bl616.exe'
    require_x64_pe(helper)
    programmer = ROOT / 'src-tauri/resources/programmer/openFPGALoader.exe'
    require_x64_pe(programmer)
    assert hashlib.sha256(programmer.read_bytes()).hexdigest() == programmer.with_name('sha256.txt').read_text().strip()
    assert programmer.with_name('openFPGALoader-source.tar.gz').is_file()
    digest = hashlib.sha256(helper.read_bytes()).hexdigest()
    assert digest == (resources / 'sha256.txt').read_text().strip(), 'Helper hash mismatch'
    assert (resources / 'dependencies.json').is_file(), 'Missing helper dependency inventory'
    assert any((resources / 'licenses').rglob('*')), 'Missing helper licenses'
    output = ROOT / 'src-tauri/target/x86_64-pc-windows-msvc/release'
    require_x64_pe(output / 'tangfpga-flasher.exe')
    installers = list((output / 'bundle/nsis').glob('*-setup.exe'))
    assert len(installers) == 1, f'Expected one NSIS installer, found {len(installers)}'
    # The NSIS launcher can be x86 even when its app payload is x64.
    assert installers[0].read_bytes()[:2] == b'MZ', 'Invalid NSIS launcher'
    installer = installers[0]
    # Inspect the installer we will distribute, rather than only its staging tree.
    sevenzip = shutil.which('7z') or str(Path('C:/Program Files/7-Zip/7z.exe'))
    with tempfile.TemporaryDirectory(prefix='flasher-installer-') as folder:
        subprocess.run([sevenzip, 'x', '-y', '-o'+folder, str(installer)], check=True, capture_output=True)
        helpers = list(Path(folder).rglob('nanoblast-bl616.exe'))
        assert len(helpers) == 1, 'Expected one BL616 helper in the installer'
        validation = verify(helpers[0], resources/'helper-validation.json')
        report = ROOT/'artifacts/packaged-helper-validation.json'
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps(validation, indent=2)+'\n')
    checksum = hashlib.sha256(installer.read_bytes()).hexdigest()
    installer.with_suffix('.exe.sha256').write_text(f'{checksum}  {installer.name}\n')
    (installer.parent / 'validation.json').write_text(json.dumps({
        'installer': installer.name,
        'sha256': checksum,
        'app_and_helper_windows_x64': True,
        'helper_hash_verified': True,
        'installer_payload_verified': True,
        'fpga_programmer_x64_and_hash_verified': True,
        'signed': False,
        'hardware_tested': False,
        'installer_ui_tested': False,
    }, indent=2) + '\n')
    print(f'Windows installer packaged: {installer}')
    print('Installation, uninstall and physical flashing still require Windows testing.')


if __name__ == '__main__':
    main()
