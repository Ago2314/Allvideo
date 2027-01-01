# Test di Allvideo 3.0 (31/12/2026, Linux, CPU senza GPU)

Voce: Kokoro if_sara. Sync = quota delle parole del copione riconosciute nell'audio da Parakeet v3 (non è un errore in millisecondi). Audio non ascoltato da una persona. Gli storyboard sono scritti a mano: non provano il percorso da una sola frase.

## 1. Installazione pulita: SUPERATA
Cartella dati nuova: `prepara voce cas stili pixel manim cinema onetake`, modelli scaricati e impronte verificate. Il browser e i programmi di sistema erano già presenti.

## 2. Riconoscimento di /allvideo: SUPERATO
Claude Code 2.1.358, utente di prova: `allvideo` compare tra skill e comandi all'avvio. Con chiave finta: l'esecuzione della skill da parte del modello non è stata provata.

## 3-doctor: SUPERATO
- comando: doctor; motore: -
- errori: chiedeva 3 GB liberi anche a installazione fatta; correzioni: soglia 1 GB dopo l'installazione

## 4-dieci-secondi: SUPERATO
- comando: produci 1-dieci-secondi.json; motore: cas
- 10.00 s, 1080x1920, 30/1 fps, voce sì, sync 100%
- errori: nessuno nell'esecuzione finale; correzioni: -

## 13-sicurezza: SUPERATO
- comando: controlli automatici; motore: -
- errori: mancavano i file di licenza; correzioni: aggiunti

## 12-reinstalla: SUPERATO
- comando: installa, disinstalla, installa; motore: -
- errori: nessuno; correzioni: -

## 5-explainer: SUPERATO
- comando: produci 2-explainer.json; motore: manim (6 scene)
- 32.23 s, 1080x1920, 30/1 fps, voce sì, sync 99%
- errori: forme sopra i titoli; la cache riusava clip vecchie; correzioni: scene corrette; la cache controlla il contenuto dei file

## 6-lancio: SUPERATO
- comando: produci 3-lancio.json; motore: cas, pixel
- 12.90 s, 1080x1920, 30/1 fps, voce sì, sync 94%
- errori: nessuno; correzioni: -

## 7-stile-ukiyoe: SUPERATO
- comando: produci 4-stile-ukiyoe.json; motore: stili 33-ukiyo-e
- 7.17 s, 1080x1920, 30/1 fps, voce sì, sync 96%
- errori: font web non raggiungibili; correzioni: font di sistema

## 8-anteprime: SUPERATO
- comando: anteprime + scegli 3 + produci; motore: kurzgesagt, ukiyo-e, fire/torch
- 3.20 s, 1080x1920, 30/1 fps, voce sì, sync 100%
- errori: nessuno; correzioni: -

## 9-fallback: SUPERATO
- comando: produci 6-fallback.json; motore: cas non valido -> pixel
- 4.40 s, 1080x1920, 30/1 fps, voce sì, sync 91%
- errori: errore provocato; correzioni: fallback automatico

## 10-riferimento: SUPERATO
- comando: riferimento + produci; motore: cas dan-koe (scelto a mano)
- 3.93 s, 1080x1920, 30/1 fps, voce sì, sync 100%
- errori: nessuno; correzioni: -

## 15-onetake: SUPERATO
- comando: produci; motore: onetake
- 3.07 s, 1080x1920, 30/1 fps, voce sì, sync 100%
- errori: contenuto di esempio in inglese, 16:9; correzioni: non corretto: serve una composizione su misura

## 16-cinema: SUPERATO
- comando: produci; motore: cinema
- 3.10 s, 1080x1920, 30/1 fps, voce sì, sync 100%
- errori: contenuto di esempio in inglese; correzioni: non corretto: serve una scena su misura

## 17-filmato: SUPERATO
- comando: produci; motore: filmato
- 3.10 s, 1080x1920, 30/1 fps, voce sì, sync 100%
- errori: nessuno; correzioni: -

## 18-manim-hyperframes: SUPERATO
- comando: produci 8-manim-hyperframes.json; motore: manim, hyperframes
- 6.17 s, 1080x1920, 30/1 fps, voce sì, sync 93%
- errori: nessuno; correzioni: -

## 11-3d: SUPERATO
- comando: produci; motore: cas map-route
- 4.13 s, 1080x1920, 30/1 fps, voce sì, sync 100%
- errori: etichette del modello in inglese; correzioni: non corrette in questo test

## 14. macOS: NON ESEGUITO
Pronti `tests/test_mac.command` e `.github/workflows/test-mac.yml`, mai eseguiti.
