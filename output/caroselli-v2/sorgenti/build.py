#!/usr/bin/env python3
"""Dopo run.sh: nomina i PNG, crea PDF 1:1, mockup feed, contact sheet, QA testi. Uso: python3 build.py <dir out/png> <dir destinazione>"""
import json, os, sys, shutil, subprocess
from PIL import Image
from reportlab.pdfgen import canvas
import cards

D = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(os.path.join(D, "carosello_testi.json"), encoding="utf8"))
res = json.load(open(os.path.join(D, "res.json")))
inp, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)

POST = {  # testo post (docx 04, invariato) troncato ~150 caratteri; ricavato dai mockup precedenti
 "P01": "Quanto tempo dedica la tua azienda all’inserimento dei DDT? Scorri le immagini e scopri come Retica automatizza il processo, dal documento al",
 "P02": "Errori di trascrizione nei documenti doganali possono generare costi aggiuntivi. Scorri le immagini e scopri come Retica acquisisce e supporta il",
 "P03": "Gli ordini clienti arrivano via email e PDF. Scorri le immagini e scopri come Retica automatizza l’acquisizione dei dati per il gestionale, riducendo",
 "P04": "Fatture dei fornitori esteri ricevute fuori dallo SDI? Scorri le immagini e scopri come Retica automatizza l’acquisizione dei dati per il gestionale",
 "P05": "Nel food, ogni ritardo nell’acquisizione degli ordini può rallentare le consegne. Scorri le immagini e scopri come Retica automatizza il passaggio",
 "P06": "Quanto costa ricopiare dati già presenti nei documenti? Scorri le immagini e scopri come Retica trasforma DDT, ordini e fatture in dati pronti per il",
 "P07": "Quantità differenti o articoli non corrispondenti? Scorri le immagini e scopri come Retica confronta DDT e ordini fornitori, evidenziando le",
 "P08": "Un prezzo diverso dal listino può incidere sui margini. Scorri le immagini e scopri come Retica confronta i prezzi degli ordini clienti e segnala le",
 "P09": "Acquisti e vendi con unità di misura diverse? Scorri le immagini e scopri come Retica acquisisce i listini fornitori e automatizza le conversioni di",
}

names = {}
for pid, v in src.items():
    slug = cards.CFG[pid][0]
    base = f"retica_li_{pid.lower()}_{slug}_carosello"
    names[pid] = base
    pngs = []
    for c in v["cards"]:
        n = c["n"]
        o = os.path.join(dst, f"{base}_card{n}_1x1_v2.png")
        shutil.copy(os.path.join(inp, f"{pid}_card{n}.png"), o); pngs.append(o)
    # PDF multipagina 1:1 (777,6 pt = 1080 px a 100%, come i PDF precedenti)
    pdf = os.path.join(dst, f"{base}_1x1_v2.pdf")
    cv = canvas.Canvas(pdf, pagesize=(777.6, 777.6)); cv.setTitle(f"{base}_1x1_v2")
    for p in pngs:
        cv.drawImage(p, 0, 0, 777.6, 777.6); cv.showPage()
    cv.save()
    # mockup feed
    txt = POST[pid]
    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:N;font-weight:600;src:url('fonts/Nunito-600.ttf')}}@font-face{{font-family:N;font-weight:800;src:url('fonts/Nunito-800.ttf')}}
