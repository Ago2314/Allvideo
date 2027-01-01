"""Scene HTML su misura rese con HyperFrames."""
import shutil
from comune import *

META = dict(nome="hyperframes", repository="heygen-com/hyperframes (npm hyperframes@0.8.34)", versione="0.8.34",
    licenza="Apache-2.0", funzione="render di HTML animato in MP4", input="cartella con index.html scritta da Claude", output="MP4",
    esecuzione="npx hyperframes render <cartella>", dipendenze="node, ffmpeg, browser headless", costo="gratuito", api_key="nessuna",
    macos="non verificato (provato su Linux)", limiti="la scena va scritta per ogni richiesta", fallback="cas")

def pronto():
    return shutil.which("npx") is not None

def setup():
    run(["npx", "--yes", "hyperframes@0.8.34", "--version"], env=browser_env())

def stili():
    return ["scena-personalizzata"]

def render(scena, out, secondi, lavoro):
    copia = lavoro / f"{out.stem}-html"          # la cartella originale non viene modificata
    shutil.copytree(Path(scena["spec"]["cartella"]), copia, dirs_exist_ok=True)
    gsap = MOTORI / "cas" / "kit" / "vendor" / "gsap.min.js"
    if gsap.exists() and not (copia / "gsap.min.js").exists():
        shutil.copy(gsap, copia)
    elif not (copia / "gsap.min.js").exists() and "gsap.min.js" in (copia / "index.html").read_text():
        raise RuntimeError("manca GSAP: esegui prima 'prepara cas'")
    run(["npx", "--yes", "hyperframes@0.8.34", "render", copia.resolve(), "-o", out, "--fps", FPS],
        env=browser_env())
    if not out.exists():
        raise RuntimeError("HyperFrames non ha prodotto il file")

def fotogramma(scena, png, lavoro):
    mp4 = lavoro / f"{png.stem}.mp4"
    render(scena, mp4, 1, lavoro)
    run(["ffmpeg", "-v", "error", "-y", "-ss", durata(mp4) / 2, "-i", mp4, "-frames:v", "1", png])
