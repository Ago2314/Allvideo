# Sicurezza
- Segnalazioni: usa le segnalazioni private (Security advisories) del repository GitHub.
- Protezioni: nomi e percorsi controllati, SHA-256 per modelli e GSAP, commit fissati, `npm ci` con lockfile.
- Rischi che restano: i motori eseguono codice di terzi e le loro dipendenze npm/pip (non verificate riga per riga; i pacchetti pip indiretti non sono bloccati per impronta); le scene scritte da Claude (Python, HTML) sono codice eseguito sul computer, senza sandbox; il browser di rendering può accedere alla rete.
- Non è stato fatto un audit indipendente.
