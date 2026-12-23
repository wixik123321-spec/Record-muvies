"""python3 fake.py → build/fake.json: прикидка таймингов по тексту, пока нет голоса (для проверки кадров)."""
import json, re, sys
sys.path.insert(0, '../../real_shorts')
P = json.load(open('script.json')); t = .12; items = {}; cap = []
for it in P['items']:
    s = re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', it['text']); a = t; hl = False
    for w in s.split():
        if w == '—': cap[-1]['w'] += ' —'; t += .12; continue
        if w.startswith('*') or w.startswith('«*'): hl = True
        c = w.replace('*', ''); d = .1 + .062 * len(c); cap.append({'w': c, 's': round(t, 3), 'e': round(t + d - .03, 3), 'hl': hl, 'line': it['id'], 'who': 'narr'}); t += d + (.22 if c[-1] in '.!?' else .1 if c[-1] in ',:' else 0)
        if re.search(r'\*[.,!?:»]*$', w): hl = False
    items[it['id']] = {'s': round(a, 3), 'e': round(t - .2, 3)}; t += .25
json.dump({'items': items, 'cap': cap, 'dur': round(t + 1, 2), 'lines': {}}, open('build/fake.json', 'w'), ensure_ascii=False); print(t); print({k: round(v['s'], 1) for k, v in items.items()})
