#!/usr/bin/env python3
"""Allvideo: orchestratore. Comandi: tipi, risolvi, doctor, prepara, anteprime, produci, riferimento, aggiorna."""
import argparse, hashlib, importlib, json, os, shutil, subprocess, sys
from pathlib import Path
QUI = Path(__file__).resolve().parent
sys.path[:0] = [str(QUI), str(QUI.parent / "adapters")]
from comune import *
import sicurezza

py = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
def riparti(exe):
    if os.name == "nt":          # execv su Windows spezza i percorsi con spazi
        sys.exit(subprocess.run([str(exe), "-X", "utf8", *sys.argv]).returncode)
    os.execv(str(exe), [str(exe), *sys.argv])

if py.exists() and Path(sys.prefix).resolve() != VENV.resolve():
    riparti(py)

MOTORI_NOMI = ["cas", "pixel", "manim", "hyperframes", "cinema", "filmato", "riserva"]
# chiavi della spec che indicano file o codice: devono stare nella cartella dello storyboard o nella skill
PERCORSI = {"manim": "file", "hyperframes": "cartella", "cinema": "progetto", "filmato": "file"}

def assicura_venv():
    """Crea un ambiente Python privato (serve anche con il Python di Homebrew) e riparte al suo interno."""
    if not py.exists():
        HOME.mkdir(parents=True, exist_ok=True)
        run([sys.executable, "-m", "venv", VENV])
        run([py, "-m", "pip", "install", "-q", "numpy", "pillow", "soundfile"])
        riparti(py)

def motore(n):
    if n not in MOTORI_NOMI:
        raise RuntimeError(f"motore sconosciuto: {n}")
    return importlib.import_module(n)

def registro(f):
    return json.loads((ROOT / "registry" / f).read_text())

def tipi(a):
    for m in registro("styles.json")["tipologie"]:
        print(f"\n{m['tipologia']}  [{m['stato']}]  skill: {m['skill']}")
        s = m["sottostili"]
        if m["adattatore"] and (m["adattatore"] != "pixel" or a.tutti):
            print("  " + ", ".join(s))
        elif s:
            print(f"  {len(s)} sottostili (vedi --tutti)" if not a.tutti else "  " + ", ".join(s))

def risolvi(a):
    q = a.nome.lower()
    trovati = [s for s in registro("skills.json")["skills"] if s["nome"].lower() == q]
    trovati += [t for t in registro("styles.json")["tipologie"] if q in [x.lower() for x in t["sottostili"]]]
    if not trovati:
        sys.exit(f"'{a.nome}' non è un nome esatto del catalogo: usa --tipi")
    print(json.dumps(trovati, indent=2, ensure_ascii=False))

def doctor(a):
    import audio
    esiti = {"python 3.11-3.13": (3, 11) <= sys.version_info[:2] <= (3, 13)}
    for c in ("ffmpeg", "ffprobe", "node", "npm", "npx", "git", "curl", "tar"):
        esiti[c] = shutil.which(c) is not None
    minimo = 1 if audio.pronto() else 3
    esiti[f"disco libero >= {minimo} GB"] = shutil.disk_usage(Path.home()).free > minimo * 1e9
    try:
        HOME.mkdir(parents=True, exist_ok=True)
        (HOME / ".w").write_text("x"); (HOME / ".w").unlink()
        esiti["permessi di scrittura"] = True
    except OSError:
        esiti["permessi di scrittura"] = False
    for k, v in esiti.items():
        print(("OK     " if v else "MANCA  ") + k)
    print(("OK     " if audio.pronto() else "DA PREPARARE  ") + "voce e sottotitoli")
    for n in MOTORI_NOMI:
        print(("OK     " if motore(n).pronto() else "DA PREPARARE  ") + f"motore {n}")
    print("Rischi: i motori scaricano pacchetti npm/pip ed eseguono codice di terzi; le scene scritte da Claude sono codice eseguito sul tuo computer.")
    if not all(esiti.values()):
        sys.exit(1)

def prepara(a):
    assicura_venv()
    import audio
    for n in a.componenti:
        m = audio if n == "voce" else motore(n)
        if not m.pronto():
            print("preparo", n, flush=True)
            m.setup()
        print("pronto", n)

def _percorsi(c, base):
    k = PERCORSI.get(c.get("motore"))
    if not k:
        return c
    p = Path(c["spec"][k])
    p = p if p.is_absolute() else next((b / p for b in (base, ROOT) if (b / p).exists()), base / p)
    return dict(c, spec={**c["spec"], k: str(sicurezza.dentro(p, base, ROOT))})

AUTOMATICO = dict(motore="cas", stile="minimalistic-graphics", spec={"lines": [" "]}, automatico=True)

