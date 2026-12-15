"""Trace a marker to teams and candidate PDF pages, without copying passages."""
from pathlib import Path
import argparse,json
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('marker',help='e.g. S.task, R.figure_readout or B.memo')
ap.add_argument('--problem',choices=list('ABCDEFYZ'))
ap.add_argument('--year');ap.add_argument('--award',choices=list('OFM'),default='O')
ap.add_argument('--absent',action='store_true')
ap.add_argument('--index',type=Path,default=Path(__file__).resolve().parents[1]/'references'/'papers.jsonl')
args=ap.parse_args()
records=[json.loads(x) for x in args.index.read_text().splitlines()]
if not any(args.marker in r['evidence'] for r in records):ap.error('unknown marker')
group=[r for r in records if r['award']==args.award and (r['mode']=='zh-structure')==args.marker.startswith('ZH.') and (r['year']==args.year if args.year else r['year']!='2021') and (not args.problem or args.problem==r['problem'])]
if args.marker.startswith('S.method_before_'):group=[r for r in group if args.marker.replace('method_before_','both_') in r['evidence']]
hits=[r for r in group if args.marker in r['evidence']]
print(args.marker,len(hits),'/',len(group),'matches')
for r in group:
    pages=r['evidence'].get(args.marker,[])
    if bool(pages)!=args.absent:print(r['id'],','.join(map(str,pages)) or 'no match')
