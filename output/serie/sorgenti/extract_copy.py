#!/usr/bin/env python3
"""Estrae i testi approvati dai due docx del cliente e scrive ../copy_master.json (+ ../confronto_docx.json).
Uso: python3 -I extract_copy.py <docx_descrizioni> <docx_testi_immagini> <out_dir>
Nessun testo viene riscritto: i paragrafi sono copiati cosi' come sono nei docx."""
import sys, re, json, os, docx

VERS = {"Problema → Soluzione": "problema-soluzione", "Solo Soluzione": "solo-soluzione"}
SLUG = {1: "ddt-manuale", 2: "bolle-doganali", 3: "ordini-trasporto", 4: "fatture", 5: "ordini-clienti",
        6: "ddt-ordini-fatture", 7: "ddt-ordini-fornitori", 8: "ordini-listini", 9: "listini-unita-misura"}
DRIVE = {1: "P01_ddt-manuale", 2: "P02_bolle-doganali", 3: "P03_ordini-trasporto", 4: "P04_fatture",
         5: "P05_ordini-clienti", 6: "P06_ddt-ordini-fatture", 7: "P07_ddt-ordini-fornitori",
         8: "P08_ordini-listini", 9: "P09_listini-unita-misura"}

def paras(path):
    return [p.text.strip() for p in docx.Document(path).paragraphs if p.text.strip()]

def ver_of(t):
    for k, v in VERS.items():
        if t.startswith(k):
            return v
    return None

def parse_images(path):
    P = paras(path); out = {}; target = None; post = None; note = None; i = 0
    while i < len(P):
        t = P[i]
        if t.startswith("Target:"): target = t.split(":", 1)[1].strip()
        elif re.match(r"^\d\. ", t):
            post = int(t[0]); out[post] = {"numero": post, "tema": t[3:].strip(), "target": target, "versioni": {}}
        elif ver_of(t) and post:
            v = ver_of(t); cta = P[i + 3]
            assert cta.startswith("CTA:"), (post, v, cta)
            out[post]["versioni"][v] = {"headline": P[i + 1], "sottotitolo": P[i + 2], "cta": cta.split(":", 1)[1].strip(),
                                        "consigliata": "CONSIGLIATA" in t}
            i += 3
        elif t.startswith("Nota prima della pubblicazione"): note = t
        i += 1
    return out, note

def parse_desc(path):
    P = paras(path); out = {}; post = None; note = None; i = 0
    while i < len(P):
        t = P[i]
        if re.match(r"^\d\. ", t):
            post = int(t[0]); out[post] = {"numero": post, "tema": t[3:].strip(), "target": P[i + 1], "versioni": {}}; i += 1
        elif ver_of(t) and post:
            v = ver_of(t); im = P[i + 1]; assert im.startswith("Immagine:"), (post, im)
            out[post]["versioni"][v] = {"immagine": im.split(":", 1)[1].strip(), "descrizione": P[i + 2], "descrizione_cta": P[i + 3],
                                        "consigliata": "Consigliata" in t}
            i += 3
        elif t.startswith("Nota interna"): note = t
        i += 1
    return out, note

if __name__ == "__main__":
    fd, fi, outd = sys.argv[1:4]
    D, nd = parse_desc(fd); I, ni = parse_images(fi)
    master = {"_meta": {"fonti": [os.path.basename(fd), os.path.basename(fi)],
                        "nota_cliente": ni, "nota_interna_descrizioni": nd,
                        "formati": {"4x5": [1080, 1350], "1x1": [1080, 1080]}}, "posts": []}
    diffs = []
    for n in range(1, 10):
        a, b = I[n], D[n]
        if a["tema"] != b["tema"]: diffs.append({"post": n, "campo": "tema", "immagini": a["tema"], "descrizioni": b["tema"]})
        if a["target"] != b["target"]: diffs.append({"post": n, "campo": "target", "immagini": a["target"], "descrizioni": b["target"]})
        post = {"numero": n, "slug": SLUG[n], "cartella_drive": DRIVE[n], "tema": a["tema"], "target": a["target"],
                "da_verificare": n in (2, 8, 9), "versioni": {}}
        for v in ("problema-soluzione", "solo-soluzione"):
            x, y = a["versioni"][v], b["versioni"][v]
            if x["headline"] != y["immagine"]:
                diffs.append({"post": n, "versione": v, "campo": "headline", "immagini": x["headline"], "descrizioni": y["immagine"]})
            if x["consigliata"] != y["consigliata"]:
                diffs.append({"post": n, "versione": v, "campo": "consigliata", "immagini": x["consigliata"], "descrizioni": y["consigliata"]})
            post["versioni"][v] = {"headline_immagine": x["headline"], "sottotitolo_immagine": x["sottotitolo"], "cta_immagine": x["cta"],
                                   "descrizione_post": y["descrizione"], "cta_descrizione": y["descrizione_cta"], "consigliata": x["consigliata"]}
        master["posts"].append(post)
    json.dump(master, open(os.path.join(outd, "copy_master.json"), "w", encoding="utf8"), ensure_ascii=False, indent=2)
    json.dump(diffs, open(os.path.join(outd, "confronto_docx.json"), "w", encoding="utf8"), ensure_ascii=False, indent=2)
    print("posts", len(master["posts"]), "versioni", sum(len(p["versioni"]) for p in master["posts"]), "differenze", len(diffs))
    for d in diffs: print(d)
