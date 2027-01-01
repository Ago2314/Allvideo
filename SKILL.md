---
name: allvideo
description: Crea video MP4 verticali narrati in italiano da una descrizione, con voce, sottotitoli parola per parola, stili del catalogo, anteprime e controllo qualità. Usare per /allvideo o quando si chiede di creare un video.
---

# Allvideo

`A` = `python3 <cartella-skill>/scripts/allvideo.py`. Esegui tu i comandi: l'utente non usa il Terminale.

| Richiesta | Azione |
|---|---|
| `/allvideo [descrizione]` | workflows/produzione.md |
| `--tipi` | `A tipi` (`--tutti` per i nomi) |
| `--tipo [nome]` / `--skill [nome]` | `A risolvi "nome"`, poi produzione |
| `--anteprime` | workflows/anteprime.md |
| `--riferimento [file]` | workflows/riferimento.md |
| `--doctor` | `A doctor` |
| `--installa` | workflows/installazione.md |
| `--disinstalla` | `A disinstalla` mostra cosa elimina; dopo conferma aggiungi `--si` (`--tutto` per i dati) |
| `--aggiorna` | workflows/aggiornamento.md |
| `--test [nome]` | `A test [nome]` |
| `--versione` | `A versione` |

Errori: workflows/problemi.md.

## Regole
- Installa solo i motori che servono (`A prepara voce cas`). Chiedi permesso per programmi di sistema, costi, API key, account.
- Guarda STATO.md: se la voce richiesta è "solo riferimento" o "non disponibile", dillo e proponi un motore testato.
- Se scatta un fallback (anche quello automatico) o il motore `riserva`, dichiaralo. `riserva` richiede il consenso (`--consenti-riserva`).
- Licenze: `onetake` solo uso non commerciale; Remotion (`stili`) a pagamento per alcune aziende. Chiedi l'uso prima di sceglierli.
- Le scene che scrivi sono codice eseguito sul computer: niente rete, niente scritture fuori dalla cartella di lavoro.
