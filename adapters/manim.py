"""Animazioni matematiche e diagrammi con Manim Community (voce manim_skill del catalogo)."""
import shutil, sys
from comune import *

META = dict(nome="manim", repository="ManimCommunity (pip manim==0.22.1); guida: adithya-s-k/manim_skill", versione="0.22.1",
    licenza="MIT", funzione="diagrammi animati", input="file .py scritto da Claude e nome della Scene", output="MP4 1080x1920 muto",
    esecuzione="python -m manim render", dipendenze="cairo, pango, ffmpeg", costo="gratuito", api_key="nessuna",
    macos="non verificato (provato su Linux); richiede brew install cairo pango pkg-config", limiti="senza LaTeX non usare Tex/MathTex", fallback="cas")

def pronto():
    try:
        run([sys.executable, "-c", "import manim"])
        return True
    except RuntimeError:
        return False

def setup():
    run([sys.executable, "-m", "pip", "install", "-q", "manim==0.22.1"])

def stili():
    return ["scena-personalizzata"]

def render(scena, out, secondi, lavoro):
    src = Path(scena["spec"]["file"]).resolve()
    run([sys.executable, "-m", "manim", "render", "-r", "1080,1920", "--fps", FPS, "--media_dir", lavoro / "manim",
         "-o", out.stem, src, scena["spec"]["scena"]])
    shutil.copy(next((lavoro / "manim").rglob(f"{out.stem}.mp4")), out)

def fotogramma(scena, png, lavoro):
    mp4 = lavoro / f"{png.stem}.mp4"
    render(scena, mp4, 1, lavoro)
    run(["ffmpeg", "-v", "error", "-y", "-ss", durata(mp4) / 2, "-i", mp4, "-frames:v", "1", png])
