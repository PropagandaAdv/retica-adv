#!/usr/bin/env python3
"""Retica – immagini singole LinkedIn (4:5 e 1:1). Genera gli HTML da copy_master.json.
Uso: python3 generate.py [ID ...] [--old]   (--old = testi del 9/12, solo per la calibrazione)"""
import json, os, sys, html

D = os.path.dirname(os.path.abspath(__file__))
CHECK = '<svg viewBox="0 0 26 26"><circle cx="13" cy="13" r="12" fill="#00b163"/><path d="M7.5 13.5l3.6 3.6 7.4-7.6" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
WARN = '<svg viewBox="0 0 26 26"><path d="M13 2.5L25 23.5H1z" fill="#ff8a73" stroke="#b8412a" stroke-width="2" stroke-linejoin="round"/><path d="M13 9.5v7" stroke="#b8412a" stroke-width="2.6" stroke-linecap="round"/><circle cx="13" cy="20" r="1.5" fill="#b8412a"/></svg>'
ARROW = '<svg viewBox="0 0 30 30"><path d="M5 15h19M16 7l8 8-8 8" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

BOTTOM = 1113      # bordo basso della scena (fisso, come nelle grafiche approvate)
GAP = 46           # distanza tra fine testata e inizio scena
HEAD_TOP, LINE_H, SUB_GAP, SUB_LH = 90, 75, 22, 39   # misure testata a 1080x1350
HNAT = 727         # altezza naturale scena doc+gestionale


def esc(s):
    return html.escape(s, quote=False)


def hl(cls, txt):
    return f'<span class="hl hl-{cls}">{txt}</span>'


# ------------------------------------------------------------------ componenti
def doc(x, w, h, d, mode, extra=""):
    """d: dict con azienda, via, titolo, num, cols(band), rows, grid"""
    g = f'grid-template-columns:{d["grid"]};gap:10px'
    rows = ""
    for i, r in enumerate(d["rows"]):
        cells = []
        for j, c in enumerate(r):
            c = esc(c)
            if mode == "hl":
                c = hl(("lilla", "azzurro", "ciano")[j] if len(r) == 3 else ("lilla", "ciano")[j], c)
            cur = '<i class="cursor"></i>' if mode == "copy" and i == d.get("copy") and j == len(r) - 1 else ""
            cells.append(f"<span>{c}{cur}</span>")
        cls = " copying" if mode == "copy" and i == d.get("copy") else ""
        rows += f'<div class="row{cls}" style="{g}">{"".join(cells)}</div>'
    band = "".join(f"<span>{esc(c)}</span>" for c in d["cols"])
    return f'''<div class="doc" style="left:{x}px;top:0;width:{w}px;height:{h}px;{extra}">
<div class="hd"><div><b>{esc(d["azienda"])}</b><small>{esc(d["via"])}</small></div><div class="r"><b>{esc(d["titolo"])}</b><span class="num">{esc(d["num"])}</span></div></div>
<div class="band" style="{g}">{band}</div>{rows}</div>'''


def erp(x, y, w, h, e, mode):
    g = f'grid-template-columns:{e["grid"]};gap:10px'
    th = "".join(f"<span>{esc(c)}</span>" for c in e["cols"])
    trs = ""
    for i, r in enumerate(e["rows"]):
        if mode == "empty":
            ws = e.get("empty_w", ["100%", "55%", "40%"])
            v = "".join(f'<span><i class="empty" style="width:{ws[j]}"></i></span>' for j in range(len(r)))
            trs += f'<div class="tr" style="{g}">{v}</div>'
        else:
            warn = e.get("warn") == i
            cells = []
            for j, c in enumerate(r):
                c = esc(c)
                if j == 0:
                    c = f'<span class="v">{WARN if warn else CHECK}{c}</span>'
                elif j == len(r) - 1 or e.get("bold_all"):
                    c = f"<span><b>{c}</b></span>"
                else:
                    c = f"<span>{c}</span>"
                cells.append(c)
            trs += f'<div class="tr {"warn" if warn else "new"}" style="{g}">{"".join(cells)}</div>'
    return f'''<div class="erp" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="bar"><span class="dots"><i></i><i></i><i></i></span>{esc(e["title"])}</div>
<div class="body"><div class="th" style="{g}">{th}</div>{trs}</div></div>'''


def badge(cx, top):
    return f'<div class="badge" style="left:{cx-40}px;top:{top}px"><img src="assets/retica-icona.png"></div>'


