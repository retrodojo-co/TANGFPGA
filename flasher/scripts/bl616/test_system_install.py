"""Complete first-install/conversion models for both flash chips; no hardware."""
from pathlib import Path
from types import SimpleNamespace
import json,struct,tempfile,unittest
from unittest.mock import patch
import system_install as s
import updater as u
import test_arcade_bundle as fixtures
ROOT=Path(__file__).resolve().parents[2]
RELEASE=ROOT/'src-tauri/resources/nanoblast-v0.2.0'

class Install(unittest.TestCase):
    save_manifest=fixtures.Arcade.save_manifest
    def setUp(self):
        fixtures.Arcade.setUp(self)
        footer=b'\x0a'+bytes(5)+b'\x12\x34'+b'\xff'*8+b'\x08'+bytes(3)+b'\xff'*10
        for record in self.videos:
            p=self.bundle/record['file'];data=p.read_bytes()[:-30]+footer;p.write_bytes(data);record['sha256']=u.sha(data)
        self.save_manifest()
        self.mcu=bytearray(b'\xff'*u.SIZE);self.mcu[0x1df000:0x201000]=b'R'*0x22000;self.mcu[0x3ff000:]=b'C'*4096
        self.fpga=bytearray(b'\x5a'*s.FPGA_SIZE);self.commands=[];self.port='TEST';self.identity=json.dumps(['TEST',13467,24928,'board-one','slot'])
        owner=self
        class Primary:
            def __init__(self,*args):pass
            def read(self,start,end,path):return bytes(owner.mcu[start:end])
            def write(self,start,data,path):
                assert 0<=start<start+len(data)<=0x40000
                owner.mcu[start:start+len(data)]=data
        class Controller(Primary):
            def write(self,start,data,path):
                assert any(a<=start<start+len(data)<=b for a,b in u.RANGES)
                owner.mcu[start:start+len(data)]=data
        self.Primary,self.Controller=Primary,Controller
        self.port_patch=patch.object(u,'check_port',return_value=None);self.port_patch.start();self.addCleanup(self.port_patch.stop)
        self.loader_patch=patch.object(s,'loader',return_value=Path('TRUSTED_PROGRAMMER'));self.loader_patch.start();self.addCleanup(self.loader_patch.stop)

    def args(self,folder,kind):
        return SimpleNamespace(release=RELEASE,current_bundle=folder,output=self.root/'install',port=self.port,identity=self.identity,
            confirmation=f'INSTALL {kind.upper()} NANO20K {self.port}',request=None,busdev='1:2',serial='board-one',trusted_receipts=self.root/'verified-release-layouts.json')

    def cli(self,exe,args):
        self.commands.append(args)
        if args==['-V']:return 'openFPGALoader test'
        assert '--busdev-num' in args and args[args.index('--busdev-num')+1]=='1:2'
        assert '--bulk-erase' not in args and '--unprotect-flash' not in args
        if '--detect' in args:
            if '-f' in args or '--external-flash' in args:
                # Real v1.2.0 output: flash-only detect has no FPGA model.
                return 'write to flash\nDetect flash:\nErase SRAM DONE\nJEDEC ID: 0xef4017\nDetected: Winbond W25Q64 128 sectors size: 64Mb\nDone'
            return 'index 0:\n\tidcode 0x81b\n\tmanufacturer Gowin\n\tfamily GW2A\n\tmodel  GW2A(R)-18(C)\n\tirlength 8'
        assert '--external-flash' in args
        if '--dump-flash' in args:Path(args[-1]).write_bytes(self.fpga)
        else:
            assert '--verify' in args and '-f' in args
            data=Path(args[-1]).read_bytes();assert len(data)==s.BOOT_SPAN
            self.fpga[:len(data)]=data
        return 'OK'

    def stages(self,args):
        original_mcu=bytes(self.mcu);original_fpga=bytes(self.fpga)
        prepared=s.prepare(args,self.Primary,self.cli)
        self.assertEqual(self.mcu[0x40000:],original_mcu[0x40000:])
        self.assertEqual((args.output/'before-full-flash.bin').read_bytes(),original_mcu)
        args.request=args.output/'system-install.json';args.confirmation='FPGA NANO20K 1:2'
        programmed=s.fpga(args,self.cli);self.assertEqual(programmed['phase'],'fpga_verified')
        self.assertEqual((args.output/'fpga-before-full-flash.bin').read_bytes(),original_fpga)
        self.assertEqual(self.fpga[s.BOOT_SPAN:],original_fpga[s.BOOT_SPAN:])
        args.confirmation=f'FINISH {prepared["target"].upper()} NANO20K TEST'
        finished=s.finish(args,self.Controller);self.assertEqual(finished['phase'],'complete')
        self.assertEqual(self.mcu[0x1df000:0x201000],original_mcu[0x1df000:0x201000])
        self.assertEqual(self.mcu[0x3ff000:],original_mcu[0x3ff000:])
        return finished

    def auto_args(self,folder,kind,name):
        args=self.args(folder,kind);args.output=self.root/name
        args.confirmation='FLASH NANO20K TEST'
        return args

    def change_arcade_application(self):
        fw=fixtures.firmware(b'New automatic update'*40)
        (self.bundle/self.manifest['firmware']['file']).write_bytes(fw)
        self.manifest['firmware'].update(bytes=len(fw),sha256=u.sha(fw))
        self.save_manifest()

    def test_automatic_update_preserves_programmer_and_recovery(self):
        self.stages(self.args(self.bundle,'arcade'))
        before=bytes(self.mcu);self.change_arcade_application()
        args=self.auto_args(self.bundle,'arcade','automatic-update')
        result=s.automatic(args,self.Controller,self.Primary,self.cli)
        self.assertEqual((result['route'],result['phase']),('update','complete'))
        self.assertEqual(self.mcu[:0x40000],before[:0x40000])
        self.assertEqual(self.mcu[0xe8000:],before[0xe8000:])
        self.assertEqual((args.output/'before-full-flash.bin').read_bytes(),before)
        self.assertFalse((args.output/'installation').exists())

    def test_automatic_blank_install_and_system_switch(self):
        args=self.auto_args(self.bundle,'arcade','automatic-blank')
        before=bytes(self.mcu)
        result=s.automatic(args,self.Controller,self.Primary,self.cli)
        self.assertEqual((result['route'],result['phase']),('install','primary_verified'))
        self.assertEqual((args.output/'before-full-flash.bin').read_bytes(),before)
        self.assertEqual(self.mcu[0x40000:],before[0x40000:])
        args.request=args.output/'installation/system-install.json';args.confirmation='FPGA NANO20K 1:2'
        s.fpga(args,self.cli);args.confirmation='FINISH ARCADE NANO20K TEST';s.finish(args,self.Controller)
        before=bytes(self.mcu)
        conversion=self.auto_args(RELEASE,'console','automatic-conversion')
        result=s.automatic(conversion,self.Controller,self.Primary,self.cli)
        self.assertEqual((result['route'],result['target']),('install','console'))
        self.assertEqual(self.mcu[0x40000:],before[0x40000:])

    def test_automatic_read_failure_never_starts_installation(self):
        class BrokenRead(self.Controller):
            def read(self,*args):raise OSError('USB read failed')
        args=self.auto_args(self.bundle,'arcade','automatic-read-failure')
        with patch.object(s,'prepare') as prepare:
            with self.assertRaisesRegex(OSError,'USB read failed'):
                s.automatic(args,BrokenRead,self.Primary,self.cli)
            prepare.assert_not_called()

    def test_automatic_write_failure_never_starts_installation(self):
        self.stages(self.args(self.bundle,'arcade'));self.change_arcade_application()
        class BrokenWrite(self.Controller):
            def write(self,*args):raise OSError('USB write failed')
        args=self.auto_args(self.bundle,'arcade','automatic-write-failure')
        with patch.object(s,'prepare') as prepare:
            with self.assertRaisesRegex(OSError,'USB write failed'):
                s.automatic(args,BrokenWrite,self.Primary,self.cli)
            prepare.assert_not_called()

    def test_automatic_failed_readback_never_starts_installation(self):
        self.stages(self.args(self.bundle,'arcade'));self.change_arcade_application()
        class BadReadback(self.Controller):
            reads=0
            def read(self,start,end,path):
                self.reads+=1
                data=super().read(start,end,path)
                if self.reads==33:return bytes([data[0]^1])+data[1:]
                return data
        args=self.auto_args(self.bundle,'arcade','automatic-readback-failure')
        with patch.object(s,'prepare') as prepare:
            with self.assertRaisesRegex(ValueError,'readback differs'):
                s.automatic(args,BadReadback,self.Primary,self.cli)
            prepare.assert_not_called()

    def test_automatic_bad_package_or_confirmation_never_reads_device(self):
        args=self.auto_args(self.bundle,'arcade','automatic-invalid')
        with patch.object(s,'prepare') as prepare, patch.object(self.Controller,'read') as read:
            args.confirmation='UPDATE TEST'
            with self.assertRaisesRegex(ValueError,'confirmation'):
                s.automatic(args,self.Controller,self.Primary,self.cli)
            args.confirmation='FLASH NANO20K TEST'
            (self.bundle/self.manifest['firmware']['file']).write_bytes(b'invalid')
            with self.assertRaises(ValueError):s.automatic(args,self.Controller,self.Primary,self.cli)
            read.assert_not_called();prepare.assert_not_called()

    def test_blank_to_arcade_and_back_to_console(self):
        a=self.args(self.bundle,'arcade');self.stages(a)
        self.assertEqual(self.mcu[0x100000:0x100008],b'NBCACHE1')
        marker=self.mcu[0x100040:0x100060]
        self.assertEqual(marker[:8],b'S16SAVE1')
        self.assertEqual(struct.unpack_from('<III',marker,16),(0x43505331,0x56494400,s.BOOT_BYTES))
        a=self.args(RELEASE,'console');a.output=self.root/'console-install';self.stages(a)
        self.assertEqual(self.mcu[0x201000:0x201008],b'NBCRXZ01')
        self.assertEqual(self.mcu[0x100000:0x1df000],b'\xff'*0xdf000)
        self.assertTrue(a.trusted_receipts.exists())
        a=self.args(self.bundle,'arcade');a.output=self.root/'arcade-again';self.stages(a)

    def test_blank_to_console(self):self.stages(self.args(RELEASE,'console'))

    def test_completely_erased_flash_chips(self):
        self.mcu[:]=b'\xff'*u.SIZE
        self.fpga[:]=b'\xff'*s.FPGA_SIZE
        self.stages(self.args(self.bundle,'arcade'))

    def test_primary_permission_is_scoped_to_setup(self):
        normal=u.Transport.__new__(u.Transport)
        privileged=s.PrimaryTransport.__new__(s.PrimaryTransport)
        privileged.perform=lambda *args,**kwargs:None
        with self.assertRaises(ValueError):normal.write(0,bytes(4096),self.root/'forbidden.bin')
        with self.assertRaises(ValueError):privileged.write(0x40000,bytes(4096),self.root/'forbidden.bin')
        privileged.write(0,bytes(4096),self.root/'permitted.bin')
        self.assertTrue((self.root/'permitted.bin').exists())

    def test_confirmation_prevents_first_mutation(self):
        a=self.args(self.bundle,'arcade');a.confirmation='UPDATE TEST';before=bytes(self.mcu)
        with self.assertRaises(ValueError):s.prepare(a,self.Primary,self.cli)
        self.assertEqual(self.mcu,before);self.assertFalse(a.output.exists())

    def test_wrong_fpga_prevents_programming(self):
        a=self.args(self.bundle,'arcade');s.prepare(a,self.Primary,self.cli);a.request=a.output/'system-install.json';a.confirmation='FPGA NANO20K 1:2'
        with self.assertRaises(ValueError):s.fpga(a,lambda exe,args:'GW5A-60\nJEDEC ID: 0xef4017')
        self.assertEqual(self.fpga,b'\x5a'*s.FPGA_SIZE)

    def test_fpga_and_flash_are_identified_separately(self):
        a=self.args(self.bundle,'arcade');s.prepare(a,self.Primary,self.cli)
        a.request=a.output/'system-install.json';a.confirmation='FPGA NANO20K 1:2'
        self.commands.clear();self.assertEqual(s.fpga(a,self.cli)['phase'],'fpga_verified')
        detects=[command for command in self.commands if '--detect' in command]
        self.assertEqual(len(detects),2)
        self.assertNotIn('-f',detects[0]);self.assertIn('-f',detects[1])
        self.assertNotIn('--external-flash',detects[0]);self.assertIn('--external-flash',detects[1])
        self.assertTrue(all('--busdev-num' in command and '--ftdi-serial' in command for command in detects))

    def test_wrong_flash_stops_before_backup_or_write(self):
        a=self.args(self.bundle,'arcade');s.prepare(a,self.Primary,self.cli)
        a.request=a.output/'system-install.json';a.confirmation='FPGA NANO20K 1:2'
        seen=[]
        def mismatch(exe,args):
            seen.append(args)
            if '--detect' in args and ('-f' in args or '--external-flash' in args):return 'JEDEC ID: 0xef4016\nDetected: Winbond 32Mb'
            return self.cli(exe,args)
        with self.assertRaisesRegex(ValueError,'Expected Winbond 8 MiB'):s.fpga(a,mismatch)
        self.assertEqual(len(seen),2);self.assertTrue(all('--detect' in command for command in seen))
        self.assertEqual(json.loads(a.request.read_text())['phase'],'primary_verified')
        self.assertEqual(self.fpga,b'\x5a'*s.FPGA_SIZE)

    def test_flash_identification_alone_does_not_authorize_programming(self):
        a=self.args(self.bundle,'arcade');s.prepare(a,self.Primary,self.cli)
        a.request=a.output/'system-install.json';a.confirmation='FPGA NANO20K 1:2'
        seen=[]
        def flash_only(exe,args):
            seen.append(args);return 'JEDEC ID: 0xef4017\nDetected: Winbond W25Q64'
        with self.assertRaisesRegex(ValueError,'Expected Nano 20K'):s.fpga(a,flash_only)
        self.assertEqual(len(seen),1);self.assertNotIn('-f',seen[0])
        self.assertEqual(self.fpga,b'\x5a'*s.FPGA_SIZE)

    def test_incomplete_backup_prevents_programming(self):
        a=self.args(self.bundle,'arcade');s.prepare(a,self.Primary,self.cli)
        a.request=a.output/'system-install.json';a.confirmation='FPGA NANO20K 1:2'
        def short(exe,args):
            if '--detect' in args:return self.cli(exe,args)
            Path(args[-1]).write_bytes(b'short');return ''
        with self.assertRaises(ValueError):s.fpga(a,short)
        self.assertEqual(self.fpga,b'\x5a'*s.FPGA_SIZE)

    def test_final_step_requires_verified_fpga_and_same_board(self):
        a=self.args(self.bundle,'arcade');s.prepare(a,self.Primary,self.cli);a.request=a.output/'system-install.json';a.confirmation='FINISH ARCADE NANO20K TEST'
        with self.assertRaises(ValueError):s.finish(a,self.Controller)
        a.confirmation='FPGA NANO20K 1:2';s.fpga(a,self.cli)
        a.confirmation='FINISH ARCADE NANO20K TEST';a.identity=json.dumps(['TEST',13467,24928,'other-board','slot'])
        with self.assertRaises(ValueError):s.finish(a,self.Controller)

    def test_corrupt_readback_does_not_advance_installation(self):
        a=self.args(self.bundle,'arcade');s.prepare(a,self.Primary,self.cli);a.request=a.output/'system-install.json';a.confirmation='FPGA NANO20K 1:2'
        reads=0
        def corrupt(exe,args):
            nonlocal reads
            result=self.cli(exe,args)
            if '--dump-flash' in args:
                reads+=1
                if reads==2:
                    p=Path(args[-1]);data=bytearray(p.read_bytes());data[0]^=1;p.write_bytes(data)
            return result
        with self.assertRaises(ValueError):s.fpga(a,corrupt)
        self.assertEqual(json.loads(a.request.read_text())['phase'],'fpga_pending')
        s.fpga(a,self.cli)
        self.assertEqual(json.loads(a.request.read_text())['phase'],'fpga_verified')

    def test_boot_trace_between_usb_steps_is_preserved(self):
        trace=bytearray(b'\xff'*4096);trace[:8]=b'NBTRACE1'
        self.mcu[0x3ff000:]=trace
        a=self.args(self.bundle,'arcade');s.prepare(a,self.Primary,self.cli)
        a.request=a.output/'system-install.json';a.confirmation='FPGA NANO20K 1:2'
        s.fpga(a,self.cli)
        # The old Arcade app can boot while changing USB connections.
        values=[int.from_bytes(b'NBST','little'),16,0,125,0]
        check=0xffffffff
        for value in values:check^=value
        self.mcu[0x3ff100:0x3ff118]=struct.pack('<6I',*values,check)
        live_trace=bytes(self.mcu[0x3ff000:])
        a.confirmation='FINISH ARCADE NANO20K TEST'
        result=s.finish(a,self.Controller)
        self.assertEqual(result['phase'],'complete')
        self.assertEqual(self.mcu[0x3ff000:],live_trace)
        backup=a.output/result['final_backup']
        self.assertEqual((backup/'before-full-flash.bin').read_bytes()[0x3ff000:],live_trace)
        self.assertEqual((backup/'after-full-flash.bin').read_bytes()[0x3ff000:],live_trace)

    def test_interrupted_application_write_resumes_final_stage(self):
        a=self.args(RELEASE,'console');s.prepare(a,self.Primary,self.cli)
        a.request=a.output/'system-install.json';a.confirmation='FPGA NANO20K 1:2'
        s.fpga(a,self.cli);a.confirmation='FINISH CONSOLE NANO20K TEST'
        protected=bytes(self.mcu[:0x40000]);owner=self
        class Interrupted(self.Controller):
            def write(self,start,data,path):
                if start==0x44000:
                    # Reproduce the observed 10 KiB partial write and failure.
                    owner.mcu[start:start+10240]=data[:10240]
                    raise RuntimeError('USB write timeout')
                super().write(start,data,path)
        with self.assertRaisesRegex(RuntimeError,'USB write timeout'):
            s.finish(a,Interrupted)
        self.assertEqual(json.loads(a.request.read_text())['phase'],'fpga_verified')
        self.assertEqual(self.mcu[:0x40000],protected)
        self.assertTrue(list(a.output.glob('controller-final-*/before-full-flash.bin')))
        result=s.finish(a,self.Controller)
        self.assertEqual(result['phase'],'complete')
        self.assertEqual(self.mcu[:0x40000],protected)
        self.assertEqual((a.output/'boot-image.bin').read_bytes(),bytes(self.fpga[:s.BOOT_BYTES]))
        final=a.output/result['final_backup']
        self.assertEqual(json.loads((final/'result.json').read_text())['status'],'FULL_FLASH_READBACK_PASS')

