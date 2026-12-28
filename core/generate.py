"""Stage a selected roster. Usage: python -m core.generate mac [id ...]"""
from pathlib import Path
import argparse
import json
from .catalog import ROOT, discover
from . import export
from species import Pet

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target',choices=['mac','windows'])
    parser.add_argument('ids',nargs='*')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    pets=discover(selected=args.ids or None)
    if args.target=='mac':
        output=args.output or ROOT/'work/mac'
        if (output/'Resources').exists() and any((output/'Resources').iterdir()):
            parser.error('Use a fresh output folder to prevent stale resources')
        export.mac(pets,output/'Resources')
    else:
        work=ROOT/'work/windows'
        files,schemes=export.windows(pets,work)
        roster=[{k:v for k,v in p.items() if k not in ('clips','source')} for p in pets]
        data=dict(pets=roster,default=export.default(pets),schemes=schemes,roam_default=Pet.roam,
                  cursor_pounce_default=Pet.cursor_pounce,
                  files={k:v.name for k,v in files.items()})
        (work/'catalog.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    print('Roster:', ', '.join(p['id'] for p in pets))

if __name__=='__main__':
    main()
