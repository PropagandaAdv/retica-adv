#!/usr/bin/env python3
"""Caroselli Retica LinkedIn: 4 card per post (copertina, problema, soluzione, CTA) x 2 formati. Testi SOLO da caroselli/copy_caroselli.json (verbatim)."""
import os, json, html as H, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_series as B
D = B.D; R = os.path.join(D, '..')
CC = json.load(open(R + '/caroselli/copy_caroselli.json', encoding='utf8'))
FMT = {'4x5': dict(W=1080, H=1350, L=90, T=90, SW=900, SH=1130, mode='v', fs0=72, rows=4),
       '1x1': dict(W=1080, H=1080, L=100, T=100, SW=880, SH=860, mode='s', fs0=60, rows=3)}
T = B.T
TH = dict(B.THEMES)
# temi diversi dalle immagini singole
TH[3] = T(kind='mail', tagA='Email', tagB='Gestionale', ptitle='Gestionale · Ordini clienti',
          doc=T(frm='ordini@cliente-esempio.it', to='ordini@azienda-esempio.it', subj='Ordine cliente',
                cols=['Prodotto','Formato','Q.tà'], gt='1.6fr .9fr .6fr', att='ordine-cliente.pdf',
                rows=[('Mozzarella','250 g','40'),('Pasta fresca','500 g','60'),('Olio extravergine','1 L','24'),('Pomodori pelati','2,5 kg','30')]), warn=None)
TH[4] = T(kind='single', tagA='Fattura estera', tagB='Gestionale', ptitle='Gestionale · Fatture',
          doc=T(company='Supplier Example Ltd', addr='Rotterdam · NL', title='Invoice', num='N° 2024/318',
                cols=['Descrizione','Q.tà','Importo'], gt='1.9fr .5fr 1fr',
                rows=[('Freight service','1','€ 480,00'),('Handling','2','€ 160,00'),('Pallet storage','10','€ 220,00'),('Packaging','4','€ 96,00')]), warn=None)
TH[5] = TH[5]
ARROWB = '<svg viewBox="0 0 30 30"><path d="M5 15h19M16 7l8 8-8 8" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
N = 4

def A_only(th, ps, F):
    """solo il documento di partenza (copertina)"""
    mode = F['mode']; rows = F['rows']; rh = 54 if mode == 'v' else 46; fs = 24 if mode == 'v' else 23
    SA = 800 if mode == 'v' else 660; kind = th['kind']; d = th['doc']; warn = th.get('warn')
    if kind == 'single': A = B.doc_html(d, SA, ps, rows, rh, fs, warn=warn, hl=not ps, pin=(ps and warn is not None))
    elif kind == 'mail': A = B.mail_html(d, SA, ps, min(rows, 3), rh, fs, hl=not ps)
    elif kind == 'fan': A = B.fan_html(th, SA, ps, not ps)
    else:
        pw = (SA - 24) // 2 if mode == 'v' else (SA - 20) // 2
        docs = ''.join(B.doc_html(x, pw, ps, rows, 50, 22, head=True, warn=th['pairwarn'], small=True, pin=(ps and i == 0)) for i, x in enumerate(th['docs']))
        A = f'<div class="pairrow" style="width:{SA}px;gap:{24 if mode=="v" else 20}px">{docs}</div>'
    return f'<div class="scene v m{mode}" style="width:{SA+100 if mode=="v" else 760}px"><div class="slot a" style="padding-top:0;align-self:center">{A}</div></div>'

def dots(i):
    return '<div class="dots cdots">' + ''.join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(N)) + '</div>'

