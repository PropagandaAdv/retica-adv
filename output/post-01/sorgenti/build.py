#!/usr/bin/env python3
"""Genera gli HTML del Post 1 dai componenti. Per i post 2-9: copia, cambia testi/dati in DATA e le funzioni di scena."""
import os
D = os.path.dirname(os.path.abspath(__file__))

CHECK = '<svg viewBox="0 0 26 26"><circle cx="13" cy="13" r="12" fill="#00b163"/><path d="M7.5 13.5l3.6 3.6 7.4-7.6" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ARROW = '<svg viewBox="0 0 30 30"><path d="M5 15h19M16 7l8 8-8 8" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

# ---- dati d'esempio (fittizi) ----
DATA = dict(
    azienda="Trasporti Esempio Srl", via="Via Roma 12 · Modena", titolo="Documento di trasporto",
    num="N° 1042 · 12/03", dest="Magazzini Verdi Spa",
    righe=[("Pallet EPAL 80×120","PL-8012","24"),("Cartone doppia onda","CT-2210","120"),
           ("Film estensibile 500 mm","FL-0500","36"),("Nastro adesivo 50 mm","NA-5050","72")],
)

# ---- SAFE ZONE LinkedIn (linee guida agenzia) ----
# single 1200x1200: 120 su tutti i lati | carosello documento/PDF 1080x1350: 90 lati+sopra, 130 sotto
SAFE = {"li-single": dict(w=1200, h=1200, top=120, right=120, bottom=120, left=120),
        "li-doc":    dict(w=1080, h=1350, top=90,  right=90,  bottom=130, left=90)}
def fit(body, preset, design_box, design_w=1080, design_h=1350):
    """Inserisce il layout disegnato su design_box=(x0,y0,x1,y1) dentro la safe zone del preset (scala uniforme, centrato)."""
    z = SAFE[preset]; x0,y0,x1,y1 = design_box
    bw, bh = z["w"]-z["left"]-z["right"], z["h"]-z["top"]-z["bottom"]
    sc = min(bw/(x1-x0), bh/(y1-y0))
    tx = z["left"] + (bw-(x1-x0)*sc)/2 - x0*sc; ty = z["top"] + (bh-(y1-y0)*sc)/2 - y0*sc
    return f'<div style="position:absolute;left:0;top:0;width:{design_w}px;height:{design_h}px;transform-origin:0 0;transform:translate({tx:.2f}px,{ty:.2f}px) scale({sc:.4f})">{body}</div>'

def page(cls, body, extra_css=""):
    return f'''<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><link rel="stylesheet" href="base.css">
<style>{extra_css}</style></head><body><div class="canvas {cls}">{body}</div></body></html>'''

def ddt(cols=3, rows=None, hl=False, copying=None, cursor_row=None, w=740, extra="", foot=True):
    rows = rows or DATA["righe"]
    g = "cols3" if cols == 3 else "cols2"
    def cell(i, r):
        a, b, c = r
        cur = '<i class="cursor"></i>' if cursor_row == i else ''
        if hl:
            a = f'<span class="hl hl-lilla">{a}</span>'; b = f'<span class="hl hl-azzurro">{b}</span>'; c = f'<span class="hl hl-ciano">{c}</span>'
        else:
            a, b, c = a, b, c
        if cols == 3: return f'<span>{a}</span><span>{b}</span><span>{c}{cur}</span>'
        return f'<span>{a}</span><span>{c}{cur}</span>'
    rws = "".join(f'<div class="row{" copying" if copying==i else ""}">{cell(i,r)}</div>' for i, r in enumerate(rows))
    band = '<span>Articolo</span><span>Codice</span><span>Q.tà</span>' if cols == 3 else '<span>Articolo</span><span>Q.tà</span>'
    n1 = f'<span class="num {"hl-rosa" if hl else ""}">{DATA["num"]}</span>'
    d = DATA["dest"]
    if hl: d = f'<span class="hl hl-viola">{d}</span>'
    return f'''<div class="ddt {g}" style="width:{w}px;{extra}">
<div class="head"><div><b>{DATA["azienda"]}</b><small>{DATA["via"]}</small></div><div class="r"><b>{DATA["titolo"]}</b>{n1}</div></div>
<div class="band">{band}</div>{rws}
{"<div class=foot><span>Destinatario: "+d+"</span></div>" if foot else ""}</div>'''