class TraceIdentity(unittest.TestCase):
    def setUp(self):
        self.before=bytearray(b'\xff'*4096);self.before[:8]=b'NBTRACE1'
        self.after=bytearray(self.before)
        values=[int.from_bytes(b'NBST','little'),16,0,125,9]
        check=0xffffffff
        for value in values:check^=value
        self.after[0x1d8:0x1f0]=struct.pack('<6I',*values,check)

    def test_valid_boot_append_and_unchanged_foreign_trace(self):
        self.assertTrue(s.trace_boot_append_only(self.before,self.after))
        self.assertTrue(s.trace_boot_append_only(b'C'*4096,b'C'*4096))

    def test_arbitrary_changes_are_rejected(self):
        for offset in [0,8,0xff,0x1dc,0x1e0,0x1e8,0x1ec,0x400,4095]:
            changed=bytearray(self.after);changed[offset]^=1
            self.assertFalse(s.trace_boot_append_only(self.before,changed),hex(offset))
        self.assertFalse(s.trace_boot_append_only(self.after,self.before))
        self.assertFalse(s.trace_boot_append_only(b'C'*4096,self.after))

    def test_replacing_existing_record_is_rejected(self):
        before=bytearray(self.after);before[0x1e4]^=1
        self.assertFalse(s.trace_boot_append_only(before,self.after))

class BackgroundProgrammer(unittest.TestCase):
    def test_windows_launch_hides_console_and_retains_diagnostics(self):
        result=SimpleNamespace(returncode=0,stdout='programmer output',stderr='programmer diagnostics')
        with patch.object(s.sys,'platform','win32'), patch.object(s.subprocess,'CREATE_NO_WINDOW',0x08000000,create=True), patch.object(s.subprocess,'run',return_value=result) as run:
            output=s.command(Path('programmer.exe'),['-V'])
        self.assertEqual(run.call_args.kwargs['creationflags'],0x08000000)
        self.assertTrue(run.call_args.kwargs['capture_output'])
        self.assertIn(result.stdout,output)
        self.assertIn(result.stderr,output)

    def test_failed_programmer_remains_an_error(self):
        result=SimpleNamespace(returncode=7,stdout='',stderr='device unavailable')
        with patch.object(s.subprocess,'run',return_value=result):
            with self.assertRaisesRegex(ValueError,'FPGA programmer failed'):
                s.command(Path('programmer'),['-V'])

if __name__=='__main__':unittest.main()
