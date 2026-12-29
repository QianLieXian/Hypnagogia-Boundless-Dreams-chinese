#!/usr/bin/env python3
"""Build a deterministic, opt-in locale ZIP, preserving the release-0.4.4 Chinese payload."""
import argparse
from hashlib import sha256
from pathlib import Path
import io
import json
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from runtime import runtime

BASE_SHA='d5762ec3c6c227b7e5303e916debb5db7e46d9da6a966e42926cf594d2ff29e5'
LABELS={'zh-TW':'繁體中文','ja-JP':'日本語','ko-KR':'한국어','ru-RU':'Русский','de-DE':'Deutsch',
        'fr-FR':'Français','es-ES':'Español','pt-BR':'Português (Brasil)','tr-TR':'Türkçe'}
BASE_NAMES={'DreamCN.cs','DreamOverlay.cs','Install.ps1','Interface.tsv','Mono.Cecil.LICENSE.txt',
            'Mono.Cecil.dll','OFL.txt','Xiaolai-Regular.ttf','build.ps1'}
_OVERLAY={
    'caption.on','caption.off','control.sprint','control.zoom','control.crouch',
    'control.interact','control.jump','control.move','control.pause','control.look','save.word',
    'sfx_creepy_voices','sfx_demons_whispering','sfx_ghost_whispers','sfx_crying_child',
    'sfx_statueWhispers','sfx_alien_radiochatter','sfx_monster_laugh','sfx_monster_laugh_short',
    'sfx_laugh_evil3_long','sfx_laugh_evil3_spedup','sfx_laugh_evil3_spedup norm',
    'sfx_monster_crying','sfx_dog_whine','sfx_uw_creature_cry','sneeze','sfx_breathing_creepy',
    'sfx_demon_breathing_fast'}
_tag=re.compile(r'\[(?:/?(?:title|choice|newtalk|question|event|jitter|sprite|dub|speed|expression)\b)[^\]\r\n]*\]|</?(?:b|i|size|color|pos|u|s|br|sprite|sup|sub|mark|align|voffset|nobr|noparse)\b[^>\r\n]*>|\\n|\{\d+(?:[^}]*)\}')

KO_FONT_ARCHIVE_SHA='c8b3d9861a62ae73c8b1178091401cd79994812437ef386413f6dd54856e60e7'
KO_FONT_ARCHIVE_NAMES={'Galmuri11.ttf':'Locale.ttf','LICENSE.txt':'FONT-LICENSE.txt'}
KO_FONT_HASHES={'Locale.ttf':'e24256f42e43713d2ea086a1e1669d78b968f5b3cc547e5c157f0606ffa5def1',
    'FONT-LICENSE.txt':'86a3ee9495f942f0243f18c103da9faca27adb88142613edb8bb852e56c892c1'}

def h(b): return sha256(b).hexdigest()
def text(b): return b.decode('utf-8-sig')
def fail(msg): raise ValueError(msg)
def pairs(b, name):
    out=[]
    for i,line in enumerate(text(b).splitlines(),1):
        if line.count('\t')!=1: fail(f'{name}:{i} must contain a single tab')
        key,value=line.split('\t')
        if not key or not value.strip() or '\ufffd' in value: fail(f'{name}:{i} invalid key or value')
        out.append((key,value))
    return out

def get_base(source, archive):
    data=archive.read_bytes()
    if h(data)!=BASE_SHA: fail('The published Chinese-v0.4.4 ZIP hash has changed')
    dialogue={p.name for p in (source/'TextAsset').glob('*.txt')}
    if len(dialogue)!=26: fail('Expected 26 baseline dialogue files')
    names=BASE_NAMES|{'TextAsset/'+x for x in dialogue}
    with ZipFile(io.BytesIO(data)) as z:
        if z.testzip() is not None: fail('Invalid Chinese release archive')
        base={name:z.read('DreamCN-v0.4.4/'+name) for name in names}
    for name,b in base.items():
        if name!='Xiaolai-Regular.ttf' and (source/name).read_bytes()!=b: fail(f'Mismatch between tag and release: {name}')
    return base