def erp(cols=3, w=780, filled=True, title="Gestionale · Carico merce", status=True, extra="", meta_on=True, rows=None):
    g = "cols3" if cols == 3 else "cols2"
    th = '<span>Articolo</span><span>Codice</span><span>Q.tà</span>' if cols == 3 else '<span>Articolo</span><span>Q.tà</span>'
    trs = ""
    for a, b, c in (rows or DATA["righe"]):
        if filled:
            v = f'<span class="v">{CHECK}{a}</span><span>{b}</span><span><b>{c}</b></span>' if cols == 3 else f'<span class="v">{CHECK}{a}</span><span><b>{c}</b></span>'
        else:
            v = '<span><i class="empty"></i></span><span><i class="empty" style="width:60%"></i></span><span><i class="empty" style="width:40%"></i></span>' if cols == 3 else '<span><i class="empty"></i></span><span><i class="empty" style="width:40%"></i></span>'
        trs += f'<div class="tr {"new" if filled else ""}">{v}</div>'
    st = f'<span class="st">{CHECK.replace("26","20")}Importato</span>' if status else ''
    meta = f'<div class="meta"><span>DDT <b>1042</b></span><span>Data <b>12/03</b></span><span>Dest. <b>Magazzini Verdi</b></span></div>' if filled and w > 700 and meta_on else ''
    return f'''<div class="erp {g}" style="width:{w}px;{extra}"><div class="bar"><span class="l"><span class="dots"><i></i><i></i><i></i></span>{title}</span>{st}</div>
<div class="body">{meta}<div class="th">{th}</div>{trs}</div></div>'''

def logo(extra=""): return f'<img class="logo abs" style="{extra}" src="assets/logo-retica-colore.png" alt="Retica">'
def cta(text="Richiedi una demo", extra=""): return f'<div class="cta abs" style="{extra}">{text}{ARROW}</div>'

# ============ OPZIONE A — 4:5 ============
def a_4x5():
    body = f'''
<div class="h1 abs" style="left:60px;top:56px;width:960px;font-size:64px">DDT inseriti a mano?<br><em>Retica li legge per te.</em></div>
<div class="tag coral abs" style="left:60px;top:218px">Oggi: tutto a mano</div>
<div class="ddt-wrap" style="left:60px;top:284px;width:740px;transform:rotate(-1.6deg);--rh:50px">
  <div class="ddt-back" style="transform:translate(14px,14px) rotate(2deg)"></div>{ddt(3, copying=1, cursor_row=1, w=740, foot=False)}
</div>
<div class="flow-line" style="left:645px;top:768px;height:46px"></div>
<div class="abs" style="left:629px;top:812px;border-left:19px solid transparent;border-right:19px solid transparent;border-top:22px solid var(--blue)"></div>
<div class="badge" style="left:597px;top:676px"><img src="assets/retica-icona.png"></div>
<div class="chip hl-lilla abs" style="left:400px;top:700px;transform:rotate(-4deg)">N° 1042</div>
<div class="chip hl-azzurro abs" style="left:740px;top:690px;transform:rotate(3deg)">Codice</div>
<div class="chip hl-ciano abs" style="left:790px;top:748px;transform:rotate(-2deg)">Q.tà 24</div>
<div class="tag blue abs" style="left:220px;top:772px">Con Retica: in automatico</div>
{erp(3, w=800, meta_on=False, extra="position:absolute;left:220px;top:836px;--rh:50px")}
<img class="logo abs" style="left:60px;top:1229px" src="assets/logo-retica-colore.png" alt="Retica">
{cta("Richiedi una demo","right:60px;top:1206px")}
'''
    return page("c-4x5", body)

