"""Composizioni HTML a piano sequenza: onetake (PolyForm Noncommercial: solo uso non commerciale)."""
import shutil
from comune import *

META = dict(nome="onetake", repository="feitangyuan/onetake", versione="10ca725efa17697e31fd48394df0921b18509d97", licenza="PolyForm Noncommercial 1.0.0",
    funzione="piano sequenza in HTML con sfocatura di movimento", input="cartella con comp.html (scritta da Claude)", output="MP4",
    esecuzione="python scripts/render.py comp.html", dipendenze="playwright 1.63.0 con chromium, ffmpeg", costo="gratuito solo per uso non commerciale",
    api_key="nessuna", macos="non verificato", limiti="vietato l'uso commerciale; la composizione va scritta", fallback="hyperframes")

def dir_():
    return MOTORI / "onetake"

def pronto():
    try:
        run([sys.executable, "-c", "from playwright.sync_api import sync_playwright as s; p=s().start(); p.chromium.launch().close(); p.stop()"])
    except RuntimeError:
        return False
    return (dir_() / ".ok").exists()

def setup():
    run([sys.executable, "-m", "pip", "install", "-q", "playwright==1.63.0", "numpy", "pillow"])
    run([sys.executable, "-m", "playwright", "install", "chromium"])
    clona("onetake", META["repository"], META["versione"])

def stili():
    return ["piano-sequenza"]

def render(scena, out, secondi, lavoro):
    copia = lavoro / f"{out.stem}-comp"
    shutil.copytree(scena["spec"]["cartella"], copia, dirs_exist_ok=True)
    shutil.copy(dir_() / "lib" / "motion.js", copia)
    run([sys.executable, dir_() / "scripts" / "render.py", copia / "comp.html", "--out", out, "--dur", f"{secondi:.2f}",
         "--width", scena["spec"].get("larghezza", 1920), "--height", scena["spec"].get("altezza", 1080), "--shutter", 0, "--workers", 1])

def fotogramma(scena, png, lavoro):
    mp4 = lavoro / f"{png.stem}.mp4"
    render(scena, mp4, 4, lavoro)
    run(["ffmpeg", "-v", "error", "-y", "-ss", 2, "-i", mp4, "-frames:v", 1, png])
