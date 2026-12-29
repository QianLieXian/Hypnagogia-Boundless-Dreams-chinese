#!/usr/bin/env python3
"""Render a tightly scoped font proof using actual final strings and ZIP fonts."""
from argparse import ArgumentParser
from pathlib import Path
import io, json, re
from zipfile import ZipFile
from PIL import Image,ImageDraw,ImageFont

p=ArgumentParser(description=__doc__)
p.add_argument('package',type=Path)
p.add_argument('out',type=Path)
a=p.parse_args()
with ZipFile(a.package) as z:
    manifest=json.loads(z.read('Manifest.json'))
    sample_locales=[{'id':'zh-CN','label':'简体中文','font':'base'}]+manifest['locales']
    img=Image.new('RGB',(940,94+78*len(sample_locales)),(15,19,26))
    draw=ImageDraw.Draw(img)
    def font(b,sz):return ImageFont.truetype(io.BytesIO(b),sz)
    base=z.read('Base/Xiaolai-Regular.ttf')
    draw.text((22,14),'FONT QA SAMPLE / 字形測試',font=font(base,28),fill=(243,245,247))
    draw.text((24,54),'Not an in-game screenshot / 非遊戲實機截圖',font=font(base,18),fill=(241,202,135))
    markup=re.compile(r'<[^>]*>')
    for i,item in enumerate(sample_locales):
        ident=item['id']
        path='Base/' if ident=='zh-CN' else 'Locales/'+ident+'/'
        b=z.read(path+'Locale.ttf') if item['font']=='custom' else base
        ui=dict(row.split('\t',1) for row in z.read(path+'Interface.tsv').decode('utf-8-sig').splitlines())
        chosen=[ui[k] for k in ('character model gallery','did you know?','saving...')]
        txt='   ·   '.join(markup.sub('',word).replace('\\n',' ').strip() for word in chosen)
        y=90+i*78
        draw.rounded_rectangle((20,y,920,y+68),radius=9,fill=(33,41,55))
        draw.text((34,y+7),item['label']+' / '+ident,font=font(b,17),fill=(154,216,224))
        size=24
        while size>14 and draw.textlength(txt,font=font(b,size))>860:size-=1
        if draw.textlength(txt,font=font(b,size))>860: raise ValueError(ident+' QA line is too wide')
        draw.text((34,y+33),txt,font=font(b,size),fill=(241,246,254))
    img.quantize(colors=64).save(a.out,optimize=True)
