#!/usr/bin/env python3
"""Estrae dal docx dei caroselli il copy approvato (verbatim) -> caroselli/copy_caroselli.json"""
import zipfile, re, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
z = zipfile.ZipFile(R + '/caroselli/fonti/8519ffef-04_Retica_Descrizioni_Caroselli_LinkedIn.docx')
x = z.read('word/document.xml').decode()
L = []
for p in re.findall(r'<w:p[ >].*?</w:p>', x, flags=re.S):
    t = ''.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>', p, flags=re.S))
    t = t.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').strip()
    if t: L.append(t)
SLUG = {1: 'ddt-manuale', 2: 'documenti-doganali', 3: 'ordini-clienti', 4: 'fatture-estere', 5: 'ordini-food', 6: 'ddt-ordini-fatture', 7: 'ddt-ordini-fornitori', 8: 'ordini-listini', 9: 'listini-unita-misura'}
posts = []; i = 0
while i < len(L):
    m = re.match(r'(\d\d)\. (.+)', L[i])
    if m and i + 4 < len(L) and L[i + 2].startswith('Apertura carosello:'):
        n = int(m.group(1)); desc = L[i + 3]
        mm = re.match(r'(.*?)\s*Scorri le immagini e scopri come (Retica .*)$', desc)
        posts.append(dict(numero=n, slug=SLUG[n], tema=m.group(2), target=L[i + 1],
            headline_apertura=L[i + 2].split(':', 1)[1].strip(), descrizione_post=desc, cta_descrizione=L[i + 4],
            card_problema=mm.group(1).strip(), card_soluzione=mm.group(2).strip(), da_verificare=n in (2, 8, 9)))
        i += 5
    else: i += 1
assert len(posts) == 9
note = [l for l in L if l.startswith('Prima della pubblicazione')][0]
json.dump(dict(fonte='04_Retica_Descrizioni_Caroselli_LinkedIn.docx', nota_cliente=note, posts=posts), open(R + '/caroselli/copy_caroselli.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for p in posts: print(p['numero'], '|', p['card_problema'], '||', p['card_soluzione'])
