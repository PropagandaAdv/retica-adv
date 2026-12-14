#!/usr/bin/env python3
"""Downscale PNG caroselli, PDF per carosello, mockup feed (html) """
import glob, os, json, html as H
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CC = json.load(open(R + '/caroselli/copy_caroselli.json', encoding='utf8'))
os.makedirs(R + '/caroselli/png', exist_ok=True); os.makedirs(R + '/caroselli/pdf', exist_ok=True)
for f in sorted(glob.glob(R + '/caroselli/_tmp/hires/*@2x.png')):
    im = Image.open(f).convert('RGB'); im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    im.save(R + '/caroselli/png/' + os.path.basename(f).replace('@2x', ''), optimize=True)
for p in CC['posts']:
    for fmt in ('4x5', '1x1'):
        base = f'retica_li_p{p["numero"]:02d}_{p["slug"]}_carosello'
        ims = [Image.open(f'{R}/caroselli/png/{base}_card{i}_{fmt}.png').convert('RGB') for i in range(1, 5)]
        ims[0].save(f'{R}/caroselli/pdf/{base}_{fmt}.pdf', save_all=True, append_images=ims[1:], resolution=100.0)
# mockup feed html
def trunc(t, n=150):
    t = ' '.join(t.split())
    return (t, False) if len(t) <= n else (t[:n].rsplit(' ', 1)[0].rstrip(',.;:— '), True)
os.makedirs(R + '/sorgenti/html_car', exist_ok=True); stems = []
for p in CC['posts']:
    full = p['descrizione_post'] + ' ' + p['cta_descrizione']; cut, tr = trunc(full)
    for fmt in ('4x5', '1x1'):
        card = f'retica_li_p{p["numero"]:02d}_{p["slug"]}_carosello_card1_{fmt}'; ms = f'retica_li_p{p["numero"]:02d}_{p["slug"]}_carosello_{fmt}_mockup-feed'
        body = (f'<div class="stage mobile"><div class="device"><div class="notch"><i></i></div><div class="post w-m"><div class="ph"><div class="av"><img src="../assets/retica-icona.png"></div><div class="t"><b>Retica</b><small>Sponsorizzato</small></div><span class="x">···</span></div>'
                f'<div class="desc">{H.escape(cut)}{"… <span class=more>altro</span>" if tr else ""}</div>'
                f'<div style="position:relative"><img class="img" src="../../caroselli/png/{card}.png"><span style="position:absolute;right:10px;bottom:10px;background:rgba(0,0,0,.65);color:#fff;font-size:12px;font-weight:600;padding:3px 9px;border-radius:999px">1 / 4</span></div>'
                f'<div class="bar"><div class="d">retica.ai</div><span class="btn">Richiedi demo</span></div><div class="react"><span>Mi piace</span><span>Commenta</span><span>Diffondi</span><span>Invia</span></div></div></div></div>')
        open(f'{R}/sorgenti/html/{ms}.html', 'w', encoding='utf8').write(f'<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><link rel="stylesheet" href="../mockup.css"></head><body>{body}</body></html>')
        stems.append(ms)
json.dump(stems, open(R + '/sorgenti/html/_mock_stems.json', 'w'))
print(len(stems))
