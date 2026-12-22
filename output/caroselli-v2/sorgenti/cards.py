#!/usr/bin/env python3
"""Retica – caroselli LinkedIn v2 (1:1, 1080x1080). Testi dal docx 03 (carosello_testi.json), verbatim.
Uso: python3 cards.py [measures.json]   -> scrive P0X_card{1-4}.html"""
import json, os, sys, copy
import gen
from gen import esc, badge, erp, CHECK, WARN

D = os.path.dirname(os.path.abspath(__file__))
F = "11"
AR = '<span class="ar">→</span>'
SB = 880  # bordo basso massimo della scena

def with_arrows(t):
    return esc(t).replace("→", AR)

# ------------------------------------------------------------------ dati documenti d'esempio (fittizi, salvo i numeri del cliente)
D_DDT = json.load(open(os.path.join(D, "../../singole-v2/sorgenti/copy_master.json"), encoding="utf8"))["data"]
DATA = copy.deepcopy(D_DDT)

DATA["customs"]["doc"]["titolo"] = "Bolla doganale"
DATA["customs"]["erp"]["rows"] = [list(r) for r in DATA["customs"]["doc"]["rows"]]
DATA["customs"]["erp"]["grid"] = "315px 1fr auto"

DATA["orders"] = {"mail": {"da": "ordini@cliente-esempio.it", "a": "ordini@azienda-esempio.it", "oggetto": "Ordine cliente",
        "cols": ["RIF.", "RITIRO", "CONSEGNA"], "grid": "112px 1fr auto", "copy": 1, "att": "ordine-cliente.pdf",
        "rows": [["RIF-4471", "Modena · 14/03", "Milano · 15/03"], ["RIF-4472", "Parma · 14/03", "Torino · 16/03"], ["RIF-4473", "Verona · 15/03", "Genova · 16/03"]]},
    "erp": {"title": "Gestionale · Ordini clienti", "cols": ["RIF.", "RITIRO", "CONSEGNA"], "grid": "150px 1fr auto",
        "rows": [["RIF-4471", "Modena · 14/03", "Milano · 15/03"], ["RIF-4472", "Parma · 14/03", "Torino · 16/03"], ["RIF-4473", "Verona · 15/03", "Genova · 16/03"]]}}

DATA["food"] = {"doc": {"azienda": "Ristorante Esempio", "via": "Via Po 3 · Parma", "titolo": "Ordine cliente", "num": "N° 5531",
        "cols": ["PRODOTTO", "Q.TÀ", "DESTINAZIONE"], "grid": "270px 1fr auto", "copy": 1,
        "rows": [["Mozzarella 250 g", "40", "Parma · 14/03"], ["Pasta fresca 500 g", "60", "Modena · 14/03"], ["Olio extravergine 1 L", "24", "Reggio E. · 15/03"]]},
    "erp": {"title": "Gestionale · Ordini clienti", "cols": ["PRODOTTO", "Q.TÀ", "DESTINAZIONE"], "grid": "280px 1fr auto",
        "rows": [["Mozzarella 250 g", "40", "Parma · 14/03"], ["Pasta fresca 500 g", "60", "Modena · 14/03"], ["Olio extravergine 1 L", "24", "Reggio E. · 15/03"]]}}

DATA["listini"] = {"doc": {"azienda": "Fornitore Esempio Srl", "via": "Via Verdi 5 · Reggio Emilia", "titolo": "Listino", "num": "2024",
        "cols": ["ARTICOLO", "UNITÀ", "COSTO"], "grid": "291px 1fr auto", "copy": 0,
        "rows": [["Pasta fresca", "1 collo", "€ 120,00"], ["Olio extravergine", "1 collo", "€ 96,00"], ["Pomodori pelati", "1 collo", "€ 72,00"]]},
    "erp": {"title": "Gestionale · Listini", "cols": ["ARTICOLO", "UNITÀ", "COSTO / PZ"], "grid": "291px 1fr auto",
        "rows": [["Pasta fresca", "12 pz", "€ 10,00"], ["Olio extravergine", "12 pz", "€ 8,00"], ["Pomodori pelati", "12 pz", "€ 6,00"]]}}

DATA["compare07"] = {"cards": [
    {"t": "Ordine", "n": "N° 7731", "q": "Q.TÀ", "rows": [["Pallet EPAL", "24"], ["Cartone onda", "50"], ["Film estensib.", "36"]]},
    {"t": "DDT", "n": "N° 1042", "q": "Q.TÀ", "rows": [["Pallet EPAL", "24"], ["Cartone onda", "45"], ["Film estensib.", "36"]]}],
    "tag": "Ordine · DDT", "hot": 1,
    "erp": {"title": "Gestionale · Confronto", "cols": ["ARTICOLO", "ORDINE", "DDT"], "warn": 1, "grid": "1fr 130px 130px",
            "rows": [["Pallet EPAL", "24", "24"], ["Cartone onda", "50", "45"], ["Film estensib.", "36", "36"]]}}

