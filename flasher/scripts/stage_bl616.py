"""Run in an isolated Python 3.9–3.12 environment with requirements-bl616.txt installed."""
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import bflb_mcu_tool

root=Path(__file__).resolve().parents[1]
out=root/'src-tauri/resources/bl616'
work=Path(tempfile.mkdtemp(prefix='nanoblast-bl616-build-'))
env=dict(os.environ,PYINSTALLER_CONFIG_DIR=str(work/'cache'))
subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--onedir','--name','nanoblast-bl616','--distpath',str(out),'--workpath',str(work/'build'),'--specpath',str(work),'--collect-all','bflb_mcu_tool','--collect-all','serial','--paths',str(Path(bflb_mcu_tool.__file__).parent),'--collect-submodules','libs',str(root/'scripts/bl616/updater.py')],env=env,check=True)
exe=out/'nanoblast-bl616'/('nanoblast-bl616.exe' if sys.platform=='win32' else 'nanoblast-bl616')
check=subprocess.run([str(exe),'--self-check'],check=True,capture_output=True,text=True)
print(check.stdout,end='')
# Check the frozen native executable, not just the source tree's unit tests.
sys.path.insert(0,str(root/'scripts/bl616'))
import arcade_bundle
lines=[line.removeprefix('ARCADE_POLICY ') for line in check.stdout.splitlines() if line.startswith('ARCADE_POLICY ')]
expected_policy=dict(policy=arcade_bundle.UPDATE_POLICY, recovery_protocol=arcade_bundle.RECOVERY_PROTOCOL, history_required=False)
if len(lines)!=1 or json.loads(lines[0])!=expected_policy:
    raise SystemExit('Packaged helper has an outdated Arcade compatibility policy')
system_flash_policy='automatic-update-or-install-v1'
if 'SYSTEM_FLASH_POLICY '+system_flash_policy not in check.stdout.splitlines():
    raise SystemExit('Packaged helper lacks automatic system flashing')
trace_identity_policy='boot-record-append-only-v1'
if 'TRACE_IDENTITY_POLICY '+trace_identity_policy not in check.stdout.splitlines():
    raise SystemExit('Packaged helper lacks the tested boot trace identity fix')
(out/'helper-validation.json').write_text(json.dumps(dict(
    version=json.loads((root/'package.json').read_text())['version'],
    platform=sys.platform,helper_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),
    arcade_policy=json.loads(lines[0]),system_flash_policy=system_flash_policy,
    trace_identity_policy=trace_identity_policy,packaged_helper_self_check=True,
    source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in sorted((root/'scripts/bl616').glob('*.py')) if not p.name.startswith('test_')},
    hardware_tested=False),indent=2)+'\n')
(out/'sha256.txt').write_text(hashlib.sha256(exe.read_bytes()).hexdigest()+'\n')
licenses=out/'licenses';licenses.mkdir(exist_ok=True)
versions={}
for dist in importlib.metadata.distributions():
    name=dist.metadata['Name'];versions[name]=dist.version
    for file in dist.files or []:
        if any(term in str(file).lower() for term in ['license','copying']) and dist.locate_file(file).is_file():
            dest=licenses/name/str(file).replace('..','_');dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(dist.locate_file(file),dest)
(out/'dependencies.json').write_text(json.dumps(versions,indent=2)+'\n')
shutil.copyfile(root/'scripts/bl616/updater.py',out/'updater-source.py')
print('Bundled BL616 helper verified:',exe)
