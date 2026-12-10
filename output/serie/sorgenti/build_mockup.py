#!/usr/bin/env python3
"""Mockup feed LinkedIn (cornice generica, senza logo LinkedIn). Una anteprima per ogni grafica; testo = descrizione approvata troncata ~150 caratteri."""
import os, json, html as H
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(D, '..')
CM = json.load(open(os.path.join(R, 'copy_master.json'), encoding='utf8'))
def trunc(t, n=150):
    t = ' '.join(t.split())
    if len(t) <= n: return t, False
    return t[:n].rsplit(' ', 1)[0].rstrip(',.;:— '), True
os.makedirs(os.path.join(D, 'html'), exist_ok=True)
stems = []
for p in CM['posts']:
    for ver, v in p['versioni'].items():
        full = v['descrizione_post'] + ' ' + v['cta_descrizione']
        cut, tr = trunc(full)
        for fmt in ('4x5', '1x1'):
            stem = f'retica_li_p{p["numero"]:02d}_{p["slug"]}_{ver}_{fmt}'
            ms = stem + '_mockup-feed'
            body = (f'<div class="stage mobile"><div class="device"><div class="notch"><i></i></div>'
                    f'<div class="post w-m"><div class="ph"><div class="av"><img src="../assets/retica-icona.png"></div><div class="t"><b>Retica</b><small>Sponsorizzato</small></div><span class="x">···</span></div>'
                    f'<div class="desc" data-full="{H.escape(full)}">{H.escape(cut)}{"… <span class=more>altro</span>" if tr else ""}</div>'
                    f'<img class="img" src="../../grafiche/{stem}.png">'
                    f'<div class="bar"><div class="d">retica.ai</div><span class="btn">Richiedi demo</span></div>'
                    f'<div class="react"><span>Mi piace</span><span>Commenta</span><span>Diffondi</span><span>Invia</span></div></div></div></div>')
            open(os.path.join(D, 'html', ms + '.html'), 'w', encoding='utf8').write(
                f'<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><link rel="stylesheet" href="../mockup.css"></head><body>{body}</body></html>')
            stems.append(ms)
json.dump(stems, open(os.path.join(D, 'html', '_mock_stems.json'), 'w')); print(len(stems))
