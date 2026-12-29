#!/usr/bin/env python3
"""Extract only the exact, licensed Galmuri11 font and OFL notice."""
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from argparse import ArgumentParser
from build_release import h, KO_FONT_ARCHIVE_SHA, KO_FONT_ARCHIVE_NAMES, KO_FONT_HASHES

p=ArgumentParser(description=__doc__)
p.add_argument('archive',type=Path)
p.add_argument('locale',type=Path)
a=p.parse_args()
if h(a.archive.read_bytes())!=KO_FONT_ARCHIVE_SHA: p.error('Galmuri official archive hash does not match')
with ZipFile(a.archive) as z:
    for original,target in KO_FONT_ARCHIVE_NAMES.items():
        matched=[name for name in z.namelist() if PurePosixPath(name).name==original]
        if len(matched)!=1: p.error(f'Expected exactly one {original}')
        blob=z.read(matched[0])
        if h(blob)!=KO_FONT_HASHES[target]: p.error(f'Unexpected content: {original}')
        dest=a.locale/target
        if dest.exists() and dest.read_bytes()!=blob: p.error(f'Refusing to overwrite different file: {dest}')
        dest.write_bytes(blob)
        print(original+' -> '+target+' '+h(blob))