DATA["compare08"] = {"cards": [
    {"t": "Listino", "n": "2024", "q": "PREZZO", "rows": [["Articolo A", "€ 12,00"], ["Articolo B", "€ 4,50"], ["Articolo C", "€ 8,20"]]},
    {"t": "Ordine", "n": "N° 3310", "q": "PREZZO", "rows": [["Articolo A", "€ 10,50"], ["Articolo B", "€ 4,50"], ["Articolo C", "€ 8,20"]]}],
    "tag": "Listino · Ordine", "hot": 0, "chip": "−1.500 € sul valore dell’ordine",
    "erp": {"title": "Gestionale · Confronto prezzi", "cols": ["ARTICOLO", "LISTINO", "ORDINE"], "warn": 0, "grid": "1fr 130px 130px",
            "rows": [["Articolo A · 1.000 pz", "€ 12,00", "€ 10,50"], ["Articolo B", "€ 4,50", "€ 4,50"], ["Articolo C", "€ 8,20", "€ 8,20"]]}}

DATA["multi"] = {"cards": [
    {"t": "DDT", "n": "N° 1042", "q": "Q.TÀ", "rows": [["Pallet EPAL", "24"], ["Cartone onda", "120"], ["Film estensib.", "36"]]},
    {"t": "Ordine", "n": "N° 7731", "q": "Q.TÀ", "rows": [["Mozzarella", "40"], ["Pasta fresca", "60"], ["Olio 1 L", "24"]]},
    {"t": "Invoice", "n": "N° 2024/318", "q": "IMPORTO", "rows": [["Freight service", "€ 480,00"], ["Handling", "€ 160,00"], ["Packaging", "€ 96,00"]]}],
    "hot": 1, "tag": "DDT · Ordine · Fattura",
    "erp": {"title": "Gestionale · Documenti", "cols": ["DOCUMENTO", "NUMERO", "RIGHE"], "warn": None, "grid": "1fr 190px 100px",
            "rows": [["DDT", "N° 1042", "3"], ["Ordine", "N° 7731", "3"], ["Fattura", "N° 2024/318", "3"]]}}

# ------------------------------------------------------------------ scene comparazione / multi documento
def erp48(left, top, w, h, e, mode):
    g = f'grid-template-columns:{e["grid"]};gap:10px'
    th = "".join(f"<span>{esc(c)}</span>" for c in e["cols"])
    trs = ""
    for i, r in enumerate(e["rows"]):
        if mode == "empty":
            ws = ["100%", "55%", "40%"]
            v = "".join(f'<span><i class="empty" style="width:{ws[j]}"></i></span>' for j in range(len(r)))
            trs += f'<div class="tr" style="{g}">{v}</div>'
        else:
            warn = e.get("warn") == i
            cells = [f'<span class="v">{WARN if warn else CHECK}{esc(r[0])}</span>'] + [f"<span>{esc(c)}</span>" for c in r[1:]]
            trs += f'<div class="tr {"warn" if warn else "new"}" style="{g}">{"".join(cells)}</div>'
    return f'''<div class="erp c48" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px"><div class="bar"><span class="dots"><i></i><i></i><i></i></span>{esc(e["title"])}</div>
<div class="body"><div class="th" style="{g}">{th}</div>{trs}</div></div>'''


def scene_cmp(sc, mode, part="all"):
    cards, e = sc["cards"], sc["erp"]
    nc = len(cards)
    cw, gap = (343, 21) if nc == 2 else (318, 24)
    total = nc * cw + (nc - 1) * gap
    left0 = round(540 - total / 2) + (0 if nc == 3 else -44)  # nc=2: stessa posizione dei caroselli precedenti
    ch, ey, eh = 222, (326 if nc == 2 else 300), 270
    out = ""
    for k, c in enumerate(cards):
        x = left0 + k * (cw + gap)
        rows = ""
        for i, r in enumerate(c["rows"]):
            hot = " warnrow" if (mode == "P" or sc.get("always")) and i == sc["hot"] else ""
            if mode == "S" and nc == 2 and i == sc["hot"]:
                hot = " warnrow"
            rows += f'<div class="crow{hot}" style="grid-template-columns:1fr auto"><span>{esc(r[0])}</span><span>{esc(r[1])}</span></div>'
        rot = ["rotate(-3deg)", "rotate(1.5deg)", "rotate(-2.5deg)"][k] if nc == 3 else ""
        yy = [6, -6, 4][k] if nc == 3 else 0
        out += f'''<div class="ccard" style="left:{x}px;top:{yy}px;width:{cw}px;height:{ch}px;transform:{rot or 'none'}"><div class="chd"><span>{esc(c["t"])}</span><span class="n">{esc(c["n"])}</span></div>
<div class="cband"><span>ARTICOLO</span><span>{esc(c["q"])}</span></div>{rows}</div>'''
    if sc.get("tag"):
        out += f'<div class="tag" style="left:{left0+17}px;top:-30px;height:40px;font-size:19px">{esc(sc["tag"])}</div>'
    ew = 706
    if part == "erp":
        out, ey = "", 0
    else:
        out += badge(540, ey - 107)
    er = erp48(round(540 - ew / 2) + (44 if nc == 2 and part != "erp" else 0), ey, ew, eh, e, "filled" if mode == "S" else "empty")
    if mode == "S" and sc.get("chip"):
        er += f'<div class="tag chip" style="right:{round(540-ew/2)-(44 if nc==2 and part!="erp" else 0)-6}px;left:auto;top:{ey-24}px;height:44px;font-size:21px">{esc(sc["chip"])}</div>'
    return f'<div style="position:absolute;left:0;top:36px;width:1080px">{out + er}</div>', ey + eh + 36


