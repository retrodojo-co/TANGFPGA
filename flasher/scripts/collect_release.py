"""Collect actual native installers with SHA-256; never substitutes a build kit."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
version = json.loads((root / 'package.json').read_text())['version']
parser = argparse.ArgumentParser()
parser.add_argument('--target', default='')
args = parser.parse_args()
build = root / 'src-tauri/target'
if args.target:
    build /= args.target
bundle = build / 'release/bundle'
windows = 'windows' in args.target
files = list((bundle / ('nsis' if windows else 'dmg')).glob(f'*_{version}_*.exe' if windows else f'*_{version}_*.dmg'))
if len(files) != 1:
    raise SystemExit(f'Expected one native installer under {bundle}, found {len(files)}')
out = root / 'artifacts/release'
out.mkdir(parents=True, exist_ok=True)
for source in files:
    name = f'TangFPGA-Flasher-{version}-{ "windows-x64-setup.exe" if windows else "mac-arm64.dmg" }'
    dest = out / name
    shutil.copy2(source, dest)
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    (out / (name + '.sha256')).write_text(f'{digest}  {name}\n')
    print(dest)

# Keep the upstream MIT notice with every installer distribution.
shutil.copy2(root / 'LICENSE', out / 'LICENSE.txt')
shutil.copy2(root / 'README.md', out / 'BUILD-AND-USAGE.md')

# Native helper proof accompanies each installer and must match its version.
validation = json.loads((root/'artifacts/packaged-helper-validation.json').read_text())
if validation['version'] != version or not validation['packaged_helper_self_check'] or not validation['installer_payload_verified']:
    raise SystemExit('Missing or mismatched packaged helper validation')
platform = 'windows-x64' if windows else 'mac-arm64'
(out / f'validation-{platform}.json').write_text(json.dumps(validation,indent=2)+'\n')