def validate_locale(code, base, locale):
    wanted={x for x in base if x.startswith('TextAsset/')}
    got={'TextAsset/'+p.name for p in (locale/'TextAsset').glob('*.txt')}
    if wanted!=got: fail(f'{code} dialogue file list differs: missing={wanted-got}, extra={got-wanted}')
    out={}
    for name in sorted(wanted):
        data=(locale/name).read_bytes()
        old=text(base[name]).splitlines()
        new=text(data).splitlines()
        if len(old)!=len(new):fail(f'{code}/{name} physical lines {len(new)} != {len(old)}')
        for i,(x,y) in enumerate(zip(old,new),1):
            if bool(x.strip()) != bool(y.strip()) or _tag.findall(x)!=_tag.findall(y) or '\ufffd' in y:fail(f'{code}/{name}:{i} controls, newlines, or blank line differ')
            m=re.match(r'^([^:：\[<>]{1,45}):\s+', x)
            metadata=(m is not None and (m[1].startswith('- ') or (name=='TextAsset/Cave_Dialogue_DEMO.txt' and i==188 and m[1]=='最终任务') or (name=='TextAsset/7_Dream_Mall_Dialogue.txt' and i==159 and m[1]=='游戏开发') or (name in ('TextAsset/DemoTagsText.txt','TextAsset/DemoTagsText_PT_BR.txt') and i==31 and m[1]=='当前语言')))
            if m and not metadata and not re.match(r'^'+re.escape(m[1])+r':\s+', y):
                fail(f'{code}/{name}:{i} speaker identifier changed: {m[1]}')
        out[name]=data
    ui=(locale/'Interface.tsv').read_bytes()
    orig=pairs(base['Interface.tsv'],'base interface')
    trans=pairs(ui,code+' interface')
    if [k for k,v in orig]!=[k for k,v in trans]: fail(f'{code} Interface.tsv keys or ordering changed')
    for (k, old),(k2,v) in zip(orig,trans):
        if _tag.findall(old)!=_tag.findall(v):fail(f'{code} Interface.tsv tag mismatch: {k}')
    out['Interface.tsv']=ui
    overlay=(locale/'Overlay.tsv').read_bytes()
    rows=pairs(overlay,code+' overlay')
    m=dict(rows)
    if len(m)!=len(rows) or not _OVERLAY<=m.keys() or any(k not in _OVERLAY and (not k.startswith('name.') or not k[5:]) for k in m):
        fail(f'{code} invalid overlay keys (missing {_OVERLAY-m.keys()})')
    if not 1<=len(m['save.word'].encode('utf-16-le'))//2<=6 or '\\n' in m['save.word']:
        fail(f'{code} Saving animation must fit six letter slots')
    out['Overlay.tsv']=overlay
    font=(locale/'Locale.ttf')
    if font.is_file():
        if not (locale/'FONT-LICENSE.txt').is_file():fail(f'{code} font license is missing')
        out['Locale.ttf']=font.read_bytes()
        out['FONT-LICENSE.txt']=(locale/'FONT-LICENSE.txt').read_bytes()
    if code=='ko-KR' and any(k not in out or h(out[k])!=digest for k,digest in KO_FONT_HASHES.items()):
        fail('Korean Galmuri11 font or license is absent or differs from the pinned release')
    # A complete list is tested, not guessed from a Han/Kana subset. Exclude four overlay combining marks
    # stripped by the unchanged runtime and line/control chars, but not CJK speaker tokens.
    from fontTools.ttLib import TTFont
    with TTFont(io.BytesIO(out.get('Locale.ttf',base['Xiaolai-Regular.ttf']))) as ft:
        cmap=ft.getBestCmap()
        chars=set()
        for name,data in out.items():
            if name=='Overlay.tsv' or name=='Interface.tsv':
                vals=[v for _,v in pairs(data,code+'/'+name)]
                chars.update(''.join(vals))
            elif name.startswith('TextAsset/'):
                for line in text(data).splitlines():
                    prefix=re.match(r'^([^\[<:：\r\n]{1,60})[:：][ ]*',line)
                    if prefix:
                        token=' '.join(re.sub(r'[\u0334-\u0338]','',prefix[1]).split()).lower()
                        if 'name.'+token in m or token in dict(trans): line=line[prefix.end():]
                    chars.update(line)
        missing={x for x in chars if x.isprintable() and not 0x334<=ord(x)<=0x338 and ord(x) not in cmap}
        if missing: fail(f'{code} missing {len(missing)} glyph(s): '+''.join(sorted(missing)))
    return out

def build(source, archive, locale_root, locale_codes, out, note):
    base=get_base(source,archive)
    this=Path(__file__).resolve().parent
    generated={}
    for k,v in runtime(source).items():
        newline=v.replace('\r\n','\n').replace('\n','\r\n')
        generated['Runtime/'+k]=newline.encode('utf-8-sig')
    files={'Base/'+k:v for k,v in base.items()}
    files.update(generated)
    menu={'baseline':'Chinese-v0.4.4','baseline_sha256':BASE_SHA,'files':{k:h(v) for k,v in sorted(files.items())},'locales':[]}
    for code in locale_codes:
        if code not in LABELS: fail(f'Unsupported locale ID: {code}')
        translated=validate_locale(code,base,locale_root/code)
        menu['locales'].append({'id':code,'label':LABELS[code],'font':'custom' if 'Locale.ttf' in translated else 'base',
        'files':{k:h(v) for k,v in sorted(translated.items()) if k!='FONT-LICENSE.txt'}})
        files.update({'Locales/'+code+'/'+name:value for name,value in translated.items()})
    files['DreamLanguages.bat']=(this/'DreamLanguages.bat').read_bytes()
    files['LanguageMenu.ps1']=(this/'LanguageMenu.ps1').read_text('utf-8-sig').replace('\n','\r\n').encode('utf-8-sig')
    files['Manifest.json']=(json.dumps(menu,ensure_ascii=False,indent=2)+'\n').encode()
    files['README.txt']=note.read_bytes()
    with ZipFile(out,'x',ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(files.items()):
            zi=ZipInfo(k,date_time=(2026,12,29,0,0,0))
            zi.compress_type=ZIP_DEFLATED
            z.writestr(zi,v)
    with ZipFile(out) as z:
        if z.testzip() is not None or set(z.namelist()) != files.keys():fail('ZIP verification failed')
        for key,payload in files.items():
            if z.read(key)!=payload:fail(f'ZIP content mismatch at {key}')
        if sum(n.lower().endswith('.bat') for n in z.namelist())!=1:fail('There must be a single public BAT')
    print(f'{out}: {len(files)} files, {len(locale_codes)} added locales, SHA256 {h(out.read_bytes())}')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--baseline-zip',type=Path,required=True)
    p.add_argument('--locales',type=Path,required=True)
    p.add_argument('--include',nargs='*',required=True,help='only individually approved and reviewed locales')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--readme',type=Path,required=True)
    args=p.parse_args()
    if len(set(args.include))!=len(args.include):p.error('duplicate locale IDs')
    build(args.base,args.baseline_zip,args.locales,args.include,args.out,args.readme)
if __name__=='__main__': main()
