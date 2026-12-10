#!/usr/bin/env python3
"""Template parametrico serie Retica LinkedIn. Legge ../copy_master.json (testi approvati, copiati verbatim)
e genera un HTML per versione x formato in html/. I testi di headline/sottotitolo/CTA arrivano SOLO dal JSON."""
import os, re, json, html as H
D = os.path.dirname(os.path.abspath(__file__))
CM = json.load(open(os.path.join(D, '..', 'copy_master.json'), encoding='utf8'))
CHECK = '<svg viewBox="0 0 26 26"><circle cx="13" cy="13" r="12" fill="#00b163"/><path d="M7.5 13.5l3.6 3.6 7.4-7.6" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
WARN = '<svg viewBox="0 0 26 26"><path d="M13 2.5l11.5 20h-23z" fill="#ff8a73" stroke="#B8412A" stroke-width="1.6" stroke-linejoin="round"/><path d="M13 10v6" stroke="#222438" stroke-width="2.6" stroke-linecap="round"/><circle cx="13" cy="19.3" r="1.6" fill="#222438"/></svg>'
ARROW = '<svg viewBox="0 0 30 30"><path d="M5 15h19M16 7l8 8-8 8" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
PIN = '<div class="pin"><svg viewBox="0 0 28 28"><path d="M14 5v11" stroke="#222438" stroke-width="3.6" stroke-linecap="round"/><circle cx="14" cy="22" r="2.4" fill="#222438"/></svg></div>'
HLC = ['hl-lilla', 'hl-azzurro', 'hl-ciano']
FMT = {'4x5': dict(W=1080, H=1350, L=90, T=90, SW=900, SH=1130, mode='v', fs0=68, sub=30, rows=4),
       '1x1': dict(W=1080, H=1080, L=100, T=100, SW=880, SH=860, mode='s', fs0=58, sub=26, rows=3)}