# ------------------------------------------------------------------ scene
# F = formato: "45" (1080x1350) | "11" (1080x1080). In 1:1 le due schede sono sfalsate (offset x ~2,65x) e le righe sono 3.
OFF = {"45": 1.0, "11": 2.65}


def scene_docerp(sc, mode, F, part="all"):
    d, e = sc["doc"], sc["erp"]
    S = mode == "S"
    o = 41.5 * OFF[F]
    n = 4 if F == "45" else 3
    d = dict(d, rows=d["rows"][:n]); e = dict(e, rows=e["rows"][:n])
    dh = 331 if F == "45" else 286
    ey = 430 if F == "45" else 386
    eh = 297 if F == "45" else 253
    body = doc(round(540 - o - 330.5), 661, dh, d, "hl" if S else "copy")
    if sc.get("alert"):
        body += f'<div class="alert" style="left:{round(540-o+109)}px;top:-13px">!</div>'
    if part == "doc":
        return body, dh
    if part == "erp":
        return erp(round(540 + o - 330), 0, 660, eh, e, "filled" if S else "empty"), eh
    body += badge(540, dh - 5)
    body += erp(round(540 + o - 330), ey, 660, eh, e, "filled" if S else "empty")
    return body, ey + eh


def scene_email(sc, mode, F, part="all"):
    m, e = sc["mail"], sc["erp"]
    S = mode == "S"
    o = 38 * OFF[F]
    n = 3 if F == "45" else 3
    ne = 4 if F == "45" else 3
    g = f'grid-template-columns:{m["grid"]};gap:10px'
    rows = ""
    for i, r in enumerate(m["rows"][:n]):
        cells = []
        for j, c in enumerate(r):
            c = esc(c)
            if S:
                c = hl(("lilla", "azzurro", "ciano")[j], c)
            cur = '<i class="cursor"></i>' if (not S) and i == m["copy"] and j == len(r) - 1 else ""
            cells.append(f"<span>{c}{cur}</span>")
        cls = " copying" if (not S) and i == m["copy"] else ""
        rows += f'<div class="mrow{cls}" style="{g}">{"".join(cells)}</div>'
    band = "".join(f"<span>{esc(c)}</span>" for c in m["cols"])
    mh = 330 if F == "45" else 330
    mail = f'''<div class="tag" style="left:{round(540-o-304)+14}px;top:-26px;height:36px;font-size:17px">Email</div>
<div class="mail" style="left:{round(540-o-304)}px;top:0;width:608px;height:{mh}px"><div class="tb"><span class="dots"><i></i><i></i><i></i></span>Posta in arrivo</div>
<div class="meta"><div><span class="k">DA</span>{esc(m["da"])}</div><div><span class="k">A</span>{esc(m["a"])}</div><div><span class="k">OGGETTO</span>{esc(m["oggetto"])}</div></div>
<div class="mband" style="{g}">{band}</div>{rows}
<div class="att"><svg viewBox="0 0 16 20"><path d="M2 1h8l4 4v14H2z" fill="none" stroke="#2F5FD0" stroke-width="1.8" stroke-linejoin="round"/></svg>{esc(m["att"])}</div></div>'''
    e2 = dict(e, rows=e["rows"][:ne])
    eh = 273 if F == "45" else 273 - 41
    if part == "doc":
        return mail, mh
    if part == "erp":
        return erp(round(540 + o - 304), 0, 608, eh, e2, "filled" if S else "empty").replace('class="erp"', 'class="erp c41"'), eh
    erp_html = erp(round(540 + o - 304), 420, 608, eh, e2, "filled" if S else "empty").replace('class="erp"', 'class="erp c41"')
    return mail + badge(540, 322) + erp_html, 420 + eh