def _tenta(scena, lavoro, nome, consenti, registro_errori, secondi, base):
    """Prova la scelta principale, i fallback indicati, poi quello automatico."""
    catena = [scena, *scena.get("fallback", []), dict(AUTOMATICO, testo=scena.get("testo", ""))]
    if consenti:
        catena.append(dict(motore="riserva", stile="semplice", spec={"title": scena.get("titolo", "")}))
    for i, c in enumerate(catena):
        out = lavoro / "scenes" / f"{nome}-mancante.mp4"
        try:
            m = motore(c["motore"])
            c = _percorsi(c, base)
            h = hashlib.sha1(json.dumps({k: c.get(k) for k in ("motore", "stile", "spec", "traduzioni", "testo")}, sort_keys=True).encode())
            if c["motore"] in PERCORSI:          # se cambia il file della scena, si rifà il render
                p = Path(c["spec"][PERCORSI[c["motore"]]])
                for f in sorted(p.rglob("*") if p.is_dir() else [p]):
                    if f.is_file():
                        h.update(f.read_bytes())
            out = (lavoro / "scenes" / f"{nome}-{h.hexdigest()[:8]}.mp4").resolve()
            if not out.exists():
                if not m.pronto():
                    m.setup()
                m.render(c, out, secondi, out.parent)
            durata(out)
            return out, dict(c, principale=i == 0)
        except Exception as e:
            out.unlink(missing_ok=True)
            registro_errori.append(f"{nome}: {c.get('motore')}/{c.get('stile')} FALLITO [{type(e).__name__}]: {str(e)[-400:]}")
            print(registro_errori[-1], file=sys.stderr, flush=True)
    sys.exit(f"{nome}: nessun motore è riuscito. Aggiungi un fallback o, con il consenso dell'utente, usa --consenti-riserva.")

