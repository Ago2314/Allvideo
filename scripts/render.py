#!/usr/bin/env python3
"""Crea un MP4 verticale da uno storyboard JSON. Richiede ffmpeg e Pillow.
Uso: render.py storyboard.json uscita.mp4 [--voce Alice]
Formato: {"scenes":[{"title":"...","text":"frase letta","colors":["#102040","#d0487a"]}]}"""
import argparse, json, os, shutil, subprocess, sys, tempfile, wave
from PIL import Image, ImageDraw, ImageFont, ImageColor

W, H, FPS = 1080, 1920, 30
FONTS = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "C:/Windows/Fonts/arialbd.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]

def font(size):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)

def run(*cmd):
    subprocess.run(cmd, check=True)

def voice(text, voice_name, wav):
    """Voce di macOS (say); altrove traccia muta di durata stimata."""
    if shutil.which("say"):
        aiff = wav + ".aiff"
        run("say", "-v", voice_name, "-o", aiff, "--", text)
        run("ffmpeg", "-loglevel", "error", "-y", "-i", aiff, "-af", "apad=pad_dur=0.3",
            "-ar", "44100", "-ac", "1", wav)
        return True
    secs = max(2.0, len(text.split()) / 2.5)
    run("ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
        "-t", str(secs), wav)
    return False

def wrap(draw, text, f, width):
    lines, line = [], ""
    for word in text.split():
        test = (line + " " + word).strip()
        if line and draw.textlength(test, font=f) > width:
            lines.append(line)
            line = word
        else:
            line = test
    return lines + [line] if line else lines

def centered(draw, text, y, f, fill):
    for i, line in enumerate(wrap(draw, text, f, W - 160)):
        draw.text((W / 2, y + i * f.size * 1.25), line, font=f, fill=fill,
                  anchor="ma", stroke_width=3, stroke_fill="black")

def background(colors):
    a, b = (ImageColor.getrgb(c) for c in colors)
    mask = Image.linear_gradient("L").resize((W, H))
    return Image.composite(Image.new("RGB", (W, H), b), Image.new("RGB", (W, H), a), mask)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("storyboard")
    ap.add_argument("output")
    ap.add_argument("--voce", default="Alice")
    args = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("Manca ffmpeg (su Mac: brew install ffmpeg)")
    with open(args.storyboard, encoding="utf-8") as fh:
        scenes = json.load(fh)["scenes"]
    if not scenes:
        sys.exit("Lo storyboard non ha scene")
    spoken = True
    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for n, sc in enumerate(scenes):
            wav = os.path.join(tmp, f"{n}.wav")
            spoken &= voice(sc["text"], args.voce, wav)
            with wave.open(wav) as w:
                frames = int(w.getnframes() / w.getframerate() * FPS + 1)
            words = sc["text"].split()
            chunks = [" ".join(words[i:i + 4]) for i in range(0, len(words), 4)]
            total = sum(len(c) for c in chunks)
            ends, acc = [], 0
            for c in chunks:
                acc += len(c)
                ends.append(acc / total)
            bg = background(sc.get("colors", ["#102040", "#d0487a"]))
            part = os.path.join(tmp, f"{n}.mp4")
            ff = subprocess.Popen(
                ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                 "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                 "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-shortest", part], stdin=subprocess.PIPE)
            for i in range(frames):
                p = i / frames
                img = bg.copy()
                d = ImageDraw.Draw(img)
                r = 260 + 120 * p
                d.ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), outline="white", width=8)
                slide = max(0, 1 - i / (FPS / 2)) ** 2 * 120
                centered(d, sc.get("title", ""), 300 + slide, font(90), "white")
                cue = next((c for c, e in zip(chunks, ends) if p < e), "")
                centered(d, cue, 1400, font(68), "#ffe45c")
                ff.stdin.write(img.tobytes())
            ff.stdin.close()
            if ff.wait():
                sys.exit("ffmpeg ha fallito")
            parts.append(part)
        lst = os.path.join(tmp, "list.txt")
        with open(lst, "w") as fh:
            fh.writelines(f"file '{p}'\n" for p in parts)
        run("ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
            "-c", "copy", args.output)
    print("Creato:", args.output, "" if spoken else "(SENZA VOCE: comando say non disponibile)")

if __name__ == "__main__":
    main()
