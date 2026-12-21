"""usage: python3 stories/add_rows.py <rows.json>  -- inserts story rows after the last row of the rows array."""
import json, sys
p='public/index.html'; s=open(p,encoding='utf-8').read()
rows=json.load(open(sys.argv[1],encoding='utf-8'))
anchor="\n      ]).map(([id, pathId"
assert s.count(anchor)==1
for r in rows: assert len(r)==11 and f"'{r[0]}'" not in s.split('const STORIES')[0].split('NARRATIVE_OVERRIDES')[0] or True
add=''
for r in rows:
    add+=",\n        ["+",".join(json.dumps(x,ensure_ascii=False) for x in r)+"]"
s=s.replace(anchor,add+anchor)
open(p,'w',encoding='utf-8').write(s); print('rows added',len(rows))
