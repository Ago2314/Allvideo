"""Montaggio di un filmato reale dell'utente (funzione di Allvideo, non è una skill del catalogo)."""
from comune import *

META = dict(nome="filmato", repository="incluso in Allvideo", versione="3.0", licenza="MIT", funzione="ritaglio di un video dell'utente",
    input="spec {file, inizio}", output="MP4 muto", esecuzione="ffmpeg", dipendenze="ffmpeg", costo="gratuito", api_key="nessuna",
    macos="non verificato", limiti="solo taglio e adattamento 9:16; la voce originale è sostituita", fallback="cas")

def pronto():
    return True

def setup():
    pass

def stili():
    return ["ritaglio"]

def render(scena, out, secondi, lavoro):
    f = Path(scena["spec"]["file"])
    if not f.is_file():
        raise RuntimeError(f"filmato non trovato: {f}")
    run(["ffmpeg", "-v", "error", "-y", "-protocol_whitelist", "file", "-ss", float(scena["spec"].get("inizio", 0)), "-t", f"{secondi:.2f}",
         "-i", f.resolve(), "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", out])

def fotogramma(scena, png, lavoro):
    run(["ffmpeg", "-v", "error", "-y", "-protocol_whitelist", "file", "-ss", float(scena["spec"].get("inizio", 0)), "-i",
         Path(scena["spec"]["file"]).resolve(), "-frames:v", 1, png])
