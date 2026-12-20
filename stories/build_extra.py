import re, json, sys
expected = {'stanford-prison-experiment': 7, 'kahneman-two-systems': 6, 'ebbinghaus-forgetting-curve': 6}
art = {'stanford-prison-experiment': 'spe_1', 'kahneman-two-systems': 'kah_1', 'ebbinghaus-forgetting-curve': 'ebb_4'}
first = {'stanford-prison-experiment': 3, 'kahneman-two-systems': 4, 'ebbinghaus-forgetting-curve': 4}
out = {}; cur = None; card = None
for line in open('stories/psychology_5.md', encoding='utf-8').read().split('\n'):
    if line.startswith('## '): cur = line[3:].strip(); out[cur] = []; card = None
    elif line.startswith('### '):
        card = {'heading': line[4:].strip(), 'art': art[cur], 'body': '', 'keyPoint': ''}; out[cur].append(card)
    elif line.startswith('> ') and card is not None: card['keyPoint'] = line[2:].strip()
    elif line.strip() and card is not None: card['body'] = (card['body'] + ' ' + line.strip()).strip()
problems = []
for k, n in expected.items():
    s = out.get(k, [])
    if len(s) != n: problems.append(f'{k}: {len(s)} cards')
    for i, c in enumerate(s):
        if not c['heading'].startswith(f'{first[k] + i}. '): problems.append(f'{k} heading {c["heading"]}')
        if not c['body'] or not c['keyPoint']: problems.append(f'{k} card {i} empty')
print('\n'.join(problems) or 'structure OK')
if '--inject' in sys.argv and not problems:
    p = 'public/index.html'; s = open(p, encoding='utf-8').read()
    assert 'EXTRA_SLIDES' not in s
    anchor = "    // Ensure every earlier story (Nero, Cleopatra, Cuba, Stanford, Kahneman, Ebbinghaus) also has 9 full narrative paragraphs"
    assert s.count(anchor) == 1
    block = ("    // Hand-written cards that continue the first few flagship cards (their interactive cards are kept)\n"
             "    const EXTRA_SLIDES = " + json.dumps(out, ensure_ascii=False, indent=2).replace('\n', '\n    ') + ";\n"
             "    STORIES.forEach(story => {\n"
             "      if (EXTRA_SLIDES[story.id]) { story.slides.push(...EXTRA_SLIDES[story.id]); story.duration = '6 min'; }\n"
             "    });\n\n")
    s = s.replace(anchor, block + anchor); open(p, 'w', encoding='utf-8').write(s); print('injected')
