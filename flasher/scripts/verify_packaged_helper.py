"""Run the helper from an actual app/installer payload, without opening hardware."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def verify(helper, proof):
    expected = json.loads(Path(proof).read_text())
    digest = hashlib.sha256(Path(helper).read_bytes()).hexdigest()
    assert digest == expected['helper_sha256'], 'Installer contains a different helper'
    assert digest == (Path(helper).parent.parent/'sha256.txt').read_text().strip(), 'Packaged helper hash mismatch'
    check = subprocess.run([str(helper), '--self-check'], check=True, capture_output=True, text=True)
    records = [json.loads(line.removeprefix('ARCADE_APPLICATIONS '))
               for line in check.stdout.splitlines() if line.startswith('ARCADE_APPLICATIONS ')]
    assert records == [expected['packaged_arcade_applications']], 'Installer helper has an outdated Arcade application list'
    return {**expected, 'installer_payload_verified': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--helper', type=Path, required=True)
    parser.add_argument('--proof', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.helper, args.proof)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    print('PASS packaged native helper and audited Arcade application list')
