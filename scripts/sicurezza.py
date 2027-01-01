"""Controlli: nomi, percorsi, impronte dei file scaricati, estrazione sicura."""
import hashlib, json, re, tarfile
from pathlib import Path
from comune import ROOT

def nome(s):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*(/[A-Za-z0-9][A-Za-z0-9_-]*)?", str(s)):
        raise RuntimeError(f"nome non valido: {s!r}")
    return s

def dentro(percorso, *basi):
    """Il percorso (risolto) deve stare in una delle cartelle consentite."""
    p = Path(percorso).resolve()
    if not any(p.is_relative_to(Path(b).resolve()) for b in basi):
        raise RuntimeError(f"percorso fuori dalle cartelle consentite: {percorso}")
    return p

def verifica(percorso, chiave):
    attesa = json.loads((ROOT / "registry" / "checksums.json").read_text())[chiave]
    h = hashlib.sha256()
    with open(percorso, "rb") as f:
        for blocco in iter(lambda: f.read(1 << 20), b""):
            h.update(blocco)
    if h.hexdigest() != attesa:
        Path(percorso).unlink()
        raise RuntimeError(f"impronta SHA-256 diversa per {chiave}: file eliminato")

def estrai(archivio, destinazione):
    base = Path(destinazione).resolve()
    with tarfile.open(archivio) as t:
        for m in t.getmembers():
            dentro(base / m.name, base)
            if not (m.isfile() or m.isdir()):
                raise RuntimeError(f"voce non ammessa nell'archivio: {m.name}")
        t.extractall(base)