# ---------------- dati documento (fittizi, nessun claim) ----------------
def T(**k): return k
THEMES = {
 1: T(kind='single', tagA='DDT', tagB='Gestionale', ptitle='Gestionale · Carico merce',
      doc=T(company='Trasporti Esempio Srl', addr='Via Roma 12 · Modena', title='Documento di trasporto', num='N° 1042 · 12/03',
            cols=['Articolo','Codice','Q.tà'], gt='1.9fr 1fr .6fr',
            rows=[('Pallet EPAL 80×120','PL-8012','24'),('Cartone doppia onda','CT-2210','120'),('Film estensibile','FL-0500','36'),('Nastro adesivo 50 mm','NA-5050','72')]), warn=None),
 2: T(kind='single', tagA='Dichiarazione doganale', tagB='Gestionale', ptitle='Gestionale · Bolle doganali',
      doc=T(company='Esempio Import Srl', addr='Porto di Genova', title='Dichiarazione doganale', num='MRN 24IT0017',
            cols=['Merce','Origine','Peso'], gt='1.9fr .8fr .8fr',
            rows=[('Componenti auto','TR','420 kg'),('Ricambi macchina','DE','310 kg'),('Tessuti tecnici','CN','180 kg'),('Imballi in legno','PL','95 kg')]), warn=1),
 3: T(kind='mail', tagA='Email', tagB='Gestionale', ptitle='Gestionale · Ordini di trasporto',
      doc=T(frm='ordini@cliente-esempio.it', to='ordini@trasporti-esempio.it', subj='Ordine di trasporto',
            cols=['Ritiro','Consegna','Colli'], gt='1fr 1fr .5fr', att='ordine-trasporto.pdf',
            rows=[('Parma','Milano','12'),('Reggio E.','Torino','8'),('Modena','Bologna','20'),('Mantova','Verona','5')]), warn=None),
 4: T(kind='single', tagA='Fattura', tagB='Gestionale', ptitle='Gestionale · Fatture',
      doc=T(company='Fornitore Esempio Srl', addr='Via Verdi 5 · Reggio Emilia', title='Fattura', num='N° 2024/318',
            cols=['Descrizione','Q.tà','Importo'], gt='1.9fr .5fr 1fr',
            rows=[('Servizio di trasporto','1','€ 480,00'),('Movimentazione merce','2','€ 160,00'),('Stoccaggio pallet','10','€ 220,00'),('Imballaggi','4','€ 96,00')]), warn=None),
 5: T(kind='single', tagA='Ordine cliente', tagB='Gestionale', ptitle='Gestionale · Ordini clienti',
      doc=T(company='Ristorante Esempio', addr='Via Po 3 · Parma', title='Ordine cliente', num='N° 5531',
            cols=['Prodotto','Formato','Q.tà'], gt='1.7fr .9fr .6fr',
            rows=[('Mozzarella','250 g','40'),('Pasta fresca','500 g','60'),('Olio extravergine','1 L','24'),('Pomodori pelati','2,5 kg','30')]), warn=None),
 6: T(kind='fan', tagA='DDT · Ordine · Fattura', tagB='Gestionale', ptitle='Gestionale · Documenti',
      minis=[('DDT','N° 1042',[('Pallet','24'),('Cartone','120'),('Film','36')]),('Ordine','N° 7731',[('Pallet','24'),('Cartone','120'),('Film','36')]),('Fattura','N° 318',[('Trasporto','€ 480'),('Pallet','€ 220'),('Film','€ 96')])],
      doc=T(cols=['Documento','Numero'], gt='1.7fr 1fr', rows=[('DDT','1042'),('Ordine','7731'),('Fattura','2024/318'),('Ordine','7732')]), warn=None),
 7: T(kind='pair', tagA='DDT · Ordine', tagB='Gestionale', ptitle='Gestionale · Confronto',
      docs=[T(title='DDT', num='N° 1042', cols=['Articolo','Q.tà'], gt='1.8fr .6fr', rows=[('Pallet EPAL','24'),('Cartone onda','118'),('Film estensib.','36'),('Nastro adesivo','72')]),
            T(title='Ordine', num='N° 7731', cols=['Articolo','Q.tà'], gt='1.8fr .6fr', rows=[('Pallet EPAL','24'),('Cartone onda','120'),('Film estensib.','36'),('Nastro adesivo','72')])],
      doc=T(cols=['Articolo','DDT','Ordine'], gt='1.7fr .6fr .7fr', rows=[('Pallet EPAL','24','24'),('Cartone onda','118','120'),('Film estensib.','36','36'),('Nastro adesivo','72','72')]), warn=1, pairwarn=1),
 8: T(kind='pair', tagA='Ordine · Listino', tagB='Gestionale', ptitle='Gestionale · Controllo prezzi',
      docs=[T(title='Ordine', num='N° 5531', cols=['Articolo','Prezzo'], gt='1.6fr .8fr', rows=[('Mozzarella','€ 6,20'),('Pasta fresca','€ 2,45'),('Olio EVO','€ 7,90'),('Pomodori pelati','€ 3,10')]),
            T(title='Listino', num='2024', cols=['Articolo','Prezzo'], gt='1.6fr .8fr', rows=[('Mozzarella','€ 5,80'),('Pasta fresca','€ 2,45'),('Olio EVO','€ 7,90'),('Pomodori pelati','€ 3,10')])],
      doc=T(cols=['Articolo','Ordine','Listino'], gt='1.7fr .8fr .8fr', rows=[('Mozzarella','€ 6,20','€ 5,80'),('Pasta fresca','€ 2,45','€ 2,45'),('Olio EVO','€ 7,90','€ 7,90'),('Pomodori pelati','€ 3,10','€ 3,10')]), warn=0, pairwarn=0),
 9: T(kind='single', tagA='Listino', tagB='Gestionale', ptitle='Gestionale · Listini',
      doc=T(company='Fornitore Esempio Srl', addr='Via Verdi 5 · Reggio Emilia', title='Listino', num='2024',
            cols=['Articolo','Unità','Prezzo'], gt='1.8fr .8fr .9fr',
            rows=[('Olio extravergine','L','€ 7,90'),('Pasta fresca','colli','€ 24,00'),('Tubo corrugato','m','€ 1,80'),('Pomodori pelati','pz','€ 3,10')]), warn=1,
      panelrows=[('Olio extravergine','pz','€ 7,90'),('Pasta fresca','pz','€ 2,00'),('Tubo corrugato','pz','€ 1,80'),('Pomodori pelati','pz','€ 3,10')]),
}

