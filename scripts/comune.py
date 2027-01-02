import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("ALLVIDEO_HOME", Path.home() / ".allvideo"))
MOTORI, MODELLI, VENV = HOME / "motori", HOME / "modelli", HOME / "venv"
W, H, FPS = 1080, 1920, 30
VERSIONE = "3.1.0"
os.environ.setdefault("PYTHONUTF8", "1")     # Windows: i processi figli leggono e scrivono in UTF-8

def run(cmd, timeout=1800, **kw):
    cmd = [shutil.which(str(cmd[0])) or str(cmd[0]), *map(str, cmd[1:])]     # Windows: npm e npx sono file .cmd
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, **kw)
    if r.returncode:
        raise RuntimeError(f"{Path(str(cmd[0])).name}: {(r.stderr + r.stdout)[-900:].strip()}")
    return r.stdout

def durata(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))

def clona(nome, repo, commit):
    """Scarica un repository a un commit fissato (non ne esegue il codice)."""
    d = MOTORI / nome
    if not (d / ".ok").exists():
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        run(["git", "init", "-q", d])
        run(["git", "-C", d, "fetch", "-q", "--depth", "1", f"https://github.com/{repo}", commit],
            env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"})
        run(["git", "-C", d, "checkout", "-q", "FETCH_HEAD"])
        (d / ".ok").write_text(commit)
    return d

def browser_env():
    env = dict(os.environ, DO_NOT_TRACK="1")
    if os.environ.get("ALLVIDEO_BROWSER"):
        env["HYPERFRAMES_BROWSER_PATH"] = os.environ["ALLVIDEO_BROWSER"]
    return env
