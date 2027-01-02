"""13 stili parametrici di claude-animation-skills (HyperFrames)."""
import json, shutil, sys
from comune import *
import sicurezza
import cas_it

META = dict(nome="cas", repository="artemnovitckii/claude-animation-skills", versione="e225238a715e5533c0c8f1579eb159a2b849760a",
    licenza="MIT (HyperFrames: Apache-2.0)", funzione="clip 9:16 da modelli parametrici",
    input="spec JSON (campi nel SKILL.md dello stile)", output="MP4 1080x1920 muto, 3-5 s",
    esecuzione="python skills/<stile>/build.py spec.json", dipendenze="node, npm, ffmpeg, browser headless",
    costo="gratuito", api_key="nessuna", macos="non verificato (provato su Linux)",
    limiti="scene predefinite con testi e dati modificabili; 3D lento senza GPU", fallback="pixel, poi riserva (solo con consenso)")

def dir_():
    return MOTORI / "cas"

def pronto():
    return (dir_() / "kit" / "vendor" / "gsap.min.js").exists()

def setup():
    d = clona("cas", META["repository"], META["versione"])
    kit = d / "kit"
    run(["npm", "ci", "--silent", "--no-audit", "--no-fund"], cwd=kit)
    (kit / "vendor").mkdir(exist_ok=True)
    run(["npm", "pack", "--silent", "gsap@3.12.5"], cwd=kit)
    run(["tar", "xzf", "gsap-3.12.5.tgz"], cwd=kit)
    sicurezza.verifica(kit / "package" / "dist" / "gsap.min.js", "gsap.min.js")
    shutil.copy(kit / "package" / "dist" / "gsap.min.js", kit / "vendor")
    run(["npx", "--yes", "hyperframes@0.8.34", "--version"], env=browser_env())

# storia fissa (kurzgesagt, vox) o prova video non completata (anthropic): fuori dal catalogo
ESCLUSI = {"kurzgesagt", "vox", "anthropic"}

def stili():
    return sorted(p.parent.name for p in (dir_() / "skills").glob("*/build.py") if p.parent.name not in ESCLUSI)

def _spec(scena, spec, **extra):
    if sicurezza.nome(scena["stile"]) not in stili():
        raise RuntimeError(f"stile cas inesistente: {scena['stile']}")
    if {"template", "out"} & set(scena.get("spec", {})):
        raise RuntimeError("le chiavi template e out non sono ammesse nella spec")
    script = dir_() / "skills" / scena["stile"] / "build.py"
    dati = {**cas_it.spec(scena["stile"], scena.get("spec", {}), scena.get("testo", "")), **extra}
    coppie = cas_it.TRADUZIONI.get(scena["stile"], []) + list(scena.get("traduzioni") or [])
    if coppie:          # copia del modello con le etichette tradotte
        t = (script.parent / "template.html").read_text(encoding="utf-8")
        for vecchio, nuovo in coppie:
            if vecchio not in t and [vecchio, nuovo] in (scena.get("traduzioni") or []):
                raise RuntimeError(f"testo da tradurre non trovato: {vecchio}")
            t = t.replace(vecchio, nuovo)
        spec.with_suffix(".html").write_text(t, encoding="utf-8")
        dati["template"] = spec.with_suffix(".html").name
    spec.write_text(json.dumps(dati, ensure_ascii=False), encoding="utf-8")
    return spec

def render(scena, out, secondi, lavoro):
    script = dir_() / "skills" / scena["stile"] / "build.py"
    if not script.exists():
        raise RuntimeError(f"stile cas inesistente: {scena['stile']}")
    spec = _spec(scena, lavoro / f"{out.stem}.json", out=str(out))
    run([sys.executable, script, spec], env=browser_env(), timeout=900)

def fotogramma(scena, png, lavoro):
    spec = _spec(scena, lavoro / f"{png.stem}.json")
    run([sys.executable, dir_() / "skills" / scena["stile"] / "build.py", spec, "--snap", "2"], env=browser_env(), timeout=600)
    shutil.copy(sorted(spec.with_suffix(".snaps").glob("*.png"))[0], png)