def doc_html(d, w, ps, rows, rh, fs, head=True, warn=None, hl=False, pin=False, small=False):
    r = d['rows'][:rows]
    gt = d['gt']; n = len(d['cols'])
    def cell(i, c, ci):
        t = H.escape(c)
        if hl: t = f'<span class="hl {HLC[ci % 3]}">{t}</span>'
        cur = '<i class="cursor"></i>' if (ps and i == COPY and ci == n - 1) else ''
        return f'<span>{t}{cur}</span>'
    rws = ''
    for i, row in enumerate(r):
        cls = 'row' + (' copying' if (ps and i == COPY and warn != i) else '') + (' warn' if ((ps or small) and warn == i) else '')
        rws += f'<div class="{cls}">' + ''.join(cell(i, c, ci) for ci, c in enumerate(row)) + '</div>'
    band = ''.join(f'<span>{H.escape(c)}</span>' for c in d['cols'])
    if head and 'company' in d:
        hd = f'<div class="head"><div><b>{H.escape(d["company"])}</b><small>{H.escape(d["addr"])}</small></div><div class="r"><b>{H.escape(d["title"])}</b><span class="num">{H.escape(d["num"])}</span></div></div>'
    else:
        hd = f'<div class="head"><div><b>{H.escape(d["title"])}</b></div><div class="r"><span class="num">{H.escape(d["num"])}</span></div></div>'
    cl = 'ddt sm' if small else 'ddt'
    return (f'<div class="obj" style="width:{w}px"><div class="{cl}" style="width:{w}px;--gt:{gt};--rh:{rh}px;--fs:{fs}px">{hd}'
            f'<div class="band">{band}</div>{rws}</div>{PIN if pin else ""}</div>')

COPY = 1
def mail_html(d, w, ps, rows, rh, fs, **k):
    n = len(d['cols']); r = d['rows'][:rows]
    rws = ''
    for i, row in enumerate(r):
        cls = 'row' + (' copying' if (ps and i == COPY) else '')
        cells = ''
        for ci, c in enumerate(row):
            t = H.escape(c)
            if k.get('hl'): t = f'<span class="hl {HLC[ci % 3]}">{t}</span>'
            cur = '<i class="cursor"></i>' if (ps and i == COPY and ci == n - 1) else ''
            cells += f'<span>{t}{cur}</span>'
        rws += f'<div class="{cls}">{cells}</div>'
    band = ''.join(f'<span>{H.escape(c)}</span>' for c in d['cols'])
    clip = '<svg viewBox="0 0 24 24"><path d="M7 3h7l5 5v13H7z" fill="#fff" stroke="#2F5FD0" stroke-width="2" stroke-linejoin="round"/><path d="M14 3v5h5" fill="none" stroke="#2F5FD0" stroke-width="2"/></svg>'
    return (f'<div class="obj" style="width:{w}px"><div class="ddt mail" style="width:{w}px;--gt:{d["gt"]};--rh:{rh}px;--fs:{fs}px">'
            f'<div class="mbar"><span class="d3"><i></i><i></i><i></i></span>Posta in arrivo</div>'
            f'<div class="mh"><div><small>Da</small><b>{H.escape(d["frm"])}</b></div><div><small>A</small><span>{H.escape(d["to"])}</span></div><div><small>Oggetto</small><b>{H.escape(d["subj"])}</b></div></div>'
            f'<div class="band" style="margin:0 22px">{band}</div>{rws}'
            f'<div class="att">{clip}{H.escape(d["att"])}</div></div></div>')

