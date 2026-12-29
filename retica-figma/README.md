# Plugin Figma · Inserzioni LinkedIn Retica

Ricrea nel file Figma del cliente le 27 inserzioni (108 frame) come livelli modificabili. **Non è ancora stato eseguito in Figma**: è stato provato solo con una simulazione.

## Come eseguirlo (Figma desktop)

1. Sul GitHub del repository, branch `claude/friendly-goodall-h5740i`, scarica `retica-figma/plugin/manifest.json` e `code.js` nella stessa cartella.
2. Apri il file «Retica» in Figma desktop. Serve il permesso di modifica.
3. Menu → Plugins → Development → **Import plugin from manifest…** e scegli `manifest.json`.
4. Plugins → Development → Retica → **1. Prova: P01-PS e carosello P01**.
5. Controlla la prova (vedi sotto). Solo dopo lancia **2. Crea tutte le altre inserzioni**.

Non modificare il file mentre il plugin lavora. Alla fine compare un rapporto: copialo, soprattutto se contiene righe `ERRORE` o `Font mancante`.

Il plugin aggiunge quattro pagine (`00 — Indice`, `01 — Immagini singole`, `02 — Caroselli`, `🧩 Componenti`). Non cancella né modifica ciò che era già nel file, non condivide e non invia nulla. Con un piano Figma Starter il limite di pagine blocca l'esecuzione.

## Controllo della prova

Seleziona i frame di `P01-PS` e `P01-CAR`, Export (PNG 1x è già impostato) e rimanda i file in chat insieme al rapporto. Li confronto con le PNG approvate, correggo il plugin e salvo gli affiancati in `retica-figma/report/`.

Per rifare la prova dopo una correzione lancia prima **Cancella quanto creato dal plugin**: toglie solo pagine, stili e variabili creati da lui. Senza questo passaggio il plugin non ricrea ciò che trova già.

## Stato delle verifiche

| Verifica | Esito |
|---|---|
| Gli HTML sorgente riproducono le PNG approvate (108 frame) | Sì, differenza massima 0,6% dei pixel |
| I dati estratti, ridisegnati nel browser, riproducono le PNG | Sì, differenza massima 1,1% dei pixel |
| Il plugin arriva in fondo in una simulazione di Figma | 27 inserzioni, 0 errori |
| Prima prova in Figma (P01-PS e carosello P01, 10 frame) | Eseguita senza errori. Differenza 0,4–3% dei pixel; corretti testi dei documenti rimpiccioliti, titoli rientrati e tondo dell'icona |
| Resa in Figma dopo le correzioni | **Da verificare** |
| Modifica di prova sulle headline | **Da verificare** |

## Report delle inserzioni

- **v2:** 10 immagini singole (P01-S, P02-PS, P03-PS, P03-S, P04-PS, P04-S, P05-S, P07-S, P09-PS, P09-S) e le card 1:1 dei 9 caroselli.
- **v1 con testo già approvato:** P01-PS, P02-S, P05-PS, P06-PS, P06-S, P07-PS, P08-PS, P08-S.
- **v1 non aggiornate:** tutte le card 4:5 dei caroselli (seconda fila, nome `(v1)`).
- **Da verificare prima della pubblicazione:** P02, P08, P09.
- **Testi dei post da allineare:** P03-PS e P03-S parlano di trasporti, P04-PS e P04-S di fatture generiche. Le immagini dicono «ordini clienti» e «fatture estere».
- **Testi dei post dei caroselli:** vengono dalla versione precedente del docx 04.

### Elementi raster

Logo Retica e icona Retica (badge) sono bitmap: non ho trovato un SVG. Sono componenti «provvisori»: sostituendo il contenuto del componente principale con l'SVG, cambiano ovunque.

### Font

Poppins, Nunito, Comfortaa. Se Figma non ne trova uno, il plugin usa Inter e lo scrive nel rapporto.

### Limiti noti

- Molti componenti (circa 470, soprattutto righe di tabella) e stili di testo (circa 150): documenti e scale cambiano da un'inserzione all'altra.
- CTA, numerazione e navigazione hanno più varianti, una per formato.
- I testi su più righe hanno gli a capo fissati come nella PNG: riscrivendoli si possono togliere.

## Bozza di email per Gianluca (da NON inviare prima del controllo)

> **Oggetto:** Sorgenti Figma delle inserzioni LinkedIn
>
> Ciao Gianluca,
> nel file Figma «Retica» trovi le inserzioni come livelli modificabili. La pagina «00 — Indice» elenca le 27 inserzioni con il loro stato; le immagini singole e i caroselli sono su due pagine separate, una sezione per inserzione, con il testo del post accanto.
> Logo, pulsanti, elementi dei documenti e colori sono componenti e variabili condivisi: modificando il componente principale o la variabile, la modifica si propaga dove sono usati. Logo e icona sono per ora immagini: se ci mandi l'SVG originale li sostituiamo.
> Per modificare i testi senza sostituzioni installa Poppins, Nunito e Comfortaa (Google Fonts).
> Per esportare: seleziona il frame e usa Export → PNG.
> P02, P08 e P09 vanno verificate prima della pubblicazione. Le card 4:5 dei caroselli sono della versione precedente.
>
> Giovanni

## Rigenerare `code.js`

I sorgenti sono in `build/`. `diff.js`, `extract.js`, `replay.js` e `cmpimg.py` vanno copiati in una cartella di lavoro che contenga `v1/` (archivio di `claude/blissful-babbage-q7ff1y`) e `v2/` (archivio di `claude/funny-ritchie-l1h5sg`, con le card generate da `cards.py`). Poi: `node extract.js` e `node <repo>/retica-figma/build/build.js <cartella di lavoro>`.
