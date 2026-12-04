#!/usr/bin/env python3
"""Genera gli HTML dei mockup 'pubblicato' (cornice stile feed LinkedIn, generica, senza logo LinkedIn)."""
import os
D=os.path.dirname(os.path.abspath(__file__))
TEXT=("Ogni DDT inserito a mano assorbe tempo e risorse. Retica legge i documenti, estrae i dati e li rende disponibili al gestionale, "
      "riducendo il lavoro di trascrizione.\nScopri quanto tempo puoi recuperare: richiedi una demo.")
def trunc(t,n=150):
    t=t.replace("\n"," "); cut=t[:n].rsplit(" ",1)[0].rstrip(",.;: ")
    return cut
CUT=trunc(TEXT)
def post(width_cls, media, bar=True):
    return f'''<div class="post {width_cls}"><div class="ph"><div class="av"><img src="assets/retica-icona.png"></div>
<div class="t"><b>Retica</b><small>Sponsorizzato</small></div><span class="x">···</span></div>
<div class="desc">{CUT}… <span class="more">altro</span></div>{media}
{'<div class="bar"><div class="d">retica.ai<b>Retica legge i tuoi DDT</b></div><span class="btn">Richiedi demo</span></div>' if bar else ''}
<div class="react"><span>Mi piace</span><span>Commenta</span><span>Diffondi</span><span>Invia</span></div></div>'''
def wrap(inner,mobile): 
    if mobile: return f'<div class="stage mobile"><div class="device"><div class="notch"><i></i></div>{inner}</div></div>'
    return f'<div class="stage">{inner}</div>'
def html(body): return f'<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><link rel="stylesheet" href="mockup.css"></head><body>{body}</body></html>'
IMG=lambda n:f'<img class="img" src="../grafiche/{n}.png">'
def car(w):
    iw=int(w*0.88); 
    return f'<div class="carousel" style="height:{int(iw*1.25)}px"><img src="../grafiche/B-card-01.png" style="width:{iw}px;height:{int(iw*1.25)}px"><img src="../grafiche/B-card-02.png" style="width:{iw}px;height:{int(iw*1.25)}px"></div>'
out={}
for key,media,bar in [("A-4x5",IMG("A-4x5"),True),("A-1x1",IMG("A-1x1"),True),("B-carosello",None,True)]:
    for dev,cls,mob,w in [("desktop","w-d",False,555),("mobile","w-m",True,375)]:
        m = media if media else car(w)
        out[f"mock-{key}-{dev}"]=html(wrap(post(cls,m,bar),mob))
# panoramica 4 card
out["mock-B-panoramica"]=html('<div class="stage" style="padding:40px"><div style="display:flex;gap:24px">'+''.join(f'<img src="../grafiche/B-card-0{i}.png" style="width:300px;height:375px;border-radius:12px;box-shadow:0 6px 20px rgba(0,0,0,.18)">' for i in range(1,5))+'</div></div>')
for k,v in out.items(): open(os.path.join(D,k+".html"),"w",encoding="utf8").write(v)
print(CUT, len(CUT)); print(list(out))
