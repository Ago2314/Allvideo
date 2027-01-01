"""Adattamento delle clip, sottotitoli parola per parola, esportazione e controllo qualità."""
import math, re, subprocess
from comune import *

def adatta(clip, fotogrammi, out, pixel=False, zoom=0.05):
    """Porta la clip a 1080x1920 e al numero esatto di fotogrammi, sempre in movimento (rallenta o ripete)."""
    c, t = durata(clip), fotogrammi / FPS
    giri = max(1, math.ceil(t / (c * 1.8))) if pixel else 1     # solo gli effetti pixel si ripetono
    k = t / (c * giri)
    flag = "neighbor" if pixel else "lanczos"
    vf = (f"setpts={k:.6f}*PTS,fps={FPS},split[a][b];"
          f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.15[bg];"
          f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease:flags={flag}[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
          f"tpad=stop_mode=clone:stop_duration=1,"
          f"scale=w='2*trunc({W}*(1+{zoom}*min(t/{t:.3f},1))/2)':h=-2:eval=frame,crop={W}:{H},format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y", "-stream_loop", giri - 1, "-i", clip, "-filter_complex", vf,
         "-frames:v", fotogrammi, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", out])
    return k

def gruppi(parole, massimo=22):
    g = []
    for p in parole:
        if g and g[-1][-1]["scena"] == p["scena"] and len(g[-1]) < 4 and len(" ".join(x["w"] for x in g[-1] + [p])) <= massimo \
                and not g[-1][-1]["w"].endswith((".", "!", "?")):
            g[-1].append(p)
        else:
            g.append([p])
    return g

def esporta(clips, parole, audio, totale, out, y=1500, gancio=""):
    from PIL import Image, ImageDraw
    import render as base
    lista = out.with_suffix(".txt")
    lista.write_text("".join("file '" + str(c.resolve()).replace("'", "'\\''") + "'\n" for c in clips))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", str(audio), "-af", "loudnorm=I=-16:TP=-1.5,apad", "-ar", "48000", "-c:v", "libx264",
        "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-t", f"{totale / FPS:.4f}", str(out)],
        stdin=subprocess.PIPE)
    f, blocchi = base.font(72), gruppi(parole)
    for g, dopo in zip(blocchi, blocchi[1:]):          # nessun buco: ogni riga resta fino alla successiva
        g[-1]["e"] = dopo[0]["s"]
    for i in range(totale):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            raise RuntimeError("clip più corte del previsto")
        t = i / FPS
        img = Image.frombytes("RGB", (W, H), raw)
        g = next((g for g in blocchi if g[0]["s"] <= t < g[-1]["e"]), None)
        if g:
            d = ImageDraw.Draw(img)
            sp = d.textlength(" ", font=f)
            larg = [d.textlength(p["w"], font=f) for p in g]
            tot = sum(larg) + sp * (len(g) - 1)
            scala = min(1, (W - 120) / tot)
            font = base.font(int(72 * scala))
            larg = [d.textlength(p["w"], font=font) for p in g]
            sp = d.textlength(" ", font=font)
            x = (W - sum(larg) - sp * (len(g) - 1)) / 2
            d.rounded_rectangle((x - 30, y - 20, W - x + 30, y + 100), 24, fill=(12, 12, 18))
            attiva = max((k for k, p in enumerate(g) if p["s"] <= t), default=0)
            for k, p in enumerate(g):
                d.text((x, y), p["w"], font=font, fill="#ffe45c" if k == attiva else "white")
                x += larg[k] + sp
        if gancio and t < 3:
            base.centered(ImageDraw.Draw(img), gancio, 80, base.font(76), "white")
        enc.stdin.write(img.tobytes())
    enc.stdin.close()
    dec.stdout.close()
    dec.wait()
    if enc.wait():
        raise RuntimeError("esportazione ffmpeg fallita")
    lista.unlink()

def controlla(mp4, attesa, quota, cartella, rallentamento=1.0, parole=()):
    g = gruppi([dict(p) for p in parole])
    buchi = [b[0]["s"] - a[-1]["e"] for a, b in zip(g, g[1:]) if b[0]["s"] - a[-1]["e"] > 0.6]
    info = json.loads(run(["ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,width,height,r_frame_rate,duration:format=duration", "-of", "json", mp4]))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    dv = float(v["duration"])
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(mp4), "-vf", "freezedetect=n=0.001:d=2,blackdetect=d=0.5:pic_th=0.999:pix_th=0.05",
                        "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    fermi = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", r.stderr)]
    vol = re.search(r"mean_volume: (-?[\d.]+)", r.stderr)
    controlli = {
        "integrita": r.returncode == 0,
        "risoluzione": (v["width"], v["height"]) == (W, H),
        "fps": v["r_frame_rate"] == f"{FPS}/1",
        "durata": abs(dv - attesa) < 0.04,
        "audio": bool(vol) and float(vol[1]) > -45,
        "sottotitoli_agganciati": quota >= 0.7,
        "nessun_fermo_immagine_2s": not fermi,
        "nessun_nero": "black_start" not in r.stderr,
        "ritmo_clip": rallentamento <= 2.5,
        "sottotitoli_senza_buchi": not buchi,
    }
    run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vf", f"fps=8/{dv},scale=270:480,tile=4x2", "-frames:v", "1",
         cartella / "controllo.png"])
    return dict(controlli=controlli, durata=dv, risoluzione=f"{v['width']}x{v['height']}", fps=v["r_frame_rate"],
                quota_parole=round(quota, 3), fermi=fermi)
