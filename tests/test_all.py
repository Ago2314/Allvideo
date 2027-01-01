#!/usr/bin/env python3
"""Test reali. Uso: test_all.py [nome ...]. Scrive tests/risultati.json e i video in ../prove (o ALLVIDEO_PROVE)."""
import io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "adapters")]
from comune import HOME, MOTORI
import sicurezza

CLI = [sys.executable, str(ROOT / "scripts" / "allvideo.py")]
OUT = Path(os.environ.get("ALLVIDEO_PROVE", ROOT.parent / "prove")).resolve()

def cli(*a, env=None):
    return subprocess.run(CLI + [str(x) for x in a], capture_output=True, text=True, env=env)

def produci(sb, nome):
    r = cli("produci", sb, OUT / nome)
    misure = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip().startswith(("scena", "{")) else {}
    if r.returncode:
        print(r.stdout[-600:], r.stderr[-1200:])
    return r.returncode == 0 and misure.get("ok", False), misure

def scrivi(nome, scene, **k):
    d = OUT / nome
    d.mkdir(parents=True, exist_ok=True)
    (d / "sb.json").write_text(json.dumps(dict(scene=scene, **k), ensure_ascii=False, indent=1))
    return d / "sb.json"

def esempio(n):
    return lambda: produci(ROOT / "examples" / f"{n}.json", n)

def dieci():
    ok, m = esempio("1-dieci-secondi")()
    return ok and abs(m.get("durata", 0) - 10) < 0.001, m

def explainer():
    ok, m = esempio("2-explainer")()
    return ok and m.get("durata", 0) >= 30, m

def fallback():
    ok, m = esempio("6-fallback")()
    return ok and m.get("fallback") and not m.get("riserva"), m

def anteprime():
    d = OUT / "5-anteprime"
    r = cli("anteprime", ROOT / "examples" / "5-anteprime.json", d)
    (d / "copione.txt").write_text("Una fiamma si muove nel buio e illumina la stanza.\n")
    r2 = cli("scegli", d, 3, d / "copione.txt")
    if r.returncode or r2.returncode:
        print(r.stderr[-900:], r2.stderr[-900:])
        return False, {}
    ok, m = produci(d / "storyboard.json", "5-scelta")
    return ok and (d / "anteprime.png").exists(), m

def riferimento():
    d = OUT / "10-riferimento"
    src = OUT / "1-dieci-secondi" / "final.mp4"
    r = cli("riferimento", src, d)
    if r.returncode or not (d / "riferimento.png").exists():
        print(r.stderr[-600:])
        return False, {}
    sb = scrivi("10-riferimento", [dict(testo="Questo video riprende il bianco e nero essenziale del riferimento.", motore="cas", stile="dan-koe", spec={"lines": [" "]})])
    return produci(sb, "10-riferimento")

def tre_d():
    sb = scrivi("11-3d", [dict(testo="La destinazione è vicina: ancora pochi minuti e sei arrivato.", motore="cas", stile="map-route",
                               spec={"destination": "Piazza Centrale", "minutes": 4, "distance": 0.8}, fallback=[])])
    ok, m = produci(sb, "11-3d")
    return ok and not m.get("fallback"), m

def su_misura():
    return esempio("8-manim-hyperframes")()

def onetake():
    d = OUT / "15-onetake"; (d / "comp").mkdir(parents=True, exist_ok=True)
    shutil.copy(MOTORI / "onetake" / "templates" / "comp.html", d / "comp")
    sb = scrivi("15-onetake", [dict(testo="Una sola ripresa continua, senza nessun taglio.", motore="onetake", stile="piano-sequenza", spec={"cartella": "comp"})])
    ok, m = produci(sb, "15-onetake")
    return ok and not m.get("fallback"), m

def cinema():
    d = OUT / "16-cinema"; p = d / "progetto"
    shutil.rmtree(p, ignore_errors=True)
    s = MOTORI / "cinema" / "skills" / "cinematic-film"
    shutil.copytree(s / "assets" / "template", p)
    py = HOME / "venv" / "bin" / "python"
    for script in ("tts_say.py", "split_takes.py", "build_narration.py", "prep_assets.py"):
        r = subprocess.run([py, s / "scripts" / script, "--project", p], capture_output=True, text=True)
        if r.returncode:
            print(script, r.stderr[-800:])
            return False, {}
    sb = scrivi("16-cinema", [dict(testo="Ogni tazza di caffè comincia da un piccolo frutto.", motore="cinema", stile="film", spec={"progetto": "progetto"})])
    ok, m = produci(sb, "16-cinema")
    return ok and not m.get("fallback"), m

