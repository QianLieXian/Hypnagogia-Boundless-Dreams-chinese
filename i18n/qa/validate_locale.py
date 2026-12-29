"""Independent locale structure and glyph QA; no machine translation or patching."""
import argparse
import json
import re
from pathlib import Path
from collections import Counter

TAG = re.compile(r'\[[^\]\r\n]+\]|</?(?:b|i|color|size|sprite|pos|u|s|alpha|line-height|voffset|br|mark|font|align|nobr|space|indent|link|noparse|sup|sub|cspace|mspace|width)(?:=[^>\r\n]+)?>',re.I)
SPEAKER = re.compile(r'^([^:]{1,60}):(?= )')
HAN = re.compile(r'[\u3400-\u9fff]')
def lines(p): return p.read_text(encoding='utf-8-sig').splitlines()
def strip_tags(s): return TAG.sub('',s)
def parse_ui(p):
    out=[]
    for n,s in enumerate(lines(p),1):
        if not s.strip(): continue
        if '\t' not in s: raise ValueError(f'{p.name}:{n}: missing TSV separator')
        out.append(s.split('\t',1))
    return out
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('base',type=Path)
    ap.add_argument('locale',type=Path)
    ap.add_argument('--font',type=Path,action='append',default=[])
    args=ap.parse_args()
    base,loc=args.base,args.locale
    errors=[]; warnings=[]; glyphs=set(); count=Counter()
    orig={p.name:p for p in (base/'TextAsset').glob('*.txt')}
    target={p.name:p for p in (loc/'TextAsset').glob('*.txt')}
    errors.extend('Missing TextAsset: '+k for k in sorted(orig.keys()-target.keys()))
    errors.extend('Unexpected TextAsset: '+k for k in sorted(target.keys()-orig.keys()))
    for k,p in sorted(orig.items()):
        if k not in target: continue
        a,z=lines(p),lines(target[k])
        count['files']+=1
        if len(a)!=len(z): errors.append(f'{k}: {len(a)} source lines vs {len(z)} output');continue
        for i,(s,t) in enumerate(zip(a,z),1):
            count['lines']+=1
            name=f'{k}:{i}'
            if not s.strip() and t.strip(): errors.append(name+' changed blank line')
            if s.strip() and not t.strip(): errors.append(name+' missing content')
            st,tt=TAG.findall(s),TAG.findall(t)
            if st!=tt: errors.append(f'{name} control mismatch: {st} != {tt}')
            if s.startswith('[choice]'):count['choices']+=1
            count['jumps']+=s.count('[newtalk ')
            count['events']+=s.count('[event=')
            # Speaker-like prefixes may occur in comments; report separately.
            sp,tp=SPEAKER.match(s),SPEAKER.match(t)
            if sp and not HAN.search(sp.group(1)) and not s.startswith(('-', '#')) and (not tp or sp.group(1)!=tp.group(1)):
                warnings.append(name+' speaker prefix changed: '+sp.group(1))
            sv,tv=strip_tags(s).strip(),strip_tags(t).strip()
            if sv and HAN.search(sv):
                count['source_visible_han']+=1
                if sv==tv:count['unchanged_han']+=1;warnings.append(name+' source Han text unchanged')
                if loc.name in ('ko-KR','ru-RU','es-ES','fr-FR','de-DE','pt-BR','tr-TR') and HAN.search(tv):
                    warnings.append(name+' Han remains')
            glyphs.update(c for c in tv if c.isprintable())
    try:
        a,z=parse_ui(base/'Interface.tsv'),parse_ui(loc/'Interface.tsv')
        if len(a)!=len(z):errors.append(f'Interface count {len(a)} != {len(z)}')
        if Counter(k for k,v in z)!=Counter(k for k,v in a):errors.append('UI key multiplicity differs')
        for i,((k,s),(lk,t)) in enumerate(zip(a,z),1):
            count['ui']+=1; name=f'Interface.tsv:{i}'
            if k!=lk: errors.append(name+' key differs')
            if not t.strip():errors.append(name+' empty')
            if TAG.findall(s)!=TAG.findall(t):errors.append(name+' rich tags changed')
            if s.count('\\n')!=t.count('\\n'):warnings.append(name+' encoded newline count differs')
            if HAN.search(s) and s==t: warnings.append(name+' Han source unchanged');count['unchanged_ui_han']+=1
            glyphs.update(c for c in strip_tags(t.replace('\\n',' ')) if c.isprintable())
    except Exception as e:errors.append('Interface: '+str(e))
    if args.font:
        from fontTools.ttLib import TTFont
        cmap=set()
        for f in args.font:
            with TTFont(f) as font: cmap.update(font.getBestCmap())
        missing=sorted(c for c in glyphs if ord(c) not in cmap and not 0x334<=ord(c)<=0x338)
        if missing:errors.append('missing font glyphs: '+repr(''.join(missing)))
        count['glyphs']=len(glyphs);count['missing_glyphs']=len(missing)
    print(json.dumps({'locale':str(loc),'counts':dict(count),'errors':errors,'warnings':warnings},ensure_ascii=False,indent=2))
    return bool(errors)
if __name__=='__main__': raise SystemExit(main())
