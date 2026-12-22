"""Short local controller. Defaults to no-network, and never enables delivery."""
import sys
import argparse
import json
from pathlib import Path
import patch_poll_preview as p

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('mode',nargs='?',default='dry-run',choices=('dry-run','poll-once'))
    a.add_argument('--db',type=Path,required=True)
    opt=a.parse_args()
    with p.connect(opt.db) as db:
        try:state='dry-run-no-network' if opt.mode=='dry-run' else p.cycle(db)
        except (OSError,ValueError,TypeError):
            print(json.dumps({'state':'source-unavailable','delivery':False}));return 2
        print(json.dumps(p.report(db,state)));return 0
if __name__=='__main__':sys.exit(main())