def scene_compare(sc, mode, F, part="all"):
    cards, e = sc["cards"], sc["erp"]
    o = 44 * OFF[F]
    n = 4 if F == "45" else 3
    out = ""
    xs = [round(540 - o - 353 + 0), round(540 - o + 18 - 0)]
    cw, gap = 343, 21
    left0 = round(540 - o - (2 * cw + gap) / 2)
    ch = 266 if F == "45" else 222
    for k, c in enumerate(cards):
        x = left0 + k * (cw + gap)
        g = "grid-template-columns:1fr auto"
        rows = ""
        for i, r in enumerate(c["rows"][:n]):
            warn = " warnrow" if i == e["warn"] else ""
            rows += f'<div class="crow{warn}" style="{g}"><span>{esc(r[0])}</span><span>{esc(r[1])}</span></div>'
        out += f'''<div class="ccard" style="left:{x}px;top:0;width:{cw}px;height:{ch}px"><div class="chd"><span>{esc(c["t"])}</span><span class="n">{esc(c["n"])}</span></div>
<div class="cband"><span>ARTICOLO</span><span>Q.TÀ</span></div>{rows}</div>'''
    out += f'<div class="tag" style="left:{left0+17}px;top:-30px;height:40px;font-size:19px">DDT · Ordine</div>'
    ey = 370 if F == "45" else 326
    eh = 318 if F == "45" else 270
    if part == "doc":
        return out, ch
    if part == "erp":
        ey_save, ey = ey, 0
    else:
        out += badge(540, ey - 107)
    g = "grid-template-columns:1fr 130px 130px;gap:10px"
    th = "".join(f"<span>{esc(c)}</span>" for c in e["cols"])
    trs = ""
    for i, r in enumerate(e["rows"][:n]):
        warn = i == e["warn"]
        trs += f'''<div class="tr {"warn" if warn else "new"}" style="{g}"><span class="v">{WARN if warn else CHECK}{esc(r[0])}</span><span>{esc(r[1])}</span><span>{esc(r[2])}</span></div>'''
    out += f'''<div class="erp c48" style="left:{round(540+o-353)}px;top:{ey}px;width:706px;height:{eh}px"><div class="bar"><span class="dots"><i></i><i></i><i></i></span>{esc(e["title"])}</div>
<div class="body"><div class="th" style="{g}">{th}</div>{trs}</div></div>'''
    return out, ey + eh


# ------------------------------------------------------------------ pagina
def page(rec, F="45"):
    parts, sub = rec["head"], rec["sub"]
    hh = "".join(f'<span class="p{" b" if i else ""}">{esc(p)}</span>' for i, p in enumerate(parts)) if rec["twotone"] else f'<span class="p">{esc(" ".join(parts))}</span>'
    body, hnat = SCENES[rec["scene"]](rec, rec["mode"], F)
    bottom, lh = (1113, 75) if F == "45" else (855, 64)
    H = 1350 if F == "45" else 1080
    return f'''<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><link rel="stylesheet" href="style.css"></head><body>
<div class="canvas f{F}" id="cv" style="height:{H}px" data-hnat="{hnat}" data-id="{rec["id"]}">
<div class="head" id="hd"><h1 class="h1">{hh}</h1><p class="sub" id="sub">{esc(sub)}</p></div>
<div class="scene" id="sc" style="height:{hnat}px">{body}</div>
<img class="logo" src="assets/logo-retica-colore.png" alt="Retica">
<div class="cta">Richiedi una demo{ARROW}</div>
</div>
<script>
// scala scena: s = (BOTTOM - fine testata - GAP) / altezza naturale  (come nelle grafiche approvate)
document.fonts.load('700 68px Poppins').then(()=>document.fonts.ready).then(()=>{{
const cv=document.getElementById('cv'),hd=document.getElementById('hd'),sc=document.getElementById('sc');
const hb=hd.getBoundingClientRect().bottom+window.scrollY, hn=+cv.dataset.hnat;
const st=hb+{GAP}; const s=({bottom}-st)/hn;
sc.style.top=st+'px'; sc.style.transform='scale('+s+')';
cv.dataset.scale=s.toFixed(4); cv.dataset.hb=hb.toFixed(1); cv.dataset.lines=Math.round(document.querySelector('.h1').getBoundingClientRect().height/{lh}); document.body.dataset.ready='1';}});
</script></body></html>'''


SCENES = {"docerp": scene_docerp, "email": scene_email, "compare": scene_compare}

if __name__ == "__main__":
    master = json.load(open(os.path.join(D, "copy_master.json"), encoding="utf8"))
    old = "--old" in sys.argv
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or list(master["items"].keys())
    for i in ids:
        rec = dict(master["items"][i]); rec["id"] = i
        if old: rec.update(rec.get("old", {}))
        rec.update(master["data"][rec["data"]])
        for F in ("45", "11"):
            open(os.path.join(D, f"{i}{'_old' if old else ''}_{F}.html"), "w", encoding="utf8").write(page(rec, F))
        print("ok", i)
