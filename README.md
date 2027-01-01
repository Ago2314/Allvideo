# Allvideo 3.0

Scrivi `/allvideo` e la descrizione: Claude scrive copione e scene, Allvideo genera voce italiana e sottotitoli parola per parola e produce un MP4 1080x1920.

**Stato:** provato su Linux. **Mai provato su macOS.** Dettaglio delle 34 voci in [STATO.md](STATO.md), risultati in [tests/REPORT.md](tests/REPORT.md).

## Installazione senza Terminale
Scarica `Allvideo.zip`, apri Claude Code e scrivi:

> Estrai Allvideo.zip che è in Download, leggi workflows/installazione.md e installa Allvideo. Poi esegui i test su Mac e mostrami il rapporto.

Servono Python 3.11-3.13, Node, FFmpeg e circa 4 GB liberi. Claude chiede conferma prima di installare programmi di sistema.

## Comandi
`/allvideo [descrizione]` · `--tipi` · `--tipo [nome]` · `--skill [nome]` · `--anteprime` · `--riferimento [file]` · `--doctor` · `--aggiorna` · `--installa` · `--disinstalla` · `--test` · `--versione`

Esempi: `/allvideo perché il cielo è blu` · `/allvideo --tipo 33-ukiyo-e il rito del chai`

## Motori
| Motore | Cosa fa |
|---|---|
| cas | 13 modelli con testi e dati modificabili |
| stili | 39 stili; quelli pronti raccontano il chai, altri soggetti richiedono codice |
| pixel | 264 effetti pixel-art |
| manim, hyperframes | scene scritte su misura |
| cinema | film a camera continua (cinematic-skill) |
| onetake | piano sequenza, solo uso non commerciale |
| filmato | taglio e adattamento di un tuo video |

Non ogni singolo stile o effetto è stato provato.

## Limiti veri
- La qualità per un argomento nuovo dipende dalle scene che Claude scrive in quel momento; il percorso da una sola frase non ha un test automatico.
- Il controllo automatico guarda durata, formato, audio, fermi, neri e sottotitoli, non ortografia o bellezza: vanno guardati i fotogrammi.
- Audio mai ascoltato da una persona. La percentuale di sincronia conta le parole riconosciute, non misura l'errore in millisecondi.
- Musica: un accordo sintetico e un soffio ai cambi scena.
- Stili 3D lenti senza GPU. Nessun aggiornamento automatico della skill.

## Rimozione
Chiedi a Claude Code: «/allvideo --disinstalla» (con `--tutto` elimina anche motori e modelli, dopo conferma).

## GitHub
La cartella è pronta da caricare. Il flusso `.github/workflows/test-mac.yml` prova l'installazione su un Mac di GitHub (mai eseguito finora).
