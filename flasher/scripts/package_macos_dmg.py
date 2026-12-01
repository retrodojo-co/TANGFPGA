"""Package a signed app with a deterministic Finder drag-to-install layout.

Writes .DS_Store directly so headless CI does not depend on Finder AppleScript.
The app bundle is copied intact; this script never signs or changes its contents.
"""
import argparse
import json
import struct
from pathlib import Path
import subprocess
import sys
import tempfile
from ds_store import DSStore
from mac_alias import Alias

ROOT = Path(__file__).resolve().parents[1]

def run(*args):
    subprocess.run([str(arg) for arg in args], check=True)

def package(app, output):
    if sys.platform != 'darwin':
        raise SystemExit('Mac disk images must be packaged on macOS')
    app,output=app.resolve(),output.resolve()
    if not app.is_dir() or app.suffix != '.app':
        raise SystemExit('Provide the complete .app bundle')
    config=json.loads((ROOT/'src-tauri/tauri.conf.json').read_text())
    layout=config['bundle']['macOS']['dmg']
    background=ROOT/'src-tauri'/layout['background']
    run('codesign','--verify','--deep','--strict',app)
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='tangfpga-dmg-') as temporary:
        temp=Path(temporary).resolve();stage=temp/'stage';stage.mkdir()
        run('ditto',app,stage/app.name)
        run('swift','-module-cache-path',temp/'swift-cache',ROOT/'scripts/create_applications_alias.swift',stage/'Applications')
        # Give the alias its own standard folder icon instead of asking Finder
        # to thumbnail the contents of the user's Applications directory.
        icon=Path('/System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/ApplicationsFolderIcon.icns').read_bytes()
        data=struct.pack('>I',len(icon))+icon
        # Resource Manager fork with one icns resource, the custom-icon ID.
        header=struct.pack('>IIII',256,256+len(data),len(data),50)
        resource_map=(header+bytes(8)+struct.pack('>HH',28,50)
                      +struct.pack('>H',0)+b'icns'+struct.pack('>HH',0,10)
                      +struct.pack('>hHII',-16455,0xffff,0,0))
        with open(str(stage/'Applications')+'/..namedfork/rsrc','wb') as fork:
            fork.write(header+bytes(240)+data+resource_map)
        finder_info=bytearray.fromhex(subprocess.check_output(['xattr','-px','com.apple.FinderInfo',str(stage/'Applications')],text=True))
        flags=struct.unpack_from('>H',finder_info,8)[0] | 0x0400
        struct.pack_into('>H',finder_info,8,flags)
        run('xattr','-wx','com.apple.FinderInfo',finder_info.hex(),stage/'Applications')

        (stage/'.background').mkdir()
        run('ditto',background,stage/'.background/install.png')
        image=temp/'layout.dmg';mount=temp/'volume';mount.mkdir()
        run('hdiutil','create','-ov','-format','UDRW','-fs','HFS+','-volname',config['productName'],'-srcfolder',stage,image)
        run('hdiutil','attach',image,'-nobrowse','-mountpoint',mount)
        try:
            size=layout['windowSize']
            artwork_alias=Alias.for_file(str(mount/'.background/install.png'))
            alias_path=artwork_alias.target.posix_path
            if isinstance(alias_path,bytes):alias_path=alias_path.decode('utf-8')
            if alias_path != '/.background/install.png':
                raise RuntimeError('Background alias must resolve inside the mounted image')
            with DSStore.open(str(mount/'.DS_Store'),'w+') as store:
                store['.']['vSrn']=('long',1)
                store['.']['icvl']=('type',b'icnv')
                store['.']['vstl']=('type',b'icnv')
                store['.']['bwsp']={
                    'ShowStatusBar':False,'ShowToolbar':False,'ShowTabView':False,
                    'ShowPathbar':False,'ShowSidebar':False,'ContainerShowSidebar':False,
                    'WindowBounds':'{{180, 120}, {%d, %d}}'%(size['width'],size['height']),
                    'PreviewPaneVisibility':False,
                }
                store['.']['icvp']={
                    'viewOptionsVersion':1,'backgroundType':2,
                    'backgroundColorRed':1.0,'backgroundColorGreen':1.0,'backgroundColorBlue':1.0,
                    'backgroundImageAlias':artwork_alias.to_bytes(),
                    'iconSize':96.0,'textSize':13.0,'labelOnBottom':True,
                    'showItemInfo':False,'showIconPreview':True,'arrangeBy':'none',
                    'gridOffsetX':0.0,'gridOffsetY':0.0,'gridSpacing':100.0,
                    'scrollPositionX':0.0,'scrollPositionY':0.0,
                }
                for name,key in [(app.name,'appPosition'),('Applications','applicationFolderPosition')]:
                    point=layout[key];store[name]['Iloc']=(point['x'],point['y'])
                # Keep supporting artwork outside the view if hidden files are shown.
                store['.background']['Iloc']=(10000,10000)
        finally:
            run('hdiutil','detach',mount)
        run('hdiutil','convert',image,'-format','UDZO','-imagekey','zlib-level=9','-ov','-o',output)
    run('hdiutil','verify',output)
    print('Packaged Mac drag-to-install image:',output)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();package(args.app,args.output)