def center_erp(html, w):
    import re
    return re.sub(r'left:-?\d+px', f'left:{round((1080-w)/2)}px', html, count=1)


def scene_gen(rec, mode, part="all"):
    """restituisce (html, altezza naturale)"""
    s = rec["scene"]
    sc = copy.deepcopy(DATA[rec["data"]])
    if s == "docerp":
        if mode == "S":
            sc.pop("alert", None)
        body, h = gen.scene_docerp(sc, mode, F, part)
        import re
        body = re.sub(r'class="alert" style="left:\d+px;top:-13px"', 'class="alert" style="left:728px;top:-24px"', body)
        return (center_erp(body, 660) if part == "erp" else body), h
    if s == "email":
        body, h = gen.scene_email(sc, mode, F, part)
        return (center_erp(body, 608) if part == "erp" else body), h
    if s in ("cmp", "multi"):
        return scene_cmp(sc, mode, part)


CFG = {  # id -> (slug, scena, dati)
    "P01": ("ddt-manuale", "docerp", "ddt"), "P02": ("documenti-doganali", "docerp", "customs"),
    "P03": ("ordini-clienti", "email", "orders"), "P04": ("fatture-estere", "docerp", "invoice_en"),
    "P05": ("ordini-food", "docerp", "food"), "P06": ("ddt-ordini-fatture", "multi", "multi"),
    "P07": ("ddt-ordini-fornitori", "cmp", "compare07"), "P08": ("ordini-listini", "cmp", "compare08"),
    "P09": ("listini-unita-misura", "docerp", "listini"),
}
CAPTION = {"P08": "Esempio illustrativo", "P09": "Esempio illustrativo"}
CHIP = {"P04": "EN · DE · FR"}
MODES = {1: "P", 2: "P", 3: "S", 4: "S"}


def page(pid, card, rec, M):
    slug, scene, data = CFG[pid]
    n = card["n"]
    prob = n == 1
    mode = MODES[n]
    r = dict(scene=scene, data=data)
    body, hall = scene_gen(r, mode)
    if n == 4:
        body, hall4 = scene_gen(r, mode, "erp")
    if pid == "P04" and n in (2, 3):
        body += f'<div class="tag" style="left:622px;top:-26px;height:42px;font-size:22px">{CHIP[pid]}</div>'
    cls = "prob" if prob else "sol"
    if n == 1:
        cls += " hide-erp"
    if n == 4:
        pass
    top = M.get(pid, {}).get("top4" if n == 4 else "top", 0)
    cta = n == 4
    navhtml = (f'<div class="cta">{with_arrows(card["nav"])}</div>' if cta else f'<div class="nav">{with_arrows(card["nav"])}</div>')
    cap = f'<div class="cap">{CAPTION[pid]}</div>' if pid in CAPTION else ""
    return f'''<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="cards.css"></head><body>
<div class="cv {cls}" id="cv" data-id="{pid}-{n}" data-hall="{hall if n<4 else hall4}" data-top="{top}" data-sb="{SB}" data-n="{n}">
<img class="logo" src="assets/logo-retica-colore.png" alt="Retica"><div class="pg">{n}/4</div>
<div class="txt" id="txt"><h1 id="t">{esc(card["titolo"])}</h1><p id="b">{esc(card["testo"])}</p></div>
<div class="scene" id="sc" style="height:{hall if n<4 else hall4}px">{body}</div>
{navhtml}{cap}
</div>
<script>{open(os.path.join(D,"fit.js"),encoding="utf8").read()}</script></body></html>'''


if __name__ == "__main__":
    src = json.load(open(os.path.join(D, "carosello_testi.json"), encoding="utf8"))
    M = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
    for pid, v in src.items():
        for c in v["cards"]:
            open(os.path.join(D, f"{pid}_card{c['n']}.html"), "w", encoding="utf8").write(page(pid, c, v, M))
    print("ok")
