"""Motore semplice di riserva: sfondo, cerchio e titolo. Mai usato senza consenso."""
from comune import *

META = dict(nome="riserva", repository="incluso in Allvideo", versione="2", licenza="uso personale", funzione="motion graphics semplice",
    input="spec {title, colors}", output="MP4 1080x1920 muto", esecuzione="scripts/render.py", dipendenze="Pillow, ffmpeg",
    costo="gratuito", api_key="nessuna", macos="non verificato", limiti="NON replica nessuno stile del catalogo", fallback="nessuno")

def pronto():
    return True

def setup():
    pass

def stili():
    return ["semplice"]

def render(scena, out, secondi, lavoro):
    import subprocess
    from PIL import ImageDraw
    import render as base
    spec = scena.get("spec", {})
    bg = base.background(spec.get("colors", ["#102040", "#d0487a"]))
    n = int(secondi * FPS) + 1
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for i in range(n):
        img = bg.copy()
        d = ImageDraw.Draw(img)
        r = 260 + 120 * i / n
        d.ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), outline="white", width=8)
        base.centered(d, spec.get("title", ""), 300, base.font(90), "white")
        ff.stdin.write(img.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg fallito")

def fotogramma(scena, png, lavoro):
    mp4 = lavoro / f"{png.stem}.mp4"
    render(scena, mp4, 1, lavoro)
    run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-frames:v", "1", png])
