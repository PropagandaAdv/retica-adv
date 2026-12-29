// Sorgente del plugin. build.js antepone `const DATA = {...}` e scrive ../plugin/code.js.
// Il plugin crea soltanto: non cancella e non modifica nulla che non abbia creato lui.
const TAG = 'retica';
const VERSIONE = '3'; // cambia quando ciò che è già nel file va rifatto
const log = [];
const nota = (s) => { if (!log.includes(s)) log.push(s); };

/* ---------- font ---------- */
const PESI = { 400: ['Regular'], 500: ['Medium'], 600: ['SemiBold', 'Semi Bold'], 700: ['Bold'], 800: ['ExtraBold', 'Extra Bold'], 900: ['Black'] };
const FONT = {};
async function preparaFont() {
  const disponibili = await figma.listAvailableFontsAsync();
  const trova = (famiglia, peso) => {
    for (const stile of PESI[peso] || ['Regular']) {
      const f = disponibili.find((d) => d.fontName.family === famiglia && d.fontName.style === stile);
      if (f) return f.fontName;
    }
    return null;
  };
  for (const chiave of DATA.fonts) {
    const [famiglia, peso] = chiave.split('|');
    let f = trova(famiglia, Number(peso));
    if (!f) {
      f = trova('Inter', Number(peso)) || { family: 'Inter', style: 'Regular' };
      nota(`Font mancante: ${famiglia} ${peso}, sostituito con ${f.family} ${f.style}`);
    }
    await figma.loadFontAsync(f);
    FONT[chiave] = f;
  }
  await figma.loadFontAsync({ family: 'Inter', style: 'Regular' });
}
const fontDi = (r) => FONT[`${r.f}|${r.wt}`];

/* ---------- variabili colore ---------- */
const NOMI = {
  '#4778e5': 'Brand/Blu', '#2f5fd0': 'Soluzione/Blu', '#222438': 'Brand/Navy', '#58468c': 'Documenti/Viola intestazione',
  '#ff8a73': 'Problema/Corallo', '#d94a30': 'Problema/Rosso', '#b8412a': 'Problema/Corallo scuro', '#ffffff': 'Documenti/Bianco',
  '#f8f9ff': 'Sfondi/Alto', '#f5f6ff': 'Sfondi/Chiaro', '#e7ecfc': 'Sfondi/Basso', '#fffaf8': 'Sfondi/Problema alto', '#fdeee9': 'Sfondi/Problema basso',
  '#5a5670': 'Documenti/Grigio testo', '#eceefa': 'Documenti/Grigio riga', '#eef0fb': 'Documenti/Grigio barra', '#e4e7f5': 'Documenti/Grigio segnaposto',
  '#c3cbea': 'Documenti/Grigio puntini', '#5a5d7a': 'Documenti/Grigio puntini scuri', '#cfcdf0': 'Evidenziazioni/Lilla', '#dccbf0': 'Evidenziazioni/Viola',
  '#ebc9cb': 'Evidenziazioni/Rosa', '#c9d6f0': 'Evidenziazioni/Azzurro', '#cdeaee': 'Evidenziazioni/Ciano', '#00b163': 'Stato/Verde', '#007a45': 'Stato/Verde scuro',
};
let collezione = null;
const variabili = new Map();
async function preparaColori() {
  const tutte = await figma.variables.getLocalVariableCollectionsAsync();
  collezione = tutte.find((c) => c.name === 'Retica / Colori' && c.getPluginData(TAG)) || null;
  if (!collezione) {
    collezione = figma.variables.createVariableCollection('Retica / Colori');
    collezione.setPluginData(TAG, '1');
  }
  for (const id of collezione.variableIds) {
    const v = await figma.variables.getVariableByIdAsync(id);
    if (v && v.getPluginData(TAG)) variabili.set(v.getPluginData(TAG), v);
  }
}
const rgb = (hex) => ({ r: parseInt(hex.slice(1, 3), 16) / 255, g: parseInt(hex.slice(3, 5), 16) / 255, b: parseInt(hex.slice(5, 7), 16) / 255 });
function variabile(hex, a) {
  const chiave = `${hex}|${a}`;
  let v = variabili.get(chiave);
  if (!v) {
    const base = NOMI[hex] || `Altri/${hex.slice(1)}`;
    const nome = a < 1 ? `${base} ${String(Math.round(a * 1000) / 10).replace('.', ',')}%` : base;
    v = figma.variables.createVariable(nome, collezione, 'COLOR');
    v.setValueForMode(collezione.modes[0].modeId, Object.assign({ a }, rgb(hex)));
    v.setPluginData(TAG, chiave);
    variabili.set(chiave, v);
  }
  return v;
}
function pieno(c) {
  const p = /** @type {SolidPaint} */ ({ type: 'SOLID', color: rgb(c.c), opacity: c.a });
  return figma.variables.setBoundVariableForPaint(p, 'color', variabile(c.c, c.a));
}
function sfumatura(g, w, h) {
  const stops = g.st.map((s) => ({
    position: Math.max(0, Math.min(1, s.p)),
    color: Object.assign({ a: s.a }, rgb(s.c)),
    boundVariables: { color: figma.variables.createVariableAlias(variabile(s.c, s.a)) },
  }));
  if (g.type === 'linear') return { type: 'GRADIENT_LINEAR', gradientTransform: [[0, 1, 0], [-1, 0, 1]], gradientStops: stops };
  const m = /([\d.]+)px ([\d.]+)px at (-?[\d.]+)% (-?[\d.]+)%/.exec(g.head || '');
  const rx = m ? Number(m[1]) : w / 2, ry = m ? Number(m[2]) : h / 2;
  const cx = m ? (Number(m[3]) / 100) * w : w / 2, cy = m ? (Number(m[4]) / 100) * h : h / 2;
  return {
    type: 'GRADIENT_RADIAL',
    gradientTransform: [[w / (2 * rx), 0, 0.5 - cx / (2 * rx)], [0, h / (2 * ry), 0.5 - cy / (2 * ry)]],
    gradientStops: stops,
  };
}

