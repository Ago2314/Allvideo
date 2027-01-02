"""Voce italiana (Kokoro), tempi parola per parola dall'audio reale (Parakeet v3), musica ed effetti generati."""
import difflib, re, sys
import numpy as np
from comune import *
import sicurezza

KOKORO = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
PK = "sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8"
SR = 24000

def pronto():
    try:
        import kokoro_onnx, sherpa_onnx, soundfile, PIL  # noqa
    except ImportError:
        return False
    return (MODELLI / "kokoro-v1.0.onnx").exists() and (MODELLI / "voices-v1.0.bin").exists() and (MODELLI / PK / "tokens.txt").exists()

def scarica(url, dest, chiave):
    """Scarica via HTTPS e accetta il file solo se l'impronta SHA-256 coincide."""
    tmp = dest.with_name(dest.name + ".part")
    run(["curl", "--proto", "=https", "-sfL", "-o", tmp, url])
    sicurezza.verifica(tmp, chiave)
    tmp.rename(dest)

def setup():
    MODELLI.mkdir(parents=True, exist_ok=True)
    run([sys.executable, "-m", "pip", "install", "-q", "kokoro-onnx==0.7.0", "sherpa-onnx", "soundfile==0.14.0", "numpy>=2,<3", "pillow==13.0.0"])
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not (MODELLI / f).exists():
            scarica(f"{KOKORO}/{f}", MODELLI / f, f)
    if not (MODELLI / PK / "tokens.txt").exists():
        arc = MODELLI / "p.tar.bz2"
        run(["curl", "--proto", "=https", "-sfL", "-o", arc, f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{PK}.tar.bz2"])
        sicurezza.estrai(arc, MODELLI)
        arc.unlink()
        for n in ("encoder.int8.onnx", "decoder.int8.onnx", "joiner.int8.onnx", "tokens.txt"):
            sicurezza.verifica(MODELLI / PK / n, f"{PK}/{n}")

def rifila(a, sr, soglia=0.01):
    """Toglie il silenzio ai bordi (lasciando un margine), così le pause tra scene sono uguali."""
    i = np.flatnonzero(np.abs(a) > soglia)
    if not len(i):
        return a
    return a[max(0, i[0] - int(0.04 * sr)):i[-1] + int(0.12 * sr)]

UNITA = {"km/h": "chilometri orari", "km": "chilometri", "cm": "centimetri", "mm": "millimetri", "kg": "chili",
         "GB": "giga", "Hz": "hertz", "min": "minuti"}
SIGLE = {"ecc.": "eccetera", "dott.": "dottor", "prof.": "professor", "sig.": "signor", "n.": "numero", "es.": "esempio"}

def pronuncia(testo):
    """Solo per la voce (i sottotitoli restano come scritti): unità, sigle e orari letti per esteso."""
    for u, esteso in UNITA.items():
        testo = re.sub(rf"(?<=\d)\s?{re.escape(u)}(?![\w/])", " " + esteso, testo)
    for s, esteso in SIGLE.items():
        testo = re.sub(rf"(?<!\w){re.escape(s)}", esteso, testo, flags=re.I)
    testo = re.sub(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", lambda m: m[1] if m[2] == "00" else f"{m[1]} e {int(m[2])}", testo)
    return re.sub(r"\b1 (chilometri|centimetri|millimetri|chili|minuti)\b", lambda m: "un " + m[1][:-1] + ("o" if m[1] != "chili" else ""), testo)

def sintetizza(testi, voce, velocita=1.05, pausa=0.25):
    """Ritorna (campioni, [(inizio, fine) per scena])."""
    from kokoro_onnx import Kokoro
    k = Kokoro(str(MODELLI / "kokoro-v1.0.onnx"), str(MODELLI / "voices-v1.0.bin"))
    pezzi, tempi, t = [], [], 0.0
    for testo in testi:
        a, sr = k.create(pronuncia(testo), voice=voce, lang="it", speed=velocita)
        a = rifila(a, sr)
        a = np.concatenate([a, np.zeros(int(pausa * sr), np.float32)])
        pezzi.append(a)
        tempi.append((t, t + len(a) / sr))
        t += len(a) / sr
    onda = np.concatenate(pezzi)
    picco = float(np.abs(onda).max())
    if picco:
        onda = (onda * (0.85 / picco)).astype(np.float32)  # stesso livello, senza saturare il mix
    return onda, tempi

def _norm(w):
    return re.sub(r"\W", "", w.lower())

def allinea(wav, testi, tempi):
    """Parole del copione con i tempi ascoltati nel file voce. Ritorna (parole, quota agganciata)."""
    import sherpa_onnx
    d = MODELLI / PK
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{d}/encoder.int8.onnx", decoder=f"{d}/decoder.int8.onnx",
        joiner=f"{d}/joiner.int8.onnx", tokens=f"{d}/tokens.txt", model_type="nemo_transducer")
    parole, ok = [], 0
    raw = run_bytes(["ffmpeg", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
    audio = np.frombuffer(raw, np.float32)
    for n, (testo, (a, b)) in enumerate(zip(testi, tempi)):
        s = rec.create_stream()
        s.accept_waveform(16000, audio[int(a * 16000):int(b * 16000)])
        rec.decode_stream(s)
        sentite = []
        for tok, ts in zip(s.result.tokens, s.result.timestamps):
            if tok.startswith((" ", "▁")) or not sentite:
                sentite.append([tok.strip(" ▁"), a + ts])
            else:
                sentite[-1][0] += tok
        scritte = testo.split()
        inizi = [None] * len(scritte)
        m = difflib.SequenceMatcher(a=[_norm(w) for w in scritte], b=[_norm(w) for w, _ in sentite], autojunk=False)
        for blocco in m.get_matching_blocks():
            for i in range(blocco.size):
                inizi[blocco.a + i] = sentite[blocco.b + i][1]
                ok += 1
        noti = [(i, t) for i, t in enumerate(inizi) if t is not None]
        punti = [(-1, a)] + noti + [(len(scritte), b - 0.25)]
        xs, ys = zip(*punti)
        inizi = np.interp(range(len(scritte)), xs, ys)
        for i, w in enumerate(scritte):
            fine = inizi[i + 1] if i + 1 < len(scritte) else b - 0.15
            parole.append(dict(w=w, s=round(float(inizi[i]), 3), e=round(float(max(fine, inizi[i] + 0.08)), 3), scena=n))
    return parole, ok / max(1, len(parole))

def run_bytes(cmd):
    import subprocess
    return subprocess.run([str(c) for c in cmd], capture_output=True, check=True).stdout

def colonna(voce, tagli, musica, out):
    """Voce + accordo di sottofondo e soffio ai cambi scena, sintetizzati qui (nessun brano di terzi)."""
    import soundfile as sf
    mix = voce.astype(np.float32).copy()
    if musica:
        t = np.arange(len(mix)) / SR
        pad = sum(np.sin(2 * np.pi * f * t) for f in (130.8, 164.8, 196.0)) / 3
        sfuma = np.clip(np.minimum(t, t[-1] - t) / 1.0, 0, 1)
        mix += (0.035 * pad * sfuma).astype(np.float32)
        rng = np.random.default_rng(7)
        n = int(0.3 * SR)
        soffio = np.convolve(rng.standard_normal(n), np.ones(12) / 12, "same") * np.sin(np.linspace(0, np.pi, n)) ** 2
        for c in tagli:
            i = max(0, int(c * SR) - n // 2)
            mix[i:i + n] += (0.08 * soffio[:len(mix[i:i + n])]).astype(np.float32)
    sf.write(out, np.clip(mix, -1, 1), SR)
