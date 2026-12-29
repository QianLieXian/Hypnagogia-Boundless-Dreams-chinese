"""Test transaction flow through the menu on a throwaway synthetic install (no real game)."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from argparse import ArgumentParser
from hashlib import sha256
import json
import shutil
import subprocess
import os
from build_release import _OVERLAY

def h(p):return sha256(p.read_bytes()).hexdigest().upper()
def main(pwsh, archive):
    with TemporaryDirectory(prefix='DreamLanguages-fixture-') as tmp:
        root=Path(tmp)
        package=root/'Package 中文 (spaces)'
        with ZipFile(archive) as z:
            z.extractall(package)
        game=root/'安装 路径 ()'
        data=game/'Hypnagogia Boundless Dreams_Data'
        managed=data/'Managed'
        managed.mkdir(parents=True)
        (game/'Hypnagogia Boundless Dreams.exe').write_bytes(b'not a program')
        (data/'data.unity3d').write_bytes(b'fixture resource bundle must remain unchanged')
        originals={'Assembly-CSharp.dll':b'fake original game library A\x00','Unity.TextMeshPro.dll':b'fake original Unity library B\x00'}
        for name,payload in originals.items():(managed/name).write_bytes(payload)
        def ps(*args, fail=False, contains='', reply=None):
            env=dict(os.environ,DREAMCN_TEST='1')
            if os.name=='nt':
                cmd=['cmd.exe','/c','call',str(package/'DreamLanguages.bat'),*map(str,args)]
            else:
                cmd=[pwsh,'-NoLogo','-NoProfile','-File',str(package/'LanguageMenu.ps1'),*map(str,args)]
            r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,input=reply,encoding='utf-8',errors='replace')
            if (r.returncode!=0)!=fail or contains not in r.stdout: raise AssertionError((r.returncode,r.stdout,args))
            return r.stdout

        # Production guard rejects unknown DLLs and does not modify any bytes.
        ps('-Game',game,'-Locale','zh-CN','-Check',fail=True,contains='未写入任何文件')
        assert (managed/'Assembly-CSharp.dll').read_bytes()==originals['Assembly-CSharp.dll']
        assert not (data/'DreamCN-backup').exists()

        # The test-only generated installer and stubs never leave this temporary directory.
        manifest_path=package/'Manifest.json'
        man=json.loads(manifest_path.read_text(encoding='utf-8-sig'))
        inst=package/'Runtime/Install.ps1'
        code=inst.read_text('utf-8-sig').replace('BDBEBB27DC1A4E1DBC7BF083B05FB26E1CB68CF03E85D06EEF14AB6B6B451BCD',h(managed/'Assembly-CSharp.dll')).replace('B8B6D9857FD2A7DF30796594ED36F20104493E4A77ED187B4BDB3D92556C0747',h(managed/'Unity.TextMeshPro.dll'))
        inst.write_text(code,encoding='utf-8-sig')
        helper=root/'FixtureHelper.dll'
        pslit=lambda path:"'"+str(path).replace("'","''")+"'"
        compiler=pwsh if os.name!='nt' else 'powershell.exe'
        subprocess.run([compiler,'-NoProfile','-Command',"Add-Type -TypeDefinition 'public class DreamCN {public static void Setup(){} public static void Read(){} public static void LocalizeHUD(){}}' -OutputAssembly "+pslit(helper)],check=True)
        fake=r'''
$target=Join-Path $d Managed
foreach($name in $expected.Keys){
 if((Get-FileHash -LiteralPath (Join-Path $target $name)).Hash -ne $expected[$name]){throw "Fixture expected original DLL before staging: $name"}
 $b=[IO.File]::ReadAllBytes((Join-Path $target $name))
 [IO.File]::WriteAllBytes((Join-Path $target $name),$b+([byte[]]@(20,2,99)))
}
Copy-Item -LiteralPath __HELPER__ -Destination (Join-Path $target 'DreamCN.dll')
$payload=Join-Path $d DreamCN
[void][IO.Directory]::CreateDirectory($payload)
Copy-Item .\Xiaolai-Regular.ttf,.\Interface.tsv,.\TextAsset\*.txt -Destination $payload -Force
foreach($extra in 'Overlay.tsv','Locale.ttf'){if(Test-Path -LiteralPath $extra){Copy-Item -LiteralPath $extra -Destination $payload}}
'''.replace('__HELPER__',pslit(helper))
        for name in ('Base/build.ps1','Runtime/build.ps1'):
            (package/name).write_text(fake,encoding='utf-8-sig')
            man['files'][name]=h(package/name)
        man['files']['Runtime/Install.ps1']=h(inst)
        locales=list(man['locales'])
        if not locales:
            locale=package/'Locales/zh-TW'
            locale.mkdir(parents=True,exist_ok=True)
            shutil.copytree(package/'Base/TextAsset',locale/'TextAsset',dirs_exist_ok=True)
            (locale/'Interface.tsv').write_bytes((package/'Base/Interface.tsv').read_bytes()+bytes([13,10])+b'fixture'+bytes([9])+b'localization')
            (locale/'Overlay.tsv').write_text(''.join(k+chr(9)+'fixture'+chr(10) for k in sorted(_OVERLAY)),encoding='utf-8')
            locales=[{'id':'zh-TW','label':'Fixture locale','font':'base','files':{p.relative_to(locale).as_posix():h(p) for p in locale.rglob('*') if p.is_file()}}]
            man['locales']=locales
        manifest_path.write_text(json.dumps(man,ensure_ascii=False),encoding='utf-8')
        ps('-List',contains='[2] '+locales[0]['label'])
        ps('-Game',game,'-Locale','zh-CN','-Check',contains='支持此版本')
        assert not (data/'DreamCN-backup').exists()
        ps('-Game',game,'-Locale','zh-CN',contains='DreamCN installed.')
        assert (data/'DreamCN/Interface.tsv').read_bytes()==(package/'Base/Interface.tsv').read_bytes()
        ps('-Game',game,'-Locale','zh-CN',contains='Already installed.')
        for idx,entry in enumerate(locales,2):
            locid=entry['id']
            ps('-Game',game,'-Locale',locid,'-Check',contains='可以安全切换')
            ps('-Game',game,contains='切换完成',reply='999'+chr(10)+str(idx)+chr(10))
            for name,digest in entry['files'].items():
                assert h(data/'DreamCN'/Path(name).name)==digest.upper(), (locid,name)
            ps('-Game',game,'-Locale',locid,contains='Already installed.')
        ps('-Game',game,'-Locale','zh-CN',contains='切换完成')
        assert not (data/'DreamCN/Overlay.tsv').exists()
        assert not (data/'DreamCN/Locale.ttf').exists()
        assert (data/'DreamCN/Interface.tsv').read_bytes()==(package/'Base/Interface.tsv').read_bytes()
        assert len(list(data.glob('DreamCN-previous-*')))==len(locales)+1
        ps('-Game',game,'-Locale','en',contains='Restored original DLLs')
        for name,payload in originals.items():assert (managed/name).read_bytes()==payload
        assert not (data/'DreamCN').exists() and not (data/'DreamCN-backup').exists()
        assert (data/'data.unity3d').read_bytes()==b'fixture resource bundle must remain unchanged'
        ps('-Game',game,'-Locale','en',contains='无需还原')
        ps('-Game',game,'-Locale','zz-ZZ',fail=True,contains='Invalid or unbuilt locale.')
        (package/'Base/Interface.tsv').write_bytes(b'tampered')
        ps('-Game',game,'-Locale','zh-CN',fail=True,contains='damaged package')
        print('Menu checked: original fingerprint refusal, list, read-only check, CN install and idempotency, locale switch and idempotency, switch back to byte-identical CN, DLL restore and repeat, unknown locale and tampered package rejection.')
        print('Unity C# compilation and game rendering were not performed by this synthetic installer test.')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('zip',type=Path);p.add_argument('--pwsh',default='pwsh')
    a=p.parse_args();main(a.pwsh,a.zip)
