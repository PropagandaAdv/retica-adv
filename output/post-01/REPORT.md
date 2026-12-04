# Retica · Post 1 — Inserimento DDT manuale (Logistica e Trasporto)
Versione: Problema → Soluzione. Pronto per approvazione. **Aggiornato alle linee guida LinkedIn (safe zone), vedi `../LINEE-GUIDA-LINKEDIN.md`.** Nulla è stato pubblicato; Campaign Manager non toccato.

## 1. Headline (grafica)
| # | Headline | Parole |
|---|----------|--------|
| **1 (scelta)** | **DDT inseriti a mano? Retica li legge per te.** | 8 |
| 2 | Dal DDT al gestionale, senza ritrascrivere. | 6 |
| 3 | Meno trascrizione: i tuoi DDT arrivano già nel gestionale. | 9 |

**Perché la 1:** la domanda nomina il problema in 3 parole e la risposta è il beneficio ("per te", tono caldo, nessun linguaggio da venditore). Rispecchia il copy approvato (lettura + estrazione) senza promettere risultati misurabili, che le altre due sfiorano ("senza", "già").
Microcopy grafica: "Oggi: tutto a mano" / "Con Retica: in automatico" / "Riconosciuto", "Importato" (stati presenti nell'interfaccia Retica) / CTA "Richiedi una demo" (A) e "Richiedi una demo sui tuoi DDT" (B, frase dal copy approvato).

## 2. Razionale visivo
- **Un solo gesto leggibile a colpo d'occhio:** DDT cartaceo sopra/sinistra (riga evidenziata in corallo + cursore = trascrizione a mano) → badge Retica con campi che "volano" → pannello gestionale sotto/destra con righe spuntate (sollievo). Corallo = problema, blu Retica = soluzione: lo schema colore resta uguale in tutta la serie.
- **Niente stock:** documenti e pannelli stilizzati, con font tondo (Comfortaa) che richiama l'interfaccia reale di Retica. Dati d'esempio fittizi ("Trasporti Esempio Srl", "Magazzini Verdi Spa"): nessun cliente reale.
- **Carosello:** 1 problema (DDT + pannello vuoto da compilare) → 2 Retica legge (scansione) → 3 estrae (campi evidenziati con i colori degli evidenziatori del sito + legenda) → 4 dati nel gestionale + CTA.
- **Sistema riusabile (post 2–9):** `tokens.css` + `base.css` (componenti: documento cartaceo, pannello gestionale, tag, chip, badge, CTA, logo) e `build.py` con i dati in un'unica struttura `DATA`. Per un nuovo post si cambiano headline, dati documento e (se serve) il componente documento. Template card carosello con testata (logo + n/4), puntini e "Scorri" già pronti.

## 3. Opzione consigliata: **B, carosello**
Il tema è un processo (leggi → estrai → importa) e il carosello lo racconta in 4 passaggi, con il campo evidenziato come "prova" visiva; permette anche di dire "gestionale che usi già" senza affollare. Contro: la card 1 da sola deve fare il gancio ed è meno immediata. **Alternativa:** la A (immagine singola 1200×1200) se si vuole il messaggio completo in un colpo solo (si legge anche scrollando veloce). Consiglio: pubblicare entrambe e confrontarle in test A/B con lo stesso copy (decisione del cliente).

## 4. Brand identity applicata (dettaglio in `brand-tokens.json`)
Fonte: https://retica.ai/ (HTML home, `style_dynamic.css`, logo, screenshot prodotto).
- Colori **[VERIFICATO]**: navy `#222438`, viola `#58468c`, corallo `#ff8a73`, `#0c4da2`, fondi `#f5f6ff`/`#e7ecfc`, grigio `#716c80`, verde `#00b163`; blu logo `#4778E5` **[VERIFICATO, campionato dal logo]**.
- **[DERIVATO]** per AA: blu CTA `#2F5FD0` (bianco su `#4778E5` è 4.1:1, sotto soglia), verde testo `#007a45`, corallo testo `#B8412A`.
- Font **[VERIFICATO]** Poppins (titoli) e Nunito (corpo) caricati dal sito; Comfortaa solo nei documenti/pannelli, riconosciuto dagli screenshot prodotto **[STIMA]**.
- **Logo:** `/assets/cliente/Swifty-nero.png` non presente nell'ambiente → usato il logo Retica del sito (PNG 280×74, copia in `/assets/retica/`). Usato a 140 px (risoluzione nativa @2x), mai dominante.
- **Reference del cliente:** nessuna immagine in `/assets/cliente/` (la cartella non esiste). Non ho potuto riprendere indicazioni di stile da una reference "Gemini_Generated_Image…". Mi sono basato sugli screenshot prodotto del sito (schede flottanti con campi, stato "Riconosciuto", evidenziatori colorati sull'ordine di acquisto). Se la reference esiste, mandatela: si adegua solo lo strato visivo.

## 5. Controllo qualità
- **Formati e safe zone LinkedIn** (regola per tutti i post): **A immagine singola 1200×1200**, margini 120 px su ogni lato; **B carosello formato documento 1080×1350**, margini 90 px sopra e ai lati, 130 px sotto (+ `B-carosello-documento.pdf` multipagina, 0,6 MB). Il 4:5 singolo non è nelle specifiche LinkedIn indicate: tolto dai deliverable. Il carosello immagini 1080×1080 (100/120/100/100) si ricava dallo stesso template se serve.
- **Verifica automatica** (`sorgenti/check_safe.js`): nessun elemento esce dalla safe zone; logo e CTA restano sopra il margine inferiore, quindi non confliggono col pulsante LinkedIn né con barra/puntini del carosello.
- **Dimensioni** (verificate con PIL): A-1x1 1200×1200, B-card 01–04 1080×1350. Render a 2x in `grafiche/hires/`, riduzione al formato esatto per i file finali.
- **Ispezione visiva** di ogni PNG: nessun refuso, nessun testo tagliato; corretti in corso d'opera sovrapposizioni (CTA su pannello, tag su staffe nella card 2, legenda campi card 3).
- **Contrasto WCAG AA** (calcolato): navy/sfondo 13.5, blu-ink/sfondo 5.1, corallo-ink 4.9, navy su corallo 6.6, CTA bianco/blu-ink 5.7, verde-ink 5.4, testo doc secondario 7.0, bianco su viola 7.9. Tutto ≥ 4.5.
- **Testo in grafica:** headline 8 parole (A) / 3–4 per card (B); testo ben sotto il 20% dell'area. Il testo dei documenti è parte del visual (decorativo, dati d'esempio).
- **Copy:** la descrizione nei mockup è il testo approvato, troncato a 147 caratteri + "…altro" (non modificato).
- **Leggibilità mobile:** headline 60–78 px su 1080 (≈ 22–29 px sul telefono). Il testo dentro i documenti (22–26 px) è illustrativo.

## 6. Etichette dei claim
| Claim in grafica | Etichetta |
|---|---|
| Retica legge documenti, estrae dati, li rende disponibili al gestionale | [VERIFICATO] copy approvato + retica.ai ("trasformarli in dati leggibili dal tuo gestionale") |
| Funziona con qualunque layout ("Qualunque sia il layout del documento: testi, tabelle e righe articolo") | [VERIFICATO] retica.ai ("riconoscere testi, tabelle e informazioni indipendentemente dalla struttura del documento") |
| "Esporta in CSV · XML · JSON" | [VERIFICATO] retica.ai ("file CSV, XML o JSON leggibili dal tuo gestionale") |
| "Pensato per il gestionale che usi già" | [VERIFICATO] home ("importazione di qualsiasi documento sul tuo gestionale") + copy approvato ("senza sostituire i tuoi sistemi"); [DA CONFERMARE] compatibilità con singoli gestionali |
| Stati "Riconosciuto" / "Importato" | "Riconosciuto" [VERIFICATO] screenshot prodotto; "Importato" [STIMA] (stato d'esempio, sul sito compare "Importato il") |
| Dati dei documenti (aziende, articoli, quantità) | Fittizi, per illustrazione |
| Percentuali di risparmio, ore, n. clienti | **Non usati** (nessun numero in grafica) |

## 7. Da confermare col cliente [DA CONFERMARE]
1. Logo ufficiale in alta risoluzione / SVG (`Swifty-nero.png` non ricevuto; quello del sito è 280 px).
2. Reference del cliente (Gemini…): esiste? Va ripresa?
3. Possiamo mostrare il pannello come "Gestionale" generico (non un ERP specifico)? Si può citare qualche gestionale compatibile (es. SAP compare nella testimonianza Carraro sul sito)?
4. "Importato" come stato nell'interfaccia reale; "Riconosciuto" nel prodotto è confermato.
5. CTA "Richiedi una demo sui tuoi DDT" nella card 4 e il testo "Richiedi demo" del pulsante LinkedIn (nome del bottone nel formato scelto).
6. Mockup feed: avatar = icona del logo Retica; nome pagina "Retica" e "Sponsorizzato" da verificare sulla pagina aziendale reale. Cornice generica, senza logo LinkedIn né contatori.
7. Titolo/dominio nella barra link sotto l'immagine nei mockup ("retica.ai · Retica legge i tuoi DDT"): da definire in Campaign Manager.
8. Uso del corallo (colore del sito, ma raro) come colore "problema" per tutta la serie; conferma che non è troppo "allarmante" per il tono caldo richiesto.
9. Scelta finale A o B.

## 8. File
```
grafiche/        A-1x1.png (1200×1200)  B-card-01…04.png (1080×1350)  B-carosello-documento.pdf  (+ hires/ @2x)
mockup-feed/     {A-1x1, B-carosello}-{desktop,mobile}.png  +  B-panoramica.png
sorgenti/        tokens.css  base.css  build.py  mockup.css  mockup_build.py  render.js  render_mockup.js  downscale.py  check_safe.js  + HTML + fonts/ assets/
brand-tokens.json
```
Rigenerare: `cd sorgenti && python3 build.py && node render.js && python3 -I downscale.py && node check_safe.js && python3 mockup_build.py && node render_mockup.js`
(Percorso richiesto `/output/post-01`: nell'ambiente cloud è un collegamento a `/home/user/retica-adv/output/post-01`.)
