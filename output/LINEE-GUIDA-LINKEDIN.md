# Linee guida grafiche ADV — SOLO LinkedIn (valide per tutti i post)
Regola del cliente/agenzia: abbondanze (safe zone) su tutti i lati, così la grafica non va in conflitto con CTA e interfaccia delle inserzioni.

**Generale:** RGB, 72–150 DPI, export PNG (o JPG q85–90). Nessun bleed: file al formato esatto, margini come guide interne. Testi, loghi e CTA grafiche mai fuori safe zone; lo sfondo arriva fino ai bordi. Nei caroselli niente testo a cavallo tra due schede.

| Formato LinkedIn | Tavola (px) | Alto | Basso | Dx / Sx |
|---|---|---|---|---|
| Immagine singola 1:1 (consigliata) | 1200 × 1200 | 120 | 120 | 120 |
| Immagine singola 1.91:1 | 1200 × 628 | 120 | 120 | 120 |
| Carosello immagini | 1080 × 1080 | 100 | 120 | 100 |
| Carosello documenti (PDF multipagina) | 1080 × 1350 | 90 | 130 | 90 |

Nel Post 1: singola = 1200×1200; carosello = formato documento/PDF 1080×1350 (+ PDF multipagina).
Controllo automatico: `sorgenti/check_safe.js` (fallisce se un elemento esce dalla safe zone). Nel template: `build.py → SAFE` e `fit()`.
