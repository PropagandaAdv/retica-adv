#!/usr/bin/env python3
import json, os, re, glob
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CM = json.load(open(R + '/copy_master.json', encoding='utf8'))
def lum(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]; return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def cr(a, b):
    la, lb = lum(a), lum(b); a, b = max(la, lb), min(la, lb); return (a + .05) / (b + .05)
# contrasti (colori reali dal CSS: sfondo canvas piu' scuro ~#e7ecfc)
CONTR = {'headline navy #222438 su #e7ecfc': cr('#222438', '#e7ecfc'), 'accento blu #2F5FD0 su #e7ecfc': cr('#2F5FD0', '#e7ecfc'),
         'sottotitolo #2d3050 su #e7ecfc': cr('#2d3050', '#e7ecfc'), 'CTA bianco su #2F5FD0': cr('#ffffff', '#2F5FD0'),
         'tag navy su corallo #ff8a73': cr('#222438', '#ff8a73'), 'testo doc #222438 su bianco': cr('#222438', '#ffffff')}
errs = []; rows = []
for p in CM['posts']:
    for ver, v in p['versioni'].items():
        for fmt, (w, h) in (('4x5', (1080, 1350)), ('1x1', (1080, 1080))):
            stem = f'retica_li_p{p["numero"]:02d}_{p["slug"]}_{ver}_{fmt}'
            ok = True; msg = []
            if not re.fullmatch(r'[a-z0-9_\-]+', stem): ok = False; msg.append('nome file non valido')
            png = f'{R}/grafiche/{stem}.png'
            if not os.path.exists(png): ok = False; msg.append('PNG mancante')
            else:
                if Image.open(png).size != (w, h): ok = False; msg.append(f'dimensioni {Image.open(png).size}')
            if not os.path.exists(f'{R}/mockup-feed/{stem}_mockup-feed.png'): ok = False; msg.append('mockup mancante')
            q = json.load(open(f'{R}/_tmp/qa/{stem}.json', encoding='utf8'))
            norm = lambda t: ' '.join(t.split())
            for k, exp in (('headline', v['headline_immagine']), ('sub', v['sottotitolo_immagine']), ('cta', v['cta_immagine'])):
                if q[k] != norm(exp): ok = False; msg.append(f'{k} diverso: {q[k]!r} != {exp!r}')
            if q['issues']: ok = False; msg += q['issues']
            if q['h1lines'] > 3: ok = False; msg.append('headline >3 righe')
            if re.search(r'\d+\s*/\s*100|CONSIGLIATA', open(f'{R}/sorgenti/html/{stem}.html', encoding='utf8').read(), re.I): ok = False; msg.append('nota interna in grafica')
            rows.append(dict(stem=stem, ok=ok, msg=msg, fs=q['fs'], lines=q['h1lines'], scale=q['scale']))
            if not ok: errs.append((stem, msg))
# riscontro "headline docx descrizioni" vs "docx testi" gia' fatto in confronto_docx.json
cf = json.load(open(R + '/confronto_docx.json', encoding='utf8'))
json.dump(dict(contrasti={k: round(x, 2) for k, x in CONTR.items()}, righe=rows, errori=len(errs)), open(R + '/_tmp/qa_report.json', 'w'), ensure_ascii=False, indent=1)
print('contrasti:', {k: round(x, 2) for k, x in CONTR.items()})
print('file controllati:', len(rows), 'errori:', len(errs))
for s, m in errs: print(' -', s, m)
extra = sorted(set(os.listdir(R + '/grafiche')) - {r['stem'] + '.png' for r in rows} - {'hires'}); print('file extra in grafiche:', extra)