/* ---------- nomi dei livelli ---------- */
const NOMI_CLASSE = {
  safe: 'Contenuto', h1: 'Headline', sub: 'Sottotitolo', logo: 'Logo', cta: 'CTA', ctamid: 'Area CTA', nav: 'Navigazione', pg: 'Numerazione card', cap: 'Didascalia',
  scene: 'Scena', art: 'Area grafica', slot: 'Posizione', obj: 'Elemento', grp: 'Gruppo documento', 'conn-v': 'Collegamento', ddt: 'Documento', doc: 'Documento',
  mini: 'Documento piccolo', ccard: 'Scheda documento', mail: 'Email', erp: 'Gestionale', bar: 'Barra gestionale', tb: 'Barra email', mbar: 'Barra email',
  body: 'Corpo gestionale', head: 'Intestazione documento', chd: 'Intestazione documento', th: 'Intestazione tabella', band: 'Intestazione tabella',
  band2: 'Intestazione tabella', cband: 'Intestazione tabella', mband: 'Intestazione tabella', tr: 'Riga', row: 'Riga', crow: 'Riga', mrow: 'Riga', ln: 'Riga',
  meta: 'Intestazione email', mh: 'Intestazione email', att: 'Allegato', badge: 'Badge Retica', tag: 'Etichetta', alert: 'Avviso', pin: 'Avviso',
  empty: 'Segnaposto', cursor: 'Cursore', hl: 'Evidenziazione', hlw: 'Evidenziazione', dots: 'Puntini', d3: 'Puntini', v: 'Valore', ft: 'Piede',
  swipe: 'Scorrimento', sw: 'Pulsante avanti', pairrow: 'Coppia documenti', txt: 'Testata', ar: 'Freccia', num: 'Numero', k: 'Campo',
  r: 'Titolo e numero', l: 'Titolo barra', dv: 'Separatore', on: 'Punto attivo', n: 'Numero',
};
const DOCUMENTI = ['ddt', 'doc', 'mini', 'ccard', 'mail', 'erp'];
const classi = (n) => (n.cls || '').split(/\s+/).filter(Boolean);
function nomeLivello(n, padre) {
  const c = classi(n);
  if ((c.includes('hd') || c.includes('head')) && !padre.doc) return 'Testata';
  if (c.includes('hd')) return 'Intestazione documento';
  if (n.tag === 'h1') return 'Headline';
  if (n.tag === 'p') return 'Sottotitolo';
  for (const x of c) if (NOMI_CLASSE[x]) return NOMI_CLASSE[x];
  if (n.t === 'svg') return 'Icona';
  if (n.tag === 'span') return 'Cella';
  if (n.tag === 'b') return 'Titolo';
  if (n.tag === 'small') return 'Indirizzo';
  if (n.tag === 'i') return 'Punto';
  return n.al && n.al.dir === 'H' ? 'Riga di testo' : 'Blocco';
}
function ruoloTesto(nome, ctx) {
  if (nome === 'Headline') return ctx.carosello ? 'Card titolo' : 'Headline';
  if (nome === 'Sottotitolo') return ctx.carosello ? 'Card testo' : 'Sottotitolo';
  if (ctx.ruolo) return ctx.ruolo;
  return ctx.doc ? 'Documento / riga' : 'Etichetta';
}
function ruoloContesto(nome) {
  if (nome === 'CTA' || nome === 'Area CTA') return 'CTA';
  if (['Navigazione', 'Numerazione card', 'Scorrimento'].includes(nome)) return 'Navigazione';
  if (['Intestazione documento', 'Intestazione tabella', 'Barra gestionale', 'Barra email', 'Intestazione email'].includes(nome)) return 'Documento / intestazione';
  return null;
}

/* ---------- immagini (solo quelle già bitmap nel sorgente) ---------- */
const immagini = new Map();
function hashImmagine(nome) {
  if (!immagini.has(nome)) immagini.set(nome, figma.createImage(figma.base64Decode(DATA.assets[nome])).hash);
  return immagini.get(nome);
}