*{{box-sizing:border-box;margin:0;padding:0}}body{{width:950px;background:#e4e3df;padding:68px 80px 70px;font-family:N,sans-serif;color:#1d1d1f}}
.ph{{background:#202020;border-radius:70px;padding:20px;box-shadow:0 30px 60px rgba(0,0,0,.18)}}
.sc{{background:#fff;border-radius:52px;overflow:hidden}}
.nt{{width:220px;height:16px;background:#202020;border-radius:9px;margin:22px auto 30px}}
.hd{{display:flex;align-items:center;padding:0 32px;gap:24px}}.av{{width:96px;height:96px;border-radius:50%;border:2px solid #e3e3ef;display:flex;align-items:center;justify-content:center}}.av img{{width:62px}}
.hd b{{font-size:30px;font-weight:800;display:block}}.hd span{{font-size:25px;color:#6b6b6f;font-weight:600}}.hd i{{margin-left:auto;font-style:normal;font-size:40px;color:#6b6b6f;letter-spacing:2px}}
.tx{{padding:26px 32px 24px;font-size:30px;line-height:40px;font-weight:600}}.tx s{{text-decoration:none;color:#6b6b6f}}
.im{{position:relative;width:750px;height:750px}}.im img{{width:750px;height:750px;display:block}}
.pg{{position:absolute;right:20px;bottom:22px;background:rgba(40,40,44,.86);color:#fff;font-weight:800;font-size:25px;border-radius:30px;padding:8px 20px}}
.lk{{display:flex;align-items:center;justify-content:space-between;background:#eef3f8;padding:0 32px;height:104px;border-top:2px solid #e3e8ee}}.lk span{{font-size:26px;color:#6b6b6f;font-weight:600}}
.lk em{{font-style:normal;border:3px solid #2F5FD0;color:#2F5FD0;font-weight:800;font-size:28px;border-radius:40px;padding:12px 34px}}
.ac{{display:flex;justify-content:space-between;padding:22px 48px 24px;font-size:28px;font-weight:800;color:#6b6b6f}}
</style></head><body><div class="ph"><div class="sc"><div class="nt"></div>
<div class="hd"><div class="av"><img src="assets/retica-icona.png"></div><div><b>Retica</b><span>Sponsorizzato</span></div><i>···</i></div>
<div class="tx">{txt}… <s>altro</s></div>
<div class="im"><img src="{os.path.abspath(pngs[0])}"></div>
<div class="lk"><span>retica.ai</span><em>Richiedi demo</em></div>
<div class="ac"><span>Mi piace</span><span>Commenta</span><span>Diffondi</span><span>Invia</span></div></div></div></body></html>'''
    hp = os.path.join(D, f"mockup_{pid}.html"); open(hp, "w", encoding="utf8").write(html)
open(os.path.join(D, "mockup.js"), "w").write('''const {chromium}=require('playwright');const path=require('path');
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:950,height:1400}});
for(let i=2;i<process.argv.length;i+=2){await pg.goto('file://'+path.resolve(process.argv[i]));await pg.evaluate(()=>document.fonts.ready);await new Promise(r=>setTimeout(r,300));
await pg.screenshot({path:process.argv[i+1],fullPage:true});}await br.close();})();''')
args = []
for pid in src: args += [os.path.join(D, f"mockup_{pid}.html"), os.path.join(dst, f"{names[pid]}_mockup-feed_1x1_v2.png")]
subprocess.run(["node", os.path.join(D, "mockup.js")] + args, check=True, env=dict(os.environ, NODE_PATH=subprocess.check_output(["npm", "root", "-g"], text=True).strip()))

# contact sheet 9 righe x 4 card
S, G = 300, 16
cs = Image.new("RGB", (4 * S + 5 * G, 9 * S + 10 * G), "#d9dbe6")
for r, pid in enumerate(src):
    for i in range(4):
        im = Image.open(os.path.join(dst, f"{names[pid]}_card{i+1}_1x1_v2.png")).convert("RGB").resize((S, S), Image.LANCZOS)
        cs.paste(im, (G + i * (S + G), G + r * (S + G)))
cs.save(os.path.join(dst, "retica_caroselli_v2_contact-sheet.png"))

# QA
bad = 0
for pid, v in src.items():
    for c in v["cards"]:
        r = res[f"{pid}_card{c['n']}"]
        for a, b in (("title", "titolo"), ("body", "testo"), ("nav", "nav")):
            if r[a] != c[b]:
                bad += 1; print("DIFF", pid, c["n"], a, repr(r[a]), repr(c[b]))
        im = Image.open(os.path.join(dst, f"{names[pid]}_card{c['n']}_1x1_v2.png"))
        assert im.size == (1080, 1080), im.size
        assert os.path.getsize(os.path.join(dst, f"{names[pid]}_card{c['n']}_1x1_v2.png")) < 10 * 2**20
        if r["tfs"] < 56 or r["bfs"] < 30 or r["tl"] > 3 or r["bl"] > 4 or r["L"] < 90 or r["R"] > 990 or r["B"] > 990:
            bad += 1; print("LAYOUT", pid, c["n"], r)
print("QA testi/layout: 36 card,", bad, "difformita'")
json.dump(names, open(os.path.join(D, "names.json"), "w"))
