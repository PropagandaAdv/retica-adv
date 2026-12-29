// Uso: node build.js <cartella di lavoro con scene.json e i sorgenti estratti>
const fs = require('fs'), path = require('path');
const W = process.argv[2], D = __dirname;
const scenes = JSON.parse(fs.readFileSync(path.join(W, 'scene.json')));
const posts = JSON.parse(fs.readFileSync(path.join(D, 'posts.json')));
const AS = path.join(W, 'v2/output/singole-v2/sorgenti/assets');
const fonts = new Set(['Nunito|600', 'Nunito|800']), imgs = new Set();
const walk = (n) => {
  if (n.img) imgs.add(n.img);
  (n.runs || []).forEach((r) => fonts.add(`${r.f}|${r.wt}`));
  (n.k || []).forEach(walk);
  for (const k of ['x', 'y', 'w', 'h', 'lh', 'gw']) if (typeof n[k] === 'number') n[k] = Math.round(n[k] * 100) / 100;
  delete n.hd;
};
Object.values(scenes).forEach(walk);
// testo unico dentro un tondo (bollino «!»): nel CSS è centrato con flex, non con text-align
const tondi = (n) => {
  const u = n.k && n.k.length === 1 && n.k[0];
  if (u && u.t === 'text' && n.rad && n.rad[0] >= n.h / 2 - 1 && Math.abs(n.w - n.h) < 1 && u.gw < u.w - 4) u.al = 'CENTER';
  (n.k || []).forEach(tondi);
};
Object.values(scenes).forEach(tondi);
// testi e contenitori la cui larghezza segue il contenuto: in Figma si adattano al testo
const adatta = (n) => {
  (n.k || []).forEach(adatta);
  if (n.t === 'text') {
    const testo = n.runs.map((r) => r.t).join('');
    if (n.al !== 'RIGHT' && (n.auto || (!/[\n\u2028]/.test(testo) && n.gw !== undefined && n.w - n.gw < 4))) n.tight = 1;
  } else if (n.al && n.k && n.k.length && n.k.every((c) => !c.abs && (c.tight || c.hug || c.t === 'svg' || c.t === 'img'))) {
    const sinistra = Math.min(...n.k.map((c) => c.x));
    const coda = n.w - Math.max(...n.k.map((c) => c.x + c.w));
    if (coda >= -1 && coda <= sinistra + 2 && !n.al.between) n.hug = Math.max(0, Math.round(coda * 100) / 100);
    if (n.hug === 0) n.hug = 0.001;
  }
};
Object.values(scenes).forEach(adatta);
const assets = {};
for (const i of imgs) assets[i] = fs.readFileSync(path.join(AS, i)).toString('base64');

const P = [
  ['Inserimento DDT manuale', 'Logistica e Trasporto'], ['Gestione bolle doganali', 'Logistica e Trasporto', 1],
  ['Inserimento ordini clienti', 'Logistica e Trasporto'], ['Inserimento e gestione fatture estere', 'Logistica e Trasporto'],
  ['Inserimento ordini clienti', 'Aziende Food'], ['Inserimento DDT, ordini e fatture', 'Tutte le Aziende'],
  ['Confronto tra DDT e ordini fornitori', 'Tutte le Aziende'], ['Confronto ordine cliente – listini', 'Tutte le Aziende', 1],
  ['Inserimento listini e conversione unità di misura', 'Tutte le Aziende', 1],
];
const NOTE = {
  'P03-PS': 'DA ALLINEARE: il post parla di «ordini di trasporto», l’immagine approvata di «ordini clienti».',
  'P03-S': 'DA ALLINEARE: il post parla di trasporti, l’immagine approvata di «ordini clienti».',
  'P04-PS': 'DA ALLINEARE: il post parla di fatture in generale, l’immagine approvata di fatture estere.',
  'P04-S': 'DA ALLINEARE: il post parla di fatture in generale, l’immagine approvata di fatture estere.',
  'P04-CAR': 'Da confermare: fatture estere in lingue diverse (EN · DE · FR).',
  'P05-CAR': 'Da confermare: disponibilità dei dati.',
};
const inserzioni = [];
P.forEach(([prodotto, target, v], i) => {
  const p = `P0${i + 1}`;
  const comune = (id) => ({
    id, prodotto, target, riga: i, verifica: !!v,
    stato: v ? 'DA VERIFICARE PRIMA DELLA PUBBLICAZIONE' : 'Pronta',
    statoBreve: v ? 'DA VERIFICARE PRIMA DELLA PUBBLICAZIONE' : 'Pronta',
    titolo: `${id} · ${prodotto} · ${target}`, post: posts[id],
  });
  [['PS', 0], ['S', 2600]].forEach(([k, col]) => {
    const id = `${p}-${k}`;
    inserzioni.push(Object.assign(comune(id), {
      col, passoRiga: 2300, note: NOTE[id] || '',
      file: [{ passo: 80, frame: [[`${id}_4x5`, `${id}_4x5`], [`${id}_1x1`, `${id}_1x1`]] }],
    }));
  });
  const id = `${p}-CAR`;
  inserzioni.push(Object.assign(comune(id), {
    col: 0, passoRiga: 3400,
    note: [NOTE[id], 'Seconda fila (4:5): versione v1, testi e sequenza NON aggiornati. Testo del post: versione precedente del docx 04.'].filter(Boolean).join(' '),
    file: [
      { passo: 40, frame: [1, 2, 3, 4].map((n) => [`${p}-CAR_card${n}`, `${id}_card${n}`]) },
      { passo: 40, frame: [1, 2, 3, 4].map((n) => [`${p}-CAR_card${n}_4x5`, `${id}_card${n}_4x5 (v1)`]) },
    ],
  }));
});
for (const ins of inserzioni) for (const f of ins.file) for (const [id] of f.frame) if (!scenes[id]) throw new Error('manca ' + id);
const data = { scenes, assets, fonts: [...fonts], inserzioni };
const code = '// GENERATO da ../build/build.js: non modificare a mano.\n'
  + `const DATA = ${JSON.stringify(data).replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029')};\n`
  + fs.readFileSync(path.join(D, 'plugin.js'), 'utf8');
fs.writeFileSync(path.join(D, '../plugin/code.js'), code);
console.log(inserzioni.length, 'inserzioni;', Object.keys(scenes).length, 'frame;', [...fonts].join(', '), ';', [...imgs].join(', '), ';', (code.length / 1e6).toFixed(2), 'MB');