def filmato():
    sb = scrivi("17-filmato", [dict(testo="Ecco un ritaglio del filmato con una nuova voce.", motore="filmato", stile="ritaglio", spec={"file": "originale.mp4", "inizio": 1})])
    shutil.copy(OUT / "2-explainer" / "final.mp4", sb.parent / "originale.mp4")
    ok, m = produci(sb, "17-filmato")
    return ok and not m.get("fallback"), m

def rifiutato(f, *a):
    try:
        f(*a)
    except RuntimeError:
        return True
    return False

def sicurezza_licenze():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        with tarfile.open(t / "x.tar", "w") as a:
            i = tarfile.TarInfo("../fuori.txt"); i.size = 1; a.addfile(i, io.BytesIO(b"x"))
        (t / "falso").write_text("contenuto alterato")
        prove = {
            "nome con ..": rifiutato(sicurezza.nome, "../../etc"),
            "percorso esterno": rifiutato(sicurezza.dentro, "/etc/passwd", t),
            "archivio con ..": rifiutato(sicurezza.estrai, t / "x.tar", t / "out"),
            "impronta errata": rifiutato(sicurezza.verifica, t / "falso", "gsap.min.js"),
            "riferimento da URL": cli("riferimento", "https://example.com/a.mp4", t / "r").returncode != 0,
        }
        sb = scrivi("13-sicurezza", [dict(testo="Prova.", motore="cas", stile="minimalistic-graphics", spec={"template": "/etc/passwd"}),])
        r = cli("produci", sb, OUT / "13-sicurezza")
        prove["spec con template rifiutata"] = "non sono ammesse" in r.stderr
    testo = "".join(p.read_text(errors="ignore") for p in ROOT.rglob("*") if p.is_file() and p.suffix in (".py", ".json", ".md", ".yml", ".command", ".html") and p.name != "risultati.json")
    prove["nessuna chiave o percorso privato"] = not re.search(r"sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|/Users/[a-z]+/|/home/cl" + "aude", testo)
    prove["licenze presenti"] = all((ROOT / f).exists() for f in ("LICENSE", "NOTICE", "THIRD_PARTY_LICENSES.md"))
    print(prove)
    return all(prove.values()), {"prove": prove}

def reinstalla():
    with tempfile.TemporaryDirectory() as casa:
        env = dict(os.environ, HOME=casa, ALLVIDEO_HOME=str(Path(casa) / ".allvideo"))
        skill = Path(casa) / ".claude" / "skills" / "allvideo"
        passi = [cli("installa", env=env).returncode == 0 and (skill / "SKILL.md").exists(),
                 cli("disinstalla", env=env).returncode != 0 and skill.exists(),
                 cli("disinstalla", "--si", env=env).returncode == 0 and not skill.exists(),
                 cli("installa", env=env).returncode == 0 and (skill / "SKILL.md").exists(),
                 cli("installa", env=env).returncode == 0 and any((Path(casa) / ".allvideo" / "copie").iterdir())]
    return all(passi), {"passi": passi}

def doctor():
    r = cli("doctor")
    print(r.stdout)
    return r.returncode == 0, {}

TESTS = {"3-doctor": doctor, "4-dieci-secondi": dieci, "5-explainer": explainer, "6-lancio": esempio("3-lancio"),
         "7-stile-ukiyoe": esempio("4-stile-ukiyoe"), "8-anteprime": anteprime, "9-fallback": fallback, "10-riferimento": riferimento,
         "11-3d": tre_d, "12-reinstalla": reinstalla, "13-sicurezza": sicurezza_licenze, "15-onetake": onetake, "16-cinema": cinema,
         "17-filmato": filmato, "18-manim-hyperframes": su_misura}

def main():
    f = ROOT / "tests" / "risultati.json"
    res = json.loads(f.read_text()) if f.exists() else {}
    falliti = 0
    for t in sys.argv[1:] or TESTS:
        start = time.time()
        try:
            ok, m = TESTS[t]()
        except Exception as e:
            ok, m = False, {"errore": str(e)[-500:]}
        m.pop("mp4", None)
        res[t] = dict(superato=bool(ok), secondi=round(time.time() - start), misure=m)
        f.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        falliti += not ok
        print(t, "SUPERATO" if ok else "FALLITO", res[t]["secondi"], "s", m.get("durata", ""), flush=True)
    sys.exit(1 if falliti else 0)

if __name__ == "__main__":
    main()
