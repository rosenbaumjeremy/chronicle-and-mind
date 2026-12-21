import re, json, sys, glob
ids_expected = [f'phys-{n}' for n in range(1, 31)]
stories = {}
for f in sorted(glob.glob('stories/physics_[1-5].md')):
    cur = None; card = None
    for line in open(f, encoding='utf-8').read().split('\n'):
        if line.startswith('## '):
            cur = line[3:].strip(); stories[cur] = []; card = None
        elif line.startswith('### '):
            card = {'heading': line[4:].strip(), 'art': 'phys_cosmos', 'body': '', 'keyPoint': ''}
            stories[cur].append(card)
        elif line.startswith('> ') and card is not None:
            card['keyPoint'] = line[2:].strip()
        elif line.strip() and card is not None:
            card['body'] = (card['body'] + ' ' + line.strip()).strip()
problems = []
for i in ids_expected:
    s = stories.get(i)
    if not s: problems.append(f'missing {i}'); continue
    if len(s) != 9: problems.append(f'{i}: {len(s)} cards')
    for n, c in enumerate(s, 1):
        if not c['body'] or not c['keyPoint']: problems.append(f'{i} card {n} empty')
        if not c['heading'].startswith(f'{n}. '): problems.append(f'{i} card {n} heading numbering: {c["heading"]}')
for i in stories:
    if i not in ids_expected: problems.append(f'unexpected {i}')
print('stories:', len(stories)); print('\n'.join(problems) or 'structure OK')
if '--inject' in sys.argv and not problems:
    p = 'public/index.html'; s = open(p, encoding='utf-8').read()
    assert '"phys-1":' not in s.split('const STORIES')[0], 'already injected'
    anchor = "\n    };\n\n    const STORIES = ["
    assert s.count(anchor) == 1
    add = ''.join(",\n      " + json.dumps(i) + ": " + json.dumps(stories[i], ensure_ascii=False, indent=2).replace('\n', '\n      ') for i in ids_expected)
    s = s.replace(anchor, add + anchor)
    open(p, 'w', encoding='utf-8').write(s); print('injected')
