import re, json, sys
p='public/index.html'; s=open(p,encoding='utf-8').read()
names=set(re.findall(r'^      (\w+): \(A?\) ?=>|^      (\w+): _gear', s, re.M))
names={a or b for a,b in names}
names|={'lamp'}
cm={}; bad=[]
for line in open('stories/motifs.txt',encoding='utf-8'):
    if not line.strip(): continue
    i,rest=line.split(':',1); m=rest.split()
    if len(m)!=9: bad.append(f'{i}: {len(m)} motifs')
    for x in m:
        if x not in names: bad.append(f'{i}: unknown motif {x}')
    cm[i.strip()]=m
print('stories with motifs:',len(cm)); print('\n'.join(bad) or 'motifs OK')
if bad: sys.exit(1)
block='/*CARD_MOTIFS_START*/\n    const CARD_MOTIFS = '+json.dumps({k:' '.join(v) for k,v in cm.items()},indent=1)+';\n    /*CARD_MOTIFS_END*/'
if '/*CARD_MOTIFS_START*/' in s:
    s=re.sub(r'/\*CARD_MOTIFS_START\*/.*?/\*CARD_MOTIFS_END\*/',lambda m:block,s,flags=re.S)
else:
    anchor='    function assignCardArt() {'
    assert s.count(anchor)==1
    s=s.replace(anchor,'    '+block+'\n\n'+anchor)
    old="          const motif = pickMotif(sl, used, i, si);"
    assert s.count(old)==1
    s=s.replace(old,"          const fixed = CARD_MOTIFS[story.id] && CARD_MOTIFS[story.id].split(' ')[i];\n          const motif = (fixed && MOTIFS[fixed]) ? fixed : pickMotif(sl, used, i, si);")
open(p,'w',encoding='utf-8').write(s); print('written')