# ============ OPZIONE A — 1:1 ============
SHORT = [("Pallet EPAL","PL-8012","24"),("Cartone onda","CT-2210","120"),("Film estensibile","FL-0500","36"),("Nastro adesivo","NA-5050","72")]
def a_1x1():
    body = f'''
<div class="h1 abs" style="left:60px;top:62px;width:960px;font-size:60px">DDT inseriti a mano?<br><em>Retica li legge per te.</em></div>
<div class="tag coral abs" style="left:60px;top:250px">Oggi: tutto a mano</div>
<div class="ddt-wrap" style="left:74px;top:320px;width:450px;transform:rotate(-1.6deg);--rh:70px;--fs:25px">
  <div class="ddt-back" style="transform:translate(12px,12px) rotate(2deg)"></div>{ddt(2, rows=SHORT, copying=1, cursor_row=1, w=450, foot=False)}
</div>
<div class="tag blue abs" style="left:570px;top:250px">Con Retica: in automatico</div>
{erp(2, w=450, rows=SHORT, title="Gestionale", meta_on=False, extra="position:absolute;left:570px;top:320px;--rh:70px;--fs:25px")}
<div class="badge" style="left:492px;top:494px"><img src="assets/retica-icona.png"></div>
<img class="logo abs" style="left:60px;top:959px" src="assets/logo-retica-colore.png" alt="Retica">
{cta("Richiedi una demo","right:60px;top:936px")}
'''
    return page("c-li", fit(body, "li-single", (60,60,1020,1020), 1080, 1080))

# ============ OPZIONE B — carosello ============
def top(n):
    return f'<img class="logo abs" style="left:60px;top:60px" src="assets/logo-retica-colore.png" alt="Retica"><div class="tag light abs" style="right:60px;top:60px">{n} / 4</div>'
def bottom(n, swipe=True):
    dots = '<div class="dots abs" style="left:60px;top:1252px">' + "".join(f'<i class="{"on" if i==n else ""}"></i>' for i in range(1,5)) + '</div>'
    sw = f'<div class="tag navy abs" style="right:60px;top:1226px;height:64px;font-size:24px;padding:0 28px">Scorri {ARROW.replace("30","24").replace("#fff","#fff")}</div>' if swipe else ''
    return dots + sw

