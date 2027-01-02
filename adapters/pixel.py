"""244 effetti pixel-art di pixelfx."""
import shutil
from comune import *

META = dict(nome="pixel", repository="patch-gg/pixelfx", versione="5294518ce7c72e48b6100a744596e0acf57f2826",
    licenza="MIT", funzione="effetti e sprite pixel-art", input="id effetto, es. fire/torch", output="MP4 piccolo in loop (adattato a 9:16)",
    esecuzione="node tools/render.mjs <id> --mp4", dipendenze="node, ffmpeg", costo="gratuito", api_key="nessuna",
    macos="non verificato (provato su Linux)", limiti="effetti brevi, non scene narrative", fallback="cas")

def dir_():
    return MOTORI / "pixel"

def pronto():
    return (dir_() / ".ok").exists()

def setup():
    clona("pixel", META["repository"], META["versione"])

def stili():
    return sorted(str(p.relative_to(dir_() / "src" / "fx"))[:-3] for p in (dir_() / "src" / "fx").glob("*/*.js") if not p.name.startswith("_"))

def render(scena, out, secondi, lavoro):
    if scena["stile"] not in stili():
        raise RuntimeError(f"effetto pixelfx inesistente: {scena['stile']}")
    run(["node", "tools/render.mjs", scena["stile"], "--mp4"], cwd=dir_())
    shutil.copy(dir_() / "records" / scena["stile"] / "anim.mp4", out)

def fotogramma(scena, png, lavoro):
    mp4 = lavoro / f"{png.stem}.mp4"
    render(scena, mp4, 1, lavoro)
    run(["ffmpeg", "-v", "error", "-y", "-ss", durata(mp4) / 3, "-i", mp4, "-frames:v", "1", png])
