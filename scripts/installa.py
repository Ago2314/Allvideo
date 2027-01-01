#!/usr/bin/env python3
"""Installa o aggiorna la skill in ~/.claude/skills/allvideo, conservando la versione precedente."""
import shutil, time
from pathlib import Path

src = Path(__file__).resolve().parent.parent
dst = Path.home() / ".claude" / "skills" / "allvideo"
if src == dst.resolve():
    raise SystemExit("già installata in " + str(dst))
dst.parent.mkdir(parents=True, exist_ok=True)
if dst.exists():
    copia = Path.home() / ".allvideo" / "copie" / f"allvideo-{int(time.time())}"
    copia.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(dst, copia)
    print("versione precedente salvata in", copia)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
print("installata in", dst)
