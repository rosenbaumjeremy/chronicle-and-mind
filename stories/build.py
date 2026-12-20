import re, json, sys, glob
ids_expected = """pavlov-classical-conditioning dunning-kruger-effect bystander-effect zeigarnik-effect halo-effect confirmation-bias availability-heuristic sunk-cost-fallacy pygmalion-effect curse-of-knowledge winners-curse curse-of-dimensionality paradox-of-choice hedonic-treadmill asch-conformity-experiments milgram-obedience-studies skinner-operant-conditioning loftus-misinformation-effect festinger-cognitive-dissonance psych-23 psych-24 psych-25 psych-26 psych-27 psych-28 psych-29 psych-30""".split()
stories = {}
for f in sorted(glob.glob('stories/psychology_[1-4].md')):
    cur = None; card = None
    for line in open(f, encoding='utf-8').read().split('\n'):
        if line.startswith('## '):
            cur = line[3:].strip(); stories[cur] = []; card = None
        elif line.startswith('### '):
            card = {'heading': line[4:].strip(), 'art': 'bias_lens', 'body': '', 'keyPoint': ''}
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
    assert "'psych-23':" not in s and "'pavlov-classical-conditioning':" not in s.split('const STORIES')[0], 'already injected'
    anchor = "\n    };\n\n    const STORIES = ["
    assert s.count(anchor) == 1
    add = ''.join(",\n      " + json.dumps(i) + ": " + json.dumps(stories[i], ensure_ascii=False, indent=2).replace('\n', '\n      ') for i in ids_expected)
    s = s.replace(anchor, add + anchor)
    open(p, 'w', encoding='utf-8').write(s); print('injected')
