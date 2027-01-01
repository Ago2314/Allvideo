"""Film a camera continua: cinematic-skill (Skia)."""
from comune import *
import sicurezza

META = dict(nome="cinema", repository="Moh4696/cinematic-skill", versione="bf435561c6203f90f971300efe952b68b5ec3417", licenza="MIT", funzione="film disegnato con camera continua",
    input="cartella progetto con scene.py scritto da Claude", output="MP4", esecuzione="python scripts/render.py --project <cartella>",
    dipendenze="skia-python 144.1, ffmpeg", costo="gratuito", api_key="nessuna", macos="non verificato",
    limiti="la scena e i tempi vanno preparati secondo il suo SKILL.md; il modello di esempio è in inglese", fallback="cas")

def dir_():
    return MOTORI / "cinema"

def _s():
    return dir_() / "skills" / "cinematic-film" / "scripts"

def pronto():
    try:
        run([sys.executable, "-c", "import skia"])
    except RuntimeError:
        return False
    return (dir_() / ".ok").exists()

def setup():
    run([sys.executable, "-m", "pip", "install", "-q", "skia-python==144.1"])
    clona("cinema", META["repository"], META["versione"])

def stili():
    return ["film"]

def render(scena, out, secondi, lavoro):
    prog = scena["spec"]["progetto"]
    run([sys.executable, _s() / "render.py", "--project", prog, "--size", "1080x1920", "--t0", 0, "--t1", f"{secondi:.2f}", "--out", out], timeout=1800)

def fotogramma(scena, png, lavoro):
    mp4 = lavoro / f"{png.stem}.mp4"
    render(scena, mp4, 4, lavoro)
    run(["ffmpeg", "-v", "error", "-y", "-ss", 2, "-i", mp4, "-frames:v", 1, png])