def panel_html(th, title, cols, gt, rows, state, w, rh, fs):
    """state: 'empty' | 'ok' ; warn: indice riga anomalia (solo se ok)"""
    r = rows[:len(rows)]
    trs = ''
    for i, row in enumerate(r):
        if state == 'empty':
            cells = ''.join(f'<span><i class="empty" style="width:{[70,55,40][ci%3]}%"></i></span>' for ci in range(len(cols)))
            trs += f'<div class="tr">{cells}</div>'
        else:
            isw = th.get('warn') == i and th['kind'] in ('pair', 'single')
            ic = WARN if isw else CHECK
            cells = f'<span class="v">{ic}{H.escape(row[0])}</span>' + ''.join(f'<span><b>{H.escape(c)}</b></span>' for c in row[1:])
            trs += f'<div class="tr {"warn" if isw else "new"}">{cells}</div>'
    th_ = ''.join(f'<span>{H.escape(c)}</span>' for c in cols)
    return (f'<div class="obj" style="width:{w}px"><div class="erp" style="width:{w}px;--gt:{gt};--rh:{rh}px;--fs:{fs}px">'
            f'<div class="bar"><span class="l"><span class="dots"><i></i><i></i><i></i></span>{H.escape(title)}</span></div>'
            f'<div class="body"><div class="th">{th_}</div>{trs}</div></div></div>')

def fan_html(th, w, ps, hl):
    # tre mini-documenti ventagliati
    out = ''; mw = int(w * 0.315)
    xs = [0, (w - mw) / 2, w - mw]; rots = [-3, 1.2, 3.4]; ys = [18, 0, 24]
    for i, (name, num, lines) in enumerate(th['minis']):
        ls = ''
        for j, (a, b) in enumerate(lines):
            cp = ' copying' if (ps and i == 0 and j == 1) else ''
            ta = f'<span class="hlw {HLC[j%3]}">{a}</span>' if hl else a
            ls += f'<div class="ln{cp}"><span>{ta}</span><span>{b}</span></div>'
        out += (f'<div class="mini" style="left:{xs[i]:.0f}px;top:{ys[i]+34}px;width:{mw}px;transform:rotate({rots[i]}deg);z-index:{i+1}">'
                f'<div class="t">{name}<small>{num}</small></div><div class="band2"></div>{ls}</div>')
    return f'<div class="obj fan" style="width:{w}px;height:{int(mw*1.0)+70}px">{out}</div>'

def scene_html(th, ps, F):
    mode = F['mode']; rows = F['rows']
    big = True
    rh = 54 if mode == 'v' else 46; fs = 24 if mode == 'v' else 23
    SA = 800 if mode == 'v' else 660   # slot A (documento)
    SB = SA
    kind = th['kind']; d = th['doc']
    warn = th.get('warn')
    hl = not ps
    if kind == 'single':
        A = doc_html(d, SA, ps, rows, rh, fs, warn=warn, hl=hl, pin=(ps and warn is not None))
    elif kind == 'mail':
        A = mail_html(d, SA, ps, min(rows,3), rh, fs, hl=hl)
    elif kind == 'fan':
        A = fan_html(th, SA, ps, hl)
    else:  # pair
        pw = (SA - 24) // 2 if mode == 'v' else (SA - 20) // 2
        pwarn = th['pairwarn']
        docs = ''.join(doc_html(x, pw, ps, rows, 50 if big else 46, 22 if big else 21, head=True, warn=pwarn, small=True, pin=(ps and i == 0)) for i, x in enumerate(th['docs']))
        A = f'<div class="pairrow" style="width:{SA}px;gap:{24 if mode=='v' else 20}px">{docs}</div>'
    # pannello
    if kind == 'pair':
        prow = d['rows'][:rows]
    elif kind == 'single' and 'panelrows' in th:
        prow = th['panelrows'][:rows]
    else:
        prow = (d['rows'][:rows] if kind != 'fan' else d['rows'][:rows])
    th2 = dict(th); th2['warn'] = warn if kind in ('pair', 'single') else None
    cols = d['cols']; gt = d['gt']
    if kind == 'single' and 'panelrows' in th: pass
    P = panel_html(th2, th['ptitle'], cols, gt, prow, 'empty' if ps else 'ok', SB, rh, fs)
    tagA = f'<span class="tag light grp-tag">{H.escape(th["tagA"])}</span>' if kind != 'single' else ''
    tagB = ''
    badge = '<div class="badge sc2"><img src="../assets/retica-icona.png" alt=""></div>'
    if big:
        return (f'<div class="scene v m{mode}" style="width:{(max(SA,SB)+100) if mode=='v' else 880}px">'
                f'<div class="slot a">{tagA}{A}</div><div class="conn-v">{"" if ps else "<i class=dv></i>"}{badge}</div>'
                f'<div class="slot b">{tagB}{P}</div></div>')
    return (f'<div class="scene h"><div class="slot a">{tagA}{A}</div><div class="conn-h">{"" if ps else "<i class=dh></i>"}{badge}</div>'
            f'<div class="slot b">{tagB}{P}</div></div>')

