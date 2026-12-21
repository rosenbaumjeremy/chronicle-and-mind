"""usage: python3 stories/build_track.py <glob> <id-regex> <expected-count> [--inject]
Parses story markdown (## id / ~ nine motifs / ### N. Heading / body / > key point),
validates, appends motifs to motifs.txt, and injects NARRATIVE_OVERRIDES entries."""
import re, json, sys, glob
pat, idre, n_exp = sys.argv[1], sys.argv[2], int(sys.argv[3])
art_key = {'phil':'phil_reason','econ':'econ_markets','fin-':'fin_compounding'}.get(idre[:4], 'hist_republic')
stories, motifs, order = {}, {}, []
for f in sorted(glob.glob(pat)):
    cur = card = None
    for line in open(f, encoding='utf-8').read().split('\n'):
        if line.startswith('## '):
            cur = line[3:].strip(); stories[cur] = []; order.append(cur); card = None
        elif line.startswith('~ ') and cur:
            motifs[cur] = line[2:].split()
        elif line.startswith('### '):
            card = {'heading': line[4:].strip(), 'art': art_key, 'body': '', 'keyPoint': ''}; stories[cur].append(card)
        elif line.startswith('> ') and card is not None:
            card['keyPoint'] = line[2:].strip()
        elif line.strip() and card is not None:
            card['body'] = (card['body'] + ' ' + line.strip()).strip()
names = set(re.findall(r'^      (\w+): (?:\(A\)|_gear)', open('public/index.html', encoding='utf-8').read(), re.M)) | {'lamp', 'gear'}
problems = []
for i, s in stories.items():
    for mm in motifs.get(i, []):
        if mm not in names: problems.append(f'{i}: unknown motif {mm}')
    if not re.fullmatch(idre, i): problems.append(f'unexpected id {i}')
    if len(s) != 9: problems.append(f'{i}: {len(s)} cards')
    if len(motifs.get(i, [])) != 9: problems.append(f'{i}: motif count {len(motifs.get(i, []))}')
    for k, c in enumerate(s, 1):
        if not c['body'] or not c['keyPoint']: problems.append(f'{i} card {k} empty')
        if not c['heading'].startswith(f'{k}. '): problems.append(f'{i} card {k} numbering {c["heading"]}')
print('stories:', len(stories), '(expected', n_exp, ')'); print('\n'.join(problems) or 'structure OK')
if len(stories) != n_exp: problems.append('count')
if '--inject' in sys.argv and not problems:
    p = 'public/index.html'; s = open(p, encoding='utf-8').read()
    head = s.split('const STORIES')[0]
    for i in order: assert f'"{i}":' not in head, f'already injected {i}'
    anchor = "\n    };\n\n    const STORIES = ["
    assert s.count(anchor) == 1
    add = ''.join(",\n      " + json.dumps(i) + ": " + json.dumps(stories[i], ensure_ascii=False, indent=2).replace('\n', '\n      ') for i in order)
    s = s.replace(anchor, add + anchor); open(p, 'w', encoding='utf-8').write(s)
    with open('stories/motifs.txt', 'a', encoding='utf-8') as m:
        for i in order: m.write(f'{i}: {" ".join(motifs[i])}\n')
    print('injected', len(order))