/* ---------- componenti ---------- */
let paginaComponenti = null;
const componenti = new Map();
let cursoreComp = { x: 0, y: 0, riga: 0 };
const nomiUsati = new Map();
function posaComponente(c, nome) {
  const n = (nomiUsati.get(nome) || 0) + 1;
  nomiUsati.set(nome, n);
  c.name = `${nome} / ${String(n).padStart(2, '0')}`;
  paginaComponenti.appendChild(c);
  if (cursoreComp.x + c.width > 4000) { cursoreComp.x = 0; cursoreComp.y += cursoreComp.riga + 60; cursoreComp.riga = 0; }
  c.x = cursoreComp.x; c.y = cursoreComp.y;
  cursoreComp.x += c.width + 60;
  cursoreComp.riga = Math.max(cursoreComp.riga, c.height);
}
async function indicizzaComponenti() {
  await paginaComponenti.loadAsync();
  for (const c of paginaComponenti.children) {
    if (c.type !== 'COMPONENT') continue;
    if (c.getPluginData(TAG)) componenti.set(c.getPluginData(TAG), c);
    const m = /^(.*) \/ (\d+)$/.exec(c.name);
    if (m) nomiUsati.set(m[1], Math.max(nomiUsati.get(m[1]) || 0, Number(m[2])));
    cursoreComp.y = Math.max(cursoreComp.y, c.y + c.height + 60);
  }
}
const COMPONIBILI = ['Intestazione documento', 'Intestazione tabella', 'Riga', 'Barra gestionale', 'Barra email', 'Intestazione email', 'Allegato', 'Badge Retica', 'Etichetta', 'Avviso'];
const FLESSIBILI = { CTA: 'Pulsante CTA', Navigazione: 'Navigazione', 'Numerazione card': 'Numerazione card' };
const NOMI_COMP = { Riga: 'Riga tabella', 'Intestazione tabella': 'Riga intestazione tabella', 'Barra gestionale': 'Finestra gestionale · barra', 'Barra email': 'Email · barra', 'Intestazione email': 'Email · intestazione' };