JS = r'''
(async()=>{
 await document.fonts.ready;
 const h=document.querySelector('.h1'); let fs=parseFloat(h.dataset.fs0); const maxl=parseInt(h.dataset.maxl);
 const fit=()=>{h.style.fontSize=fs+'px'; return h.getBoundingClientRect().height <= fs*1.14*maxl+4;};
 while(!fit() && fs>36){fs-=2;}
 const art=document.querySelector('.art'), sc=document.querySelector('.scene');
 if(sc){const bw=art.clientWidth, bh=art.clientHeight; const sw=sc.scrollWidth||sc.offsetWidth, sh=sc.offsetHeight;
  let s=Math.min(bw/sw,bh/sh,1.5)*0.97; sc.style.transform=`scale(${s})`; sc.style.left=((bw-sw*s)/2)+'px'; sc.style.top=((bh-sh*s)/2)+'px'; document.body.dataset.scale=s.toFixed(3);}
 document.body.dataset.ready='1'; document.body.dataset.fs=fs;
})();
'''

def card(p, idx, fmt):
    F = FMT[fmt]; th = TH[p['numero']]; n = p['numero']
    kind = ['cover', 'problema', 'soluzione', 'cta'][idx]
    logo = '<img class="logo" src="../assets/logo-retica-colore.png" alt="Retica">'
    if kind == 'cover':
        txt = p['headline_apertura']; scene = A_only(th, True, F)
        ft = f'{logo}<div class="swipe">{dots(0)}<span class="sw">{ARROWB}</span></div>'; maxl = 4
        ss = B.sentences(txt)
        h1 = ''.join(f'<span class="s{" acc" if k else ""}">{H.escape(s)}</span>{" " if k < len(ss)-1 else ""}' for k, s in enumerate(ss))
        hd = f'<div class="h1" data-fs0="{F["fs0"]}" data-maxl="{maxl}">{h1}</div>'
    elif kind in ('problema', 'soluzione'):
        txt = p['card_problema'] if kind == 'problema' else p['card_soluzione']
        scene = B.scene_html(th, kind == 'problema', F)
        ft = f'{logo}<div class="swipe">{dots(idx)}<span class="sw">{ARROWB}</span></div>'
        cls = '' if kind == 'problema' else ' acc'
        hd = f'<div class="h1 sm" data-fs0="{F["fs0"]-12}" data-maxl="4"><span class="s{cls}">{H.escape(txt)}</span></div>'
    else:
        scene = ''
        ft = f'{logo}{dots(3)}'
        hd = (f'<div class="h1 big" data-fs0="{F["fs0"]+4}" data-maxl="4"><span class="s">{H.escape(p["cta_descrizione"])}</span></div>')
    if kind == 'cta':
        body = (f'<div class="safe" style="left:{F["L"]}px;top:{F["T"]}px;width:{F["SW"]}px;height:{F["SH"]}px">'
                f'<div class="ctamid">{hd}<div class="cta cbtn">Richiedi una demo{B.ARROW}</div></div>'
                f'<div class="ft">{ft}</div><div class="hidden-art art" style="display:none"></div></div>')
    else:
        body = (f'<div class="safe" style="left:{F["L"]}px;top:{F["T"]}px;width:{F["SW"]}px;height:{F["SH"]}px">'
                f'<div class="hd">{hd}</div><div class="art">{scene}</div><div class="ft">{ft}</div></div>')
    stem = f'retica_li_p{n:02d}_{p["slug"]}_carosello_card{idx+1}_{fmt}'
    doc = (f'<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><link rel="stylesheet" href="../series.css"><link rel="stylesheet" href="../caroselli.css"></head>'
           f'<body><div class="canvas c-{fmt}" data-stem="{stem}" data-L="{F["L"]}" data-T="{F["T"]}" data-SW="{F["SW"]}" data-SH="{F["SH"]}">{body}</div><script>{JS}</script></body></html>')
    os.makedirs(D + '/html_car', exist_ok=True)
    open(f'{D}/html_car/{stem}.html', 'w', encoding='utf8').write(doc)
    return stem

if __name__ == '__main__':
    stems = [card(p, i, f) for p in CC['posts'] for f in FMT for i in range(N)]
    json.dump(stems, open(D + '/html_car/_stems.json', 'w')); print(len(stems))
