# Produzione
Una cartella di lavoro per video; le fasi le svolgi tu.
1. `brief.json` (templates/). Chiedi solo ciò che blocca.
2. `research.md`: verifica i fatti e annota le fonti.
3. Copione italiano: la prima frase è un gancio; una frase per scena, 4-7 secondi (circa 3 parole al secondo). La durata segue la voce; `"durata"` solo se richiesta.
4. `storyboard.json`; `"gancio"` mostra un titolo nei primi 3 secondi. File e scene usati devono stare nella stessa cartella dello storyboard.
5. Scegli i motori con `A tipi`, STATO.md e il SKILL.md del motore in `~/.allvideo/motori/`. Per soggetti non coperti dai modelli scrivi scene (manim, hyperframes): oggetti grandi, movimento continuo (vedi examples/scene_cielo.py).
   - A parità di resa scegli quello testato, più veloce e con licenza più libera; gli altri vanno in `fallback`.
6. Mostra copione, scene, durata stimata, skill e 3 anteprime; attendi l'ok, salvo richiesta di procedere da solo.
7. `A produci storyboard.json cartella`.
8. Leggi `qa-report.md`, guarda `qa/controllo.png`: testi, pertinenza immagine-frase, sovrapposizioni. Correggi e rilancia, al massimo 3 volte.
9. Consegna percorso di `final.mp4`, skill usate, fallback e limiti.