def sentences(t):
    return [s for s in re.split(r'(?<=[.?!])\s+', t.strip()) if s]

JS = r'''
(async()=>{
 await document.fonts.ready;
 const h=document.querySelector('.h1'), cv=document.querySelector('.canvas');
 let fs=parseFloat(h.dataset.fs0);
 const fit=()=>{h.style.fontSize=fs+'px'; return h.getBoundingClientRect().height <= fs*1.12*3+4;};
 while(!fit() && fs>40){fs-=2;}
 const art=document.querySelector('.art'), sc=document.querySelector('.scene');
 const bw=art.clientWidth, bh=art.clientHeight;
 const sw=sc.scrollWidth||sc.offsetWidth, sh=sc.offsetHeight;
 let s=Math.min(bw/sw,bh/sh,1.25);
 sc.style.transform=`scale(${s})`;
 sc.style.left=((bw-sw*s)/2)+'px'; sc.style.top=((bh-sh*s)/2)+'px';
 document.body.dataset.ready='1'; document.body.dataset.scale=s.toFixed(3); document.body.dataset.fs=fs;
})();
'''

def page(num, ver, fmt):
    p = [x for x in CM['posts'] if x['numero'] == num][0]; v = p['versioni'][ver]; F = FMT[fmt]
    th = THEMES[num]; ps = ver == 'problema-soluzione'
    ss = sentences(v['headline_immagine'])
    if len(ss) == 1: h1 = f'<span class="s">{H.escape(ss[0])}</span>'
    else:
        h1 = ''
        for i, s in enumerate(ss):
            sep = ' ' if i < len(ss) - 1 else ''
            h1 += f'<span class="s{" acc" if i > 0 else ""}">{H.escape(s)}</span>{sep}'
    sub = f'<div class="sub" style="font-size:{F["sub"]}px">{H.escape(v["sottotitolo_immagine"])}</div>' if v['sottotitolo_immagine'] else ''
    body = (f'<div class="safe" style="left:{F["L"]}px;top:{F["T"]}px;width:{F["SW"]}px;height:{F["SH"]}px">'
            f'<div class="hd"><div class="h1" data-fs0="{F["fs0"]}">{h1}</div>{sub}</div>'
            f'<div class="art">{scene_html(th, ps, F)}</div>'
            f'<div class="ft"><img class="logo" src="../assets/logo-retica-colore.png" alt="Retica"><div class="cta">{H.escape(v["cta_immagine"])}{ARROW}</div></div></div>')
    stem = f'retica_li_p{num:02d}_{p["slug"]}_{ver}_{fmt}'
    doc = (f'<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><link rel="stylesheet" href="../series.css"></head>'
           f'<body><div class="canvas c-{fmt}" data-stem="{stem}" data-L="{F["L"]}" data-T="{F["T"]}" data-SW="{F["SW"]}" data-SH="{F["SH"]}">{body}</div><script>{JS}</script></body></html>')
    open(os.path.join(D, 'html', stem + '.html'), 'w', encoding='utf8').write(doc)
    return stem

if __name__ == '__main__':
    os.makedirs(os.path.join(D, 'html'), exist_ok=True)
    stems = [page(p['numero'], ver, fmt) for p in CM['posts'] for ver in p['versioni'] for fmt in FMT]
    json.dump(stems, open(os.path.join(D, 'html', '_stems.json'), 'w'))
    print(len(stems), 'html')