def produci(a):
    assicura_venv()
    import audio, montaggio, soundfile as sf
    sb = json.loads(Path(a.storyboard).read_text(encoding="utf-8"))
    scene = sb.get("scene") or sys.exit("storyboard senza scene")
    lavoro = Path(a.cartella).resolve()
    for d in ("assets", "scenes", "qa"):
        (lavoro / d).mkdir(parents=True, exist_ok=True)
    if not audio.pronto():
        audio.setup()
    testi = [s["testo"].strip() for s in scene]
    voce, obiettivo, vel = sb.get("voce", "im_nicola"), sb.get("durata"), 1.05
    pausa = 0.25
    onda, tempi = audio.sintetizza(testi, voce, vel, pausa)
    if obiettivo:
        lung = len(onda) / audio.SR
        if lung > obiettivo or lung < obiettivo * 0.85:
            parlato = lung - pausa * len(testi)
            vel = min(1.25, max(0.85, vel * parlato / (obiettivo - pausa * len(testi) - 0.3)))
            onda, tempi = audio.sintetizza(testi, voce, vel, pausa)
        if len(onda) / audio.SR > obiettivo + 0.001:
            sys.exit(f"Il testo dura {len(onda)/audio.SR:.1f}s e non entra in {obiettivo}s: accorcialo.")
        if len(onda) / audio.SR < obiettivo - 2:
            sys.exit(f"Il testo dura {len(onda)/audio.SR:.1f}s, troppo poco per {obiettivo}s: allungalo.")
        import numpy as np
        onda = np.concatenate([onda, np.zeros(round(obiettivo * audio.SR) - len(onda), np.float32)])
        tempi[-1] = (tempi[-1][0], obiettivo)
    totale = round(len(onda) / audio.SR * FPS)
    sf.write(lavoro / "voice.wav", onda, audio.SR)
    parole, quota = audio.allinea(lavoro / "voice.wav", testi, tempi)
    (lavoro / "captions.json").write_text(json.dumps(parole, ensure_ascii=False, indent=1))

    errori, usati, clips, lenti, pezzi = [], [], [], [1.0], []
    confini = [round(t[0] * FPS) for t in tempi] + [totale]
    for n, sc in enumerate(scene):
        frames = confini[n + 1] - confini[n]
        grezza, scelta = _tenta(dict(sc, fallback=[dict(f, testo=sc["testo"]) for f in sc.get("fallback", [])]), lavoro, f"scena{n+1}", a.consenti_riserva, errori, frames / FPS, Path(a.storyboard).resolve().parent)
        usati.append(scelta)
        clip = lavoro / "scenes" / f"scena{n+1}-finale.mp4"
        k = montaggio.adatta(grezza, frames, clip, pixel=scelta["motore"] == "pixel")
        if scelta["motore"] != "pixel":
            lenti.append(k)
        clips.append(clip)
        pezzi.append((grezza, frames, clip, scelta["motore"] == "pixel"))
        print(f"scena {n+1}: {scelta['motore']}/{scelta.get('stile')}", flush=True)
    audio.colonna(onda, [t[0] for t in tempi[1:]], sb.get("musica", True), lavoro / "assets" / "mix.wav")
    final = lavoro / "final.mp4"
    esporta = lambda: montaggio.esporta(clips, parole, lavoro / "assets" / "mix.wav", totale, final,
                                        y=sb.get("y_sottotitoli", 1600), gancio=sb.get("gancio", ""))
    esporta()
    controllo = lambda: montaggio.controlla(final, totale / FPS, quota, lavoro / "qa", max(lenti), parole)
    q = controllo()
    correzioni = []
    if not q["controlli"]["nessun_fermo_immagine_2s"]:        # correzione automatica: zoom più marcato e nuovo render
        for n, (grezza, frames, clip, pixel) in enumerate(pezzi):
            montaggio.adatta(grezza, frames, clip, pixel=pixel, zoom=0.18)
        esporta(); q = controllo(); correzioni.append("fermo immagine: aumentato lo zoom e rifatto il render")

    (lavoro / "storyboard.json").write_text(json.dumps(sb, ensure_ascii=False, indent=2))
    (lavoro / "script.md").write_text("# Copione\n\n" + "".join(f"{i+1}. ({b-a_:.2f}s) {t}\n" for i, (t, (a_, b)) in enumerate(zip(testi, tempi))))
    if not (lavoro / "brief.json").exists():
        (lavoro / "brief.json").write_text(json.dumps(dict(titolo=sb.get("titolo", ""), durata_richiesta=obiettivo, formato=f"{W}x{H}", voce=voce), ensure_ascii=False, indent=1))
    if not (lavoro / "research.md").exists():
        (lavoro / "research.md").write_text("# Ricerca\n\nNessuna ricerca registrata per questo video: i fatti del copione non sono verificati da Allvideo.\n")
    riserva = any(u["motore"] == "riserva" for u in usati)
    ok = all(q["controlli"].values())
    righe = [f"# Controllo qualità: {'SUPERATO' if ok else 'DA CORREGGERE'}", ""]
    if riserva:
        righe += ["**ATTENZIONE: usato il motore semplice di riserva; lo stile richiesto NON è stato realizzato.**", ""]
    righe += [f"- {k}: {'ok' if v else 'NO'}" for k, v in q["controlli"].items()]
    righe += [f"- durata {q['durata']:.3f}s, {q['risoluzione']}, {q['fps']} fps, parole agganciate {q['quota_parole']:.0%}, velocità voce {vel:.2f}"]
    righe += ["", "## Skill usate"] + [f"- scena {i+1}: {u['motore']}/{u.get('stile')}{'' if u['principale'] else ' (FALLBACK)'}" for i, u in enumerate(usati)]
    righe += ["- supporto: Kokoro (voce), Parakeet v3 (tempi), FFmpeg e Pillow (montaggio)"]
    righe += [f"- nota: {n}" for u in usati for n in u.get("_note", [])] + [f"- correzione: {c}" for c in correzioni]
    (lavoro / "errori.json").write_text(json.dumps(errori, ensure_ascii=False, indent=1))
    righe += ["", "## Errori e fallback"] + ([f"- {e}" for e in errori] or ["- nessuno"])
    righe += ["", "Guarda qa/controllo.png: testi, scene e movimento vanno controllati a occhio."]
    (lavoro / "qa-report.md").write_text("\n".join(righe) + "\n")
    print(json.dumps(dict(ok=ok, mp4=str(final), **q, riserva=riserva, fallback=errori != []), ensure_ascii=False))
    if not ok:
        sys.exit(2)

def anteprime(a):
    assicura_venv()
    scelte = json.loads(Path(a.spec).read_text())["anteprime"]
    if len(scelte) != 3 or len({(s["motore"], s["stile"]) for s in scelte}) != 3:
        sys.exit("servono esattamente 3 stili diversi")
    out = Path(a.cartella).resolve(); out.mkdir(parents=True, exist_ok=True)
    righe, pngs = ["# Anteprime", ""], []
    for i, s in enumerate(scelte, 1):
        m = motore(s["motore"])
        if s["motore"] == "riserva":
            sys.exit("il motore di riserva non è uno stile del catalogo")
        if not m.pronto():
            m.setup()
        s = _percorsi(s, Path(a.spec).resolve().parent)
        clip, png = out / f"anteprima{i}.mp4", out / f"anteprima{i}.png"
        clip.unlink(missing_ok=True)
        m.render(s, clip, 4, out)
        run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-vf", f"fps=3/{durata(clip)},scale=270:480:force_original_aspect_ratio=decrease,pad=270:480:(ow-iw)/2:(oh-ih)/2,tile=3x1", "-frames:v", 1, png])
        pngs.append(png)
        righe += [f"## {i}. {s['motore']} / {s['stile']}", f"- skill principale: {m.META['repository']}",
                  "- supporto: Kokoro, Parakeet v3, FFmpeg", f"- tempo stimato: {s.get('tempo', 'non misurato')}",
                  "- costo: 0 (strumenti gratuiti)", f"- limiti: {m.META['limiti']}", ""]
    run(["ffmpeg", "-v", "error", "-y", *[x for p in pngs for x in ("-i", p)], "-filter_complex", "vstack=3", "-frames:v", "1", out / "anteprime.png"])
    (out / "scelte.json").write_text(json.dumps(scelte, ensure_ascii=False))
    (out / "anteprime.md").write_text("\n".join(righe))
    print(out / "anteprime.png")

