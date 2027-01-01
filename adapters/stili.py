"""39 stili di animation-styles (Remotion)."""
import os, re, shutil
from comune import *
import sicurezza

META = dict(nome="stili", repository="deenukhan/animation-styles", versione="7f7afbd4c5a216135e51be354cb245dcfabedb3a",
    licenza="MIT; Remotion ha licenza propria (a pagamento per aziende oltre la soglia)", funzione="39 stili disegnati in codice",
    input="numero/nome stile, oppure film TSX scritto in src/films", output="MP4 4:5 muto, 5 s (adattato a 9:16)",
    esecuzione="remotion render src/index.ts <id>", dipendenze="node, npm, ffmpeg, Chrome headless",
    costo="gratuito per uso individuale", api_key="nessuna", macos="non verificato (provato su Linux)",
    limiti="gli stili pronti raccontano la storia fissa del chai; per un altro soggetto Claude deve scrivere il film TSX",
    fallback="cas o pixel")

def dir_():
    return MOTORI / "stili"

def pronto():
    return (dir_() / "node_modules" / "remotion").exists()

def setup():
    d = clona("stili", META["repository"], META["versione"])
    run(["npm", "ci", "--silent", "--no-audit", "--no-fund"], cwd=d)

def stili():
    t = (dir_() / "src" / "catalog.ts").read_text()
    return [f"{n}-{s}" for n, s in re.findall(r'^\s*s\("(\d\d)", "([a-z0-9-]+)"', t, re.M)]

def _id(nome):
    """Stile pronto del catalogo, oppure un film scritto in src/films (nome semplice)."""
    return sicurezza.nome(next((s for s in stili() if nome in (s, s[3:], s[:2])), nome))

def _senza_font_web():
    for f in (dir_() / "src").rglob("*.tsx"):
        s = f.read_text()
        s = re.sub(r'import \{ loadFont(?: as (\w+))? \} from "@remotion/google-fonts/\w+";',
                   lambda m: f'const {m[1] or "loadFont"} = (..._a: unknown[]) => ({{ fontFamily: "sans-serif" }});', s)
        f.write_text(s)

def _remotion(args, note):
    b = os.environ.get("ALLVIDEO_BROWSER")
    cmd = [dir_() / "node_modules" / ".bin" / "remotion", *args] + ([f"--browser-executable={b}"] if b else [])
    try:
        run(cmd, cwd=dir_(), timeout=900)
    except RuntimeError as e:
        if "load font" not in str(e):
            raise
        _senza_font_web()
        note.append("stili: font web non raggiungibili, usati font di sistema")
        run(cmd, cwd=dir_(), timeout=900)

def render(scena, out, secondi, lavoro):
    note = scena.setdefault("_note", [])
    _remotion(["render", "src/index.ts", _id(scena["stile"]), out, "--muted", "--scale=1"], note)

def fotogramma(scena, png, lavoro):
    _remotion(["still", "src/index.ts", _id(scena["stile"]), png, "--frame=75"], [])