// firma = struttura e aspetto, senza il contenuto dei testi: stessa firma = stesso componente
function firma(n, flessibile, radice, posizionato) {
  const o = { t: n.t, c: n.cls, bg: n.bg, g: n.grad, b: n.border, r: n.rad, s: n.shadow, op: n.op, svg: n.svg && n.svg.replace(/ (width|height)="[^"]*"/g, ''), img: n.img, al: n.al && [n.al.dir, n.al.cross, Math.round(n.al.gap), n.al.between], pad: n.pad, tight: n.tight, hug: !!n.hug };
  // la posizione conta solo dove non la decide l'Auto Layout
  if (!radice && posizionato) o.p = [Math.round(n.x), Math.round(n.y)];
  if (!n.tight) o.d = [n.hug || (flessibile && radice) ? 0 : Math.round(n.w), Math.round(n.h)];
  if (n.t === 'text') o.st = n.runs.map((r) => [r.f, r.wt, r.sz, r.c, r.a, r.up]);
  if (n.k) o.k = n.k.map((c) => firma(c, flessibile, false, !n.al || !!c.abs));
  return o;
}
const testiDi = (n, out = []) => { if (n.t === 'text') out.push(n); (n.k || []).forEach((c) => testiDi(c, out)); return out; };

/* ---------- costruzione nodi ---------- */
function testo(n, nome, ctx) {
  const t = figma.createText();
  const completo = n.runs.map((r) => r.t).join('');
  t.fontName = fontDi(n.runs[0]);
  t.characters = completo;
  let i = 0;
  for (const r of n.runs) {
    const j = i + r.t.length;
    t.setRangeFontName(i, j, fontDi(r));
    t.setRangeFontSize(i, j, r.sz);
    t.setRangeFills(i, j, [pieno({ c: r.c, a: r.a })]);
    t.setRangeLetterSpacing(i, j, { unit: 'PIXELS', value: r.ls });
    if (r.up) t.setRangeTextCase(i, j, 'UPPER');
    i = j;
  }
  t.lineHeight = { unit: 'PIXELS', value: n.lh };
  t.textAlignHorizontal = n.al || 'LEFT';
  const ruolo = ruoloTesto(nome, ctx);
  t.setPluginData('ruolo', ruolo);
  t.name = ['Headline', 'Sottotitolo'].includes(nome) ? nome : completo.replace(/[\n\u2028]/g, ' ').slice(0, 40);
  if (n.tight) {
    t.textAutoResize = 'WIDTH_AND_HEIGHT';
  } else {
    // margine di sicurezza: Figma non deve andare a capo dove il browser non lo fa
    const stretto = n.gw === undefined || n.w - n.gw < 4;
    t.resize(n.w + (stretto && n.al !== 'CENTER' ? 3 : 0), Math.max(1, n.h));
    t.textAutoResize = 'HEIGHT';
  }
  return t;
}
function decora(f, n) {
  const fills = [];
  if (n.bg) fills.push(pieno(n.bg));
  if (n.grad) for (const g of n.grad) fills.push(sfumatura(g, n.w, n.h));
  f.fills = fills;
  f.clipsContent = !!n.clip;
  if (n.rad) [f.topLeftRadius, f.topRightRadius, f.bottomRightRadius, f.bottomLeftRadius] = n.rad;
  if (n.shadow) {
    f.effects = n.shadow.map((s) => ({ type: 'DROP_SHADOW', color: Object.assign({ a: s.a }, rgb(s.c)), offset: { x: s.x, y: s.y }, radius: s.b, spread: s.s, visible: true, blendMode: 'NORMAL' }));
  }
  if (n.border) {
    f.strokes = [pieno(n.border)];
    f.strokeAlign = 'INSIDE';
    [f.strokeTopWeight, f.strokeRightWeight, f.strokeBottomWeight, f.strokeLeftWeight] = n.border.w;
  }
}
function coloraVettori(nodo) {
  for (const v of nodo.findAll(() => true)) {
    for (const prop of ['fills', 'strokes']) {
      if (!(prop in v) || !Array.isArray(v[prop]) || !v[prop].length) continue;
      v[prop] = v[prop].map((p) => (p.type === 'SOLID' ? pieno({ c: '#' + [p.color.r, p.color.g, p.color.b].map((x) => Math.round(x * 255).toString(16).padStart(2, '0')).join(''), a: p.opacity === undefined ? 1 : p.opacity }) : p));
    }
    v.name = 'Tracciato';
  }
}
function nomeIcona(svg) {
  if (/00b163/i.test(svg)) return 'Icona spunta';
  if (/ff8a73|d94a30|b8412a/i.test(svg)) return 'Icona avviso';
  if (/viewBox="0 0 16 20"/.test(svg)) return 'Icona allegato';
  return 'Icona freccia';
}
// componente per ogni risorsa grafica ripetuta: logo, icona Retica, icone vettoriali
function risorsa(n) {
  const chiave = n.t === 'img' ? `img:${n.img}` : `svg:${n.svg.replace(/ (width|height)="[^"]*"/g, '')}`;
  let c = componenti.get(chiave);
  if (!c) {
    c = figma.createComponent();
    c.resize(n.w, n.h);
    c.fills = [];
    c.clipsContent = false;
    let nome;
    if (n.t === 'img') {
      const r = figma.createRectangle();
      r.resize(n.w, n.h);
      r.fills = [{ type: 'IMAGE', imageHash: hashImmagine(n.img), scaleMode: 'FIT' }];
      r.name = 'Bitmap provvisoria (sostituire con SVG)';
      r.constraints = { horizontal: 'SCALE', vertical: 'SCALE' };
      c.appendChild(r);
      nome = n.img.includes('logo-retica') ? (n.img.includes('bianco') ? 'Logo Retica bianco' : 'Logo Retica') : 'Icona Retica';
    } else {
      const s = figma.createNodeFromSvg(n.svg);
      coloraVettori(s);
      for (const figlio of [...s.children]) { c.appendChild(figlio); if ('constraints' in figlio) figlio.constraints = { horizontal: 'SCALE', vertical: 'SCALE' }; }
      s.remove(); // contenitore temporaneo creato qui sopra
      nome = nomeIcona(n.svg);
    }
    posaComponente(c, nome);
    c.setPluginData(TAG, chiave);
    componenti.set(chiave, c);
  }
  const i = c.createInstance();
  if (Math.abs(i.width - n.w) > 0.01 || Math.abs(i.height - n.h) > 0.01) i.resize(n.w, n.h);
  i.name = n.t === 'img' ? (n.img.includes('logo') ? 'Logo' : 'Icona Retica') : nomeIcona(n.svg);
  return i;
}
function componente(n, nome, ctx) {
  const flessibile = !!FLESSIBILI[nome];
  if (!testiDi(n).length && !(n.k && n.k.length)) return null;
  const chiave = `${ctx.carosello ? 'c' : 's'}:${nome}:${JSON.stringify(firma(n, flessibile, true))}`;
  let c = componenti.get(chiave);
  if (!c) {
    c = figma.createComponent();
    riempi(c, n, nome, ctx);
    if (flessibile && n.al) {
      // il pulsante si allarga con il testo
      c.layoutMode = 'HORIZONTAL';
      c.paddingLeft = c.paddingRight = n.al.lead;
      c.primaryAxisAlignItems = 'MIN';
      c.primaryAxisSizingMode = 'AUTO';
      c.counterAxisSizingMode = 'FIXED';
    }
    posaComponente(c, FLESSIBILI[nome] || NOMI_COMP[nome] || nome);
    c.setPluginData(TAG, chiave);
    componenti.set(chiave, c);
    if (flessibile) {
      const primo = c.findOne((x) => x.type === 'TEXT');
      if (primo) {
        const prop = c.addComponentProperty('Testo', 'TEXT', primo.characters);
        primo.componentPropertyReferences = { characters: prop };
        c.setPluginData('prop', prop);
      }
    }
  }
  const ist = c.createInstance();
  ist.name = nome === 'Riga' ? 'Riga' : nome;
  const nuovi = testiDi(n);
  const presenti = ist.findAll((x) => x.type === 'TEXT');
  nuovi.forEach((d, k) => {
    const t = presenti[k];
    if (!t) return;
    const s = d.runs.map((r) => r.t).join('');
    if (t.characters === s) return;
    if (k === 0 && flessibile && c.getPluginData('prop')) { ist.setProperties({ [c.getPluginData('prop')]: s }); return; }
    t.characters = s;
    // ripristina colori e pesi degli intervalli (solo testi misti: un override inutile scollega lo stile)
    if (d.runs.length < 2) return;
    let i = 0;
    for (const r of d.runs) { t.setRangeFontName(i, i + r.t.length, fontDi(r)); t.setRangeFills(i, i + r.t.length, [pieno({ c: r.c, a: r.a })]); i += r.t.length; }
  });
  if (flessibile && n.al && Math.abs(ist.width - n.w) > 3) {
    ist.primaryAxisSizingMode = 'FIXED';
    ist.resize(n.w, n.h);
  }
  return ist;
}
// raggruppa le righe consecutive in "Tabella righe"
function conTabelle(n) {
  if (n.tabella || !n.k || !n.al || n.al.dir !== 'V') return n.k || [];
  const out = [];
  let gruppo = [];
  const chiudi = () => {
    if (gruppo.length > 1) {
      const x = Math.min(...gruppo.map((g) => g.x)), y = gruppo[0].y, ultimo = gruppo[gruppo.length - 1];
      const stacco = Math.max(0, gruppo[1].y - (gruppo[0].y + gruppo[0].h));
      out.push({
        t: 'box', tabella: true, x, y, w: Math.max(...gruppo.map((g) => g.x + g.w)) - x, h: ultimo.y + ultimo.h - y,
        pad: gruppo[0].pad, al: { dir: 'V', gap: stacco, lead: 0, cross: 'MIN', pc: 0 },
        k: gruppo.map((g) => Object.assign({}, g, { x: g.x - x, y: g.y - y, pad: undefined })),
      });
    } else out.push(...gruppo);
    gruppo = [];
  };
  for (const c of n.k) {
    if (!c.abs && classi(c).some((k) => ['row', 'tr', 'crow', 'mrow', 'ln'].includes(k))) gruppo.push(c);
    else { chiudi(); out.push(c); }
  }
  chiudi();
  return out;
}
function nodo(n, ctx) {
  if (n.tabella) {
    const f = figma.createFrame();
    riempi(f, n, 'Tabella righe', ctx);
    f.name = 'Tabella righe';
    return f;
  }
  const nome = nomeLivello(n, ctx);
  if (n.t === 'img' || n.t === 'svg') return risorsa(n);
  if (n.t === 'text') return testo(n, nome, ctx);
  if (n.tag === 'i' && !n.k && !classi(n).length) {
    const e = figma.createEllipse();
    e.resize(n.w, n.h);
    e.fills = n.bg ? [pieno(n.bg)] : [];
    e.name = 'Punto';
    return e;
  }
  if (COMPONIBILI.includes(nome) || FLESSIBILI[nome]) {
    const i = componente(n, nome, ctx);
    if (i) return i;
  }
  const f = figma.createFrame();
  riempi(f, n, nome, ctx);
  return f;
}
function riempi(f, n, nome, ctx) {
  f.name = nome;
  f.resize(Math.max(0.01, n.w), Math.max(0.01, n.h));
  decora(f, n);
  const c = classi(n);
  const figliCtx = {
    carosello: ctx.carosello,
    doc: ctx.doc || c.some((x) => DOCUMENTI.includes(x)),
    ruolo: ruoloContesto(nome) || ctx.ruolo,
  };
  const figli = conTabelle(n);
  if (nome === 'Documento') {
    const primo = testiDi(n).map((t) => t.runs.map((r) => r.t).join('')).join(' ');
    const tipo = /trasporto|DDT/.test(primo) ? 'DDT' : /doganal/i.test(primo) ? 'bolla doganale' : /Invoice|Fattura/.test(primo) ? 'fattura' : /Ordine/.test(primo) ? 'ordine' : /Listino/.test(primo) ? 'listino' : '';
    if (tipo) f.name = `Documento ${tipo}`;
  }
  const L = n.al;
  if (L) {
    const H = L.dir === 'H';
    f.layoutMode = H ? 'HORIZONTAL' : 'VERTICAL';
    f.primaryAxisSizingMode = 'FIXED';
    f.counterAxisSizingMode = 'FIXED';
    f.resize(Math.max(0.01, n.w), Math.max(0.01, n.h));
    f.itemSpacing = L.gap;
    f.strokesIncludedInLayout = false;
    f.paddingTop = H ? (L.cross === 'MIN' ? Math.max(0, L.pc) : 0) : L.lead;
    f.paddingLeft = H ? L.lead : (L.cross === 'MIN' ? Math.max(0, L.pc) : 0);
    f.paddingBottom = H && L.cross === 'MAX' ? L.pc : 0;
    f.paddingRight = !H && L.cross === 'MAX' ? L.pc : 0;
    f.counterAxisAlignItems = L.cross;
    f.primaryAxisAlignItems = 'MIN';
    if (L.between) { f.primaryAxisAlignItems = 'SPACE_BETWEEN'; f.paddingRight = L.lead; }
    const flusso = figli.filter((x) => !x.abs);
    // figli tutti allineati a sinistra: non vanno centrati, anche se il CSS li stirava a tutta larghezza
    if (!H && flusso.length && flusso.every((u) => u.x < 1)) f.counterAxisAlignItems = 'MIN';
    if (flusso.length === 1 && H) {
      const u = flusso[0];
      if (L.lead > 0 && Math.abs(n.w - u.x - u.w - u.x) <= 1.5) { f.primaryAxisAlignItems = 'CENTER'; f.paddingLeft = 0; }
    }
  }
  for (const d of figli) {
    const x = nodo(d, figliCtx);
    let posato = x;
    if (L && !d.abs && d.pad) {
      // margine non uniforme: un contenitore con padding, così il layout resta automatico
      const g = figma.createFrame();
      g.name = `${x.name} · margine`;
      g.fills = [];
      g.clipsContent = false;
      g.layoutMode = 'VERTICAL';
      g.primaryAxisSizingMode = 'AUTO';
      g.counterAxisSizingMode = 'AUTO';
      if (L.dir === 'H') { g.paddingLeft = d.pad.m; g.paddingTop = d.pad.c; } else { g.paddingTop = d.pad.m; g.paddingLeft = d.pad.c; }
      g.appendChild(x);
      posato = g;
    }
    f.appendChild(posato);
    if (d.abs && L) posato.layoutPositioning = 'ABSOLUTE';
    if (!L || d.abs) { posato.x = d.x; posato.y = d.y; }
    trasforma(posato, d);
  }
  if (nome === 'Testata' && L && L.dir === 'V') f.primaryAxisSizingMode = 'AUTO';
  if (n.hug && L && !n.border) {
    // la larghezza segue il testo (celle evidenziate, intestazioni)
    f.paddingRight = n.hug;
    if (L.dir === 'H') { f.primaryAxisSizingMode = 'AUTO'; f.primaryAxisAlignItems = 'MIN'; f.paddingLeft = L.lead; }
    else f.counterAxisSizingMode = 'AUTO';
  }
}
// scala e rotazione come nel CSS (attorno a transform-origin)
function trasforma(x, d) {
  const t = d.tf;
  if (!t) return;
  const [ox, oy] = t.o;
  if (Math.abs(t.s - 1) > 0.0001) x.rescale(t.s);
  if (Math.abs(t.r) > 0.01) {
    const a = (t.r * Math.PI) / 180, co = Math.cos(a), si = Math.sin(a);
    x.relativeTransform = [
      [co, -si, d.x + t.tx + ox - (co * ox - si * oy)],
      [si, co, d.y + t.ty + oy - (si * ox + co * oy)],
    ];
  } else if (!x.parent || !('layoutMode' in x.parent) || x.parent.layoutMode === 'NONE' || x.layoutPositioning === 'ABSOLUTE') {
    x.x = d.x + t.tx + ox * (1 - t.s);
    x.y = d.y + t.ty + oy * (1 - t.s);
  }
}

/* ---------- stili di testo (applicati alla fine, sui valori reali dopo la scala) ---------- */
const stili = new Map();
async function indicizzaStili() {
  for (const s of await figma.getLocalTextStylesAsync()) if (s.getPluginData(TAG)) stili.set(s.getPluginData(TAG), s);
}
const mezzo = (v) => Math.round(v * 2) / 2;
// Su un'istanza ridimensionata Figma riscala anche lo stile assegnato a mano: la scala verrebbe applicata due volte
const inIstanza = (n) => { for (let p = n.parent; p; p = p.parent) if (p.type === 'INSTANCE') return true; return false; };
async function applicaStili(frame) {
  for (const t of frame.findAllWithCriteria({ types: ['TEXT'] })) {
    if (inIstanza(t)) continue;
    const ruolo = t.getPluginData('ruolo') || 'Etichetta';
    for (const seg of t.getStyledTextSegments(['fontName', 'fontSize', 'lineHeight', 'letterSpacing', 'textCase'])) {
      const size = mezzo(seg.fontSize);
      const lh = mezzo(seg.lineHeight.unit === 'PIXELS' ? seg.lineHeight.value : size * 1.25);
      const ls = Math.round(seg.letterSpacing.value * 10) / 10;
      const chiave = [ruolo, seg.fontName.family, seg.fontName.style, size, lh, ls, seg.textCase].join('|');
      let s = stili.get(chiave);
      if (!s) {
        s = figma.createTextStyle();
        const maiuscolo = seg.textCase === 'UPPER' ? ' maiuscolo' : '';
        s.name = `${ruolo}/${size} · ${seg.fontName.family} ${seg.fontName.style}${maiuscolo} · i${lh}${ls ? ` s${ls}` : ''}`;
        s.fontName = seg.fontName;
        s.fontSize = size;
        s.lineHeight = { unit: 'PIXELS', value: lh };
        s.letterSpacing = { unit: 'PIXELS', value: ls };
        s.textCase = seg.textCase;
        s.setPluginData(TAG, chiave);
        stili.set(chiave, s);
      }
      await t.setRangeTextStyleIdAsync(seg.start, seg.end, s.id);
    }
  }
}

/* ---------- un frame esportabile ---------- */
async function creaFrame(id, nome) {
  const n = DATA.scenes[id];
  const ctx = { carosello: id.includes('-CAR'), doc: false, ruolo: null };
  const f = figma.createFrame();
  const radice = Object.assign({}, n);
  // Testata e Scena nello stesso flusso: se il testo si allunga, la grafica scende
  const testata = (n.k || []).find((c) => { const k = classi(c); return k.includes('head') || k.includes('txt'); });
  const scena = (n.k || []).find((c) => classi(c).includes('scene'));
  if (testata && scena) {
    delete radice.al;
    radice.k = n.k.filter((c) => c !== testata && c !== scena);
  }
  riempi(f, radice, nome, ctx);
  f.name = nome;
  if (testata && scena) {
    const s = scena.tf ? scena.tf.s : 1;
    const hb = testata.y + testata.h;
    const top = scena.y + (scena.tf ? scena.tf.ty + scena.tf.o[1] * (1 - s) : 0);
    const t = nodo(testata, ctx);
    const g = nodo(scena, ctx);
    if (s !== 1) g.rescale(s);
    f.insertChild(0, t);
    f.insertChild(1, g);
    if (top >= hb) {
      const fissi = f.children.filter((c) => c !== t && c !== g).map((c) => ({ c, x: c.x, y: c.y }));
      f.layoutMode = 'VERTICAL';
      f.primaryAxisSizingMode = 'FIXED';
      f.counterAxisSizingMode = 'FIXED';
      f.resize(n.w, n.h);
      f.counterAxisAlignItems = 'CENTER';
      f.paddingTop = testata.y;
      f.itemSpacing = top - hb;
      for (const { c, x, y } of fissi) { c.layoutPositioning = 'ABSOLUTE'; c.x = x; c.y = y; }
    } else {
      t.x = testata.x; t.y = testata.y;
      g.x = scena.x + (scena.tf ? scena.tf.tx + scena.tf.o[0] * (1 - s) : 0); g.y = top;
    }
  }
  f.clipsContent = true;
  f.exportSettings = [{ format: 'PNG', constraint: { type: 'SCALE', value: 1 } }];
  await applicaStili(f);
  return f;
}

/* ---------- pagine, sezioni, etichette ---------- */
async function pagina(nome) {
  let p = figma.root.children.find((x) => x.getPluginData(TAG) === nome);
  if (!p) {
    p = figma.createPage();
    p.name = figma.root.children.some((x) => x !== p && x.name === nome) ? `${nome} (Retica)` : nome;
    p.setPluginData(TAG, nome);
  }
  p.setPluginData('versione', VERSIONE); // anche sulle pagine riusate, altrimenti il prossimo avvio rifarebbe tutto
  await p.loadAsync();
  return p;
}
function paragrafo(s, size, w, grassetto) {
  const t = figma.createText();
  t.fontName = grassetto ? FONT['Nunito|800'] : FONT['Nunito|600'];
  t.fontSize = size;
  t.characters = s;
  t.fills = [pieno({ c: '#222438', a: 1 })];
  t.resize(w, size * 1.4);
  t.textAutoResize = 'HEIGHT';
  return t;
}
function etichetta(meta, w) {
  const f = figma.createFrame();
  f.name = 'Etichetta stato e post';
  f.layoutMode = 'VERTICAL';
  f.itemSpacing = 12;
  f.paddingTop = f.paddingBottom = f.paddingLeft = f.paddingRight = 24;
  f.resize(w, 10);
  f.primaryAxisSizingMode = 'AUTO';
  f.counterAxisSizingMode = 'FIXED';
  f.cornerRadius = 16;
  f.fills = [pieno({ c: meta.verifica ? '#fdeee9' : '#ffffff', a: 1 })];
  for (const [s, size, b] of [[meta.stato, 28, true], ['Post LinkedIn', 20, true], [meta.post, 22, false], [meta.note, 18, false]]) {
    if (!s) continue;
    const t = paragrafo(s, size, w - 48, b);
    f.appendChild(t);
  }
  return f;
}
const MARGINE = 80;
async function creaSezione(ins, page, y) {
  let sez = page.children.find((c) => c.type === 'SECTION' && c.getPluginData(TAG) === ins.id);
  if (sez) return { sez, nuova: false };
  await figma.setCurrentPageAsync(page);
  sez = figma.createSection();
  sez.name = ins.titolo;
  sez.setPluginData(TAG, ins.id);
  const primaDi = new Set(page.children.map((c) => c.id));
  try {
    let alto = 0, largo = 0;
    for (const fila of ins.file) {
      let x = MARGINE, hFila = 0;
      for (const [id, nome] of fila.frame) {
        const f = await creaFrame(id, nome);
        sez.appendChild(f);
        f.x = x; f.y = MARGINE + alto;
        x += f.width + fila.passo;
        hFila = Math.max(hFila, f.height);
      }
      largo = Math.max(largo, x - fila.passo + MARGINE);
      alto += hFila + MARGINE;
    }
    const e = etichetta(ins, largo - MARGINE * 2);
    sez.appendChild(e);
    e.x = MARGINE; e.y = MARGINE + alto;
    sez.resizeWithoutConstraints(largo, MARGINE + alto + e.height + MARGINE);
    sez.x = ins.col; sez.y = y;
  } catch (err) {
    // rimuove solo la sezione incompleta e i pezzi appena creati dal plugin
    for (const c of [...page.children]) if (c === sez || !primaDi.has(c.id)) c.remove();
    throw err;
  }
  return { sez, nuova: true };
}
async function indice(page, inserzioni) {
  await figma.setCurrentPageAsync(page);
  const vecchio = page.children.find((c) => c.getPluginData(TAG) === 'indice');
  if (vecchio) vecchio.remove(); // l'indice è generato dal plugin e viene rifatto
  const f = figma.createFrame();
  f.name = 'Indice inserzioni';
  f.setPluginData(TAG, 'indice');
  f.layoutMode = 'VERTICAL';
  f.itemSpacing = 10;
  f.paddingTop = f.paddingBottom = f.paddingLeft = f.paddingRight = 60;
  f.resize(1700, 10);
  f.primaryAxisSizingMode = 'AUTO';
  f.counterAxisSizingMode = 'FIXED';
  f.fills = [pieno({ c: '#ffffff', a: 1 })];
  f.appendChild(paragrafo('Retica · Inserzioni LinkedIn (27)', 40, 1580, true));
  for (const ins of inserzioni) {
    const riga = figma.createFrame();
    riga.name = `Riga ${ins.id}`;
    riga.layoutMode = 'HORIZONTAL';
    riga.itemSpacing = 20;
    riga.resize(1580, 30);
    riga.primaryAxisSizingMode = 'FIXED';
    riga.counterAxisSizingMode = 'AUTO';
    riga.fills = [];
    for (const [s, w, b] of [[ins.id, 120, true], [ins.prodotto, 520, false], [ins.target, 280, false], [ins.statoBreve, 600, ins.verifica]]) riga.appendChild(paragrafo(s, 18, w, b));
    f.appendChild(riga);
  }
  page.appendChild(f);
}

function rapporto() {
  const testo_ = log.join('\n').replace(/&/g, '&amp;').replace(/</g, '&lt;');
  figma.showUI(`<body style="font:12px sans-serif;margin:12px"><b>Rapporto</b><textarea style="width:100%;height:320px;margin-top:8px">${testo_}</textarea></body>`, { width: 520, height: 400 });
}

// toglie solo ciò che porta il marchio del plugin, per poter rifare la prova
async function cancella() {
  await figma.loadAllPagesAsync();
  const nostre = figma.root.children.filter((p) => p.getPluginData(TAG));
  const altra = figma.root.children.find((p) => !p.getPluginData(TAG));
  if (altra) await figma.setCurrentPageAsync(altra);
  // prima le inserzioni e l'indice, per ultimi i componenti
  nostre.sort((a, b) => Number(a.name.includes('Componenti')) - Number(b.name.includes('Componenti')));
  let tolte = 0;
  for (const p of nostre) {
    for (const c of [...p.children]) if (c.getPluginData(TAG)) c.remove();
    if (!p.children.length && figma.root.children.length > 1 && p !== figma.currentPage) { p.remove(); tolte++; }
    else nota(`Pagina «${p.name}» lasciata: contiene elementi non creati dal plugin`);
  }
  for (const s of await figma.getLocalTextStylesAsync()) if (s.getPluginData(TAG)) s.remove();
  for (const c of await figma.variables.getLocalVariableCollectionsAsync()) if (c.getPluginData(TAG)) c.remove();
  nota(`Rimossa la versione precedente: ${tolte} pagine, con stili e variabili del plugin.`);
}

async function main() {
  await figma.loadAllPagesAsync();
  // ciò che ha creato una versione precedente del plugin va rifatto, non riusato
  if (figma.root.children.some((p) => p.getPluginData(TAG) && p.getPluginData('versione') !== VERSIONE)) await cancella();
  await preparaFont();
  await preparaColori();
  await indicizzaStili();
  const pIndice = await pagina('00 — Indice');
  const pSingole = await pagina('01 — Immagini singole');
  const pCaroselli = await pagina('02 — Caroselli');
  paginaComponenti = await pagina('🧩 Componenti');
  await indicizzaComponenti();

  const scelte = DATA.inserzioni;
  let fatte = 0, errori = 0;
  for (const ins of scelte) {
    const page = ins.id.endsWith('CAR') ? pCaroselli : pSingole;
    figma.notify(`Creo ${ins.id}…`, { timeout: 2000 });
    try {
      // riga = prodotto: la posizione è fissa, così le esecuzioni successive non si sovrappongono
      const { nuova } = await creaSezione(ins, page, ins.riga * ins.passoRiga);
      if (nuova) {
        fatte++;
        if (fatte % 5 === 0) await figma.saveVersionHistoryAsync(`Retica: ${fatte} inserzioni`);
      } else nota(`${ins.id}: già presente, non ricreata`);
    } catch (e) {
      errori++;
      nota(`ERRORE ${ins.id}: ${e && e.message ? e.message : e}`);
    }
  }
  await figma.setCurrentPageAsync(paginaComponenti);
  for (const c of paginaComponenti.children) if (c.type === 'COMPONENT' && c.getPluginData(TAG)) await applicaStili(c);
  await indice(pIndice, DATA.inserzioni);
  await figma.saveVersionHistoryAsync(`Retica: importazione completa, ${fatte} inserzioni`);
  await figma.setCurrentPageAsync(pIndice);
  log.unshift(`Inserzioni create: ${fatte}. Errori: ${errori}. Variabili colore: ${variabili.size}. Stili di testo: ${stili.size}. Componenti: ${componenti.size}.`);
  nota('Logo e icona Retica sono bitmap provvisorie: sostituirle con l\'SVG originale nella pagina Componenti.');
  rapporto();
}
main().catch((e) => { log.push(`ERRORE GENERALE: ${e && e.stack ? e.stack : e}`); rapporto(); });