def scegli(a):
    """Crea lo storyboard con lo stile dell'anteprima scelta, per continuare senza ricominciare."""
    scelta = json.loads((Path(a.cartella) / "scelte.json").read_text())[a.numero - 1]
    testi = [r.strip() for r in Path(a.copione).read_text(encoding="utf-8").splitlines() if r.strip() and not r.startswith("#")]
    scena = {k: scelta[k] for k in ("motore", "stile", "spec", "traduzioni") if k in scelta}
    out = Path(a.cartella) / "storyboard.json"
    out.write_text(json.dumps(dict(titolo="", scene=[dict(testo=t, **scena) for t in testi]), ensure_ascii=False, indent=2))
    print(out)

def versione(a):
    print("Allvideo", VERSIONE)

def installa(a):
    print(run([sys.executable, QUI / "installa.py"]), end="")

def disinstalla(a):
    skill = Path.home() / ".claude" / "skills" / "allvideo"
    bersagli = [skill] + ([HOME] if a.tutto else [])
    if not a.si:
        print("Verrebbero eliminati:", *bersagli, sep="\n  ")
        sys.exit("Ripeti con --si per confermare.")
    for b in bersagli:
        if b.exists() and (b == skill or (b / "venv").exists() or (b / "motori").exists() or (b / "copie").exists()):
            shutil.rmtree(b)
            print("eliminato", b)

def test(a):
    sys.exit(subprocess.run([sys.executable, ROOT / "tests" / "test_all.py", *a.nomi]).returncode)

def riferimento(a):
    out = Path(a.cartella).resolve(); out.mkdir(parents=True, exist_ok=True)
    f = Path(a.file).resolve()
    if not f.is_file():
        sys.exit("serve un file locale esistente")
    if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
        vf = "scale=540:-1"
    else:
        vf = f"fps=6/{durata(f)},scale=270:-1,tile=3x2"
    run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", vf, "-frames:v", "1", out / "riferimento.png"])
    print(out / "riferimento.png", "- guardalo, poi scegli dal catalogo lo stile più vicino senza copiare i contenuti")

def aggiorna(a):
    """Segnala versioni nuove. Non installa codice non controllato; la skill stessa non ha un canale di aggiornamento."""
    for n in ("cas", "pixel", "cinema"):
        m = motore(n)
        try:
            ultimo = run(["git", "ls-remote", f"https://github.com/{m.META['repository']}", "HEAD"], timeout=30).split()[0]
            print(f"{n}: " + ("aggiornato" if ultimo == m.META["versione"] else f"disponibile {ultimo[:10]} (fissato {m.META['versione'][:10]}), da controllare prima di adottarlo"))
        except Exception as e:
            print(f"{n}: controllo non riuscito ({str(e)[-120:]})")
    print("Allvideo: per aggiornare la skill serve un nuovo file allvideo.skill (scripts/installa.py fa la copia di sicurezza).")

def main():
    p = argparse.ArgumentParser(prog="allvideo")
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("tipi"); x.add_argument("--tutti", action="store_true")
    s.add_parser("doctor")
    s.add_parser("aggiorna")
    x = s.add_parser("risolvi"); x.add_argument("nome")
    x = s.add_parser("prepara"); x.add_argument("componenti", nargs="+")
    x = s.add_parser("produci"); x.add_argument("storyboard"); x.add_argument("cartella"); x.add_argument("--consenti-riserva", action="store_true")
    x = s.add_parser("anteprime"); x.add_argument("spec"); x.add_argument("cartella")
    x = s.add_parser("riferimento"); x.add_argument("file"); x.add_argument("cartella")
    x = s.add_parser("scegli"); x.add_argument("cartella"); x.add_argument("numero", type=int, choices=[1, 2, 3]); x.add_argument("copione")
    s.add_parser("versione"); s.add_parser("installa")
    x = s.add_parser("disinstalla"); x.add_argument("--si", action="store_true"); x.add_argument("--tutto", action="store_true")
    x = s.add_parser("test"); x.add_argument("nomi", nargs="*")
    a = p.parse_args()
    globals()[a.cmd](a)

if __name__ == "__main__":
    main()