def card(n):
    H = lambda l1,l2: f'<div class="h1 abs" style="left:60px;top:150px;width:960px;font-size:78px">{l1}<br>{l2}</div>'
    if n == 1:
        body = top(1) + H('DDT inseriti','<em class="coral-ink" style="color:#B8412A">a mano?</em>') + f'''
<div class="micro abs" style="left:60px;top:346px;width:960px">Ogni riga, ogni codice, ogni quantità: ricopiati uno a uno.</div>
<div class="tag coral abs" style="left:60px;top:424px">Trascrizione a mano</div>
<div class="ddt-wrap" style="left:78px;top:496px;width:860px;transform:rotate(-1.2deg);--rh:54px">
 <div class="ddt-back" style="transform:translate(16px,16px) rotate(2deg)"></div>
 <div class="ddt-back" style="transform:translate(-8px,26px) rotate(-1.4deg);opacity:.6"></div>{ddt(3, copying=1, cursor_row=1, w=860, foot=False)}</div>
<div class="abs clip" style="left:60px;top:960px;width:960px;height:262px;overflow:hidden">
 {erp(3, w=960, filled=False, title="Gestionale · Carico merce", status=False, extra="position:absolute;left:0;top:0;--rh:54px")}
 <div class="abs" style="left:0;right:0;bottom:0;height:140px;background:linear-gradient(180deg,rgba(232,237,252,0),#e9edfc)"></div></div>''' + bottom(1)
    if n == 2:
        body = top(2) + H('Retica <em>legge</em>','il documento.') + f'''
<div class="ddt-wrap" style="left:90px;top:470px;width:900px;--rh:62px;--fs:26px">{ddt(3, w=900, foot=False)}
 <div class="abs" style="left:-20px;right:-20px;top:150px;height:130px;background:linear-gradient(180deg,rgba(71,120,229,0),rgba(71,120,229,.28));border-bottom:6px solid var(--blue);border-radius:6px"></div>
 <div class="abs" style="left:-24px;top:-24px;width:70px;height:70px;border-left:8px solid var(--blue);border-top:8px solid var(--blue);border-radius:18px 0 0 0"></div>
 <div class="abs" style="right:-24px;top:-24px;width:70px;height:70px;border-right:8px solid var(--blue);border-top:8px solid var(--blue);border-radius:0 18px 0 0"></div>
 <div class="abs" style="left:-24px;bottom:-24px;width:70px;height:70px;border-left:8px solid var(--blue);border-bottom:8px solid var(--blue);border-radius:0 0 0 18px"></div>
 <div class="abs" style="right:-24px;bottom:-24px;width:70px;height:70px;border-right:8px solid var(--blue);border-bottom:8px solid var(--blue);border-radius:0 0 18px 0"></div>
</div>
<div class="badge" style="left:850px;top:340px"><img src="assets/retica-icona.png"></div>
<div class="tag light abs" style="left:90px;top:956px;gap:8px;color:var(--ok-ink)">{CHECK.replace('<svg','<svg width="26" height="26"')} Riconosciuto: DDT</div>
<div class="micro abs" style="left:60px;top:1080px;width:960px">Qualunque sia il layout del documento: testi, tabelle e righe articolo.</div>''' + bottom(2)
    if n == 3:
        body = top(3) + H('Estrae i dati,','<em>campo per campo.</em>') + f'''
<div class="ddt-wrap" style="left:60px;top:430px;width:960px;--rh:62px;--fs:26px">{ddt(3, hl=True, w=960)}</div>
<div class="abs" style="left:60px;top:940px;width:960px;display:flex;flex-wrap:wrap;gap:14px">
 <span class="chip hl-rosa">N° DDT</span><span class="chip hl-lilla">Articolo</span><span class="chip hl-azzurro">Codice</span><span class="chip hl-ciano">Quantità</span><span class="chip hl-viola">Destinatario</span></div>
<div class="micro abs" style="left:60px;top:1080px;width:960px">Testi e tabelle diventano dati strutturati, pronti da usare.</div>''' + bottom(3)
    if n == 4:
        dash = lambda x: f'<div class="abs" style="left:{x}px;top:410px;width:70px;height:6px;background:repeating-linear-gradient(90deg,var(--blue) 0 14px,transparent 14px 26px)"></div>'
        body = top(4) + H('Dati pronti nel','<em>tuo gestionale.</em>') + f'''
<div class="tag light abs" style="left:60px;top:392px">DDT</div>{dash(150)}
<div class="tag blue abs" style="left:240px;top:392px">Retica</div>{dash(366)}
<div class="tag navy abs" style="left:456px;top:392px">Gestionale</div>
{erp(3, w=960, extra="position:absolute;left:60px;top:476px;--rh:52px")}
<div class="abs" style="left:60px;top:930px;display:flex;gap:14px;align-items:center"><span class="tag light" style="background:transparent;box-shadow:none;padding:0 8px 0 0;font-family:var(--f-body);font-weight:700">Esporta in</span><span class="chip hl-lilla">CSV</span><span class="chip hl-azzurro">XML</span><span class="chip hl-ciano">JSON</span></div>
<div class="micro abs" style="left:60px;top:1030px;width:960px">Pensato per il gestionale che usi già.</div>
<div class="dots abs" style="left:60px;top:1136px">''' + "".join(f'<i class="{"on" if i==4 else ""}"></i>' for i in range(1,5)) + f'''</div>
{cta("Richiedi una demo sui tuoi DDT","left:60px;top:1206px")}'''
    return page("c-doc", fit(body, "li-doc", (60,60,1020,1290)))

if __name__ == "__main__":
    out = {"A-1x1": a_1x1()}
    for i in range(1, 5): out[f"B-card-0{i}"] = card(i)
    for k, v in out.items():
        open(os.path.join(D, k + ".html"), "w", encoding="utf8").write(v)
    print("ok", list(out))
