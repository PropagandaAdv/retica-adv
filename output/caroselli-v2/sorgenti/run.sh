#!/bin/bash
# due passaggi: 1) misura testi  2) render con scena allineata per carosello
set -e
cd "$(dirname "$0")"; OUT=${1:-out}; mkdir -p $OUT
python3 cards.py
NODE_PATH=$(npm root -g) node render.js - m1.json P0*_card*.html
python3 - <<'PY'
import json
r=json.load(open('m1.json')); M={}
for k,v in r.items():
    p,c=k.split('_card'); d=M.setdefault(p,{'top':0})
    if c=='4': d['top4']=v['textBottom']+26
    else: d['top']=max(d['top'],v['textBottom']+26)
json.dump(M,open('measures.json','w'))
PY
python3 cards.py measures.json
NODE_PATH=$(npm root -g) node render.js $OUT res.json P0*_card*.html
