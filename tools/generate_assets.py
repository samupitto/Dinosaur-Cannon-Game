#!/usr/bin/env python3
"""Regenerate the game's placeholder art and synthesized audio.

The original sprite/music folders were never committed (``img`` and ``music``
were empty files), so the game rendered blank. These assets are drawn /
synthesized procedurally: drop real art with the same filenames into
``img/`` and ``music/`` to replace them.

Usage:  pip install Pillow && python tools/generate_assets.py
Audio encoding to .mp3 needs ffmpeg on PATH; without it, .wav files are
written next to the expected .mp3 names and a warning is printed.
"""
import math
import os
import random
import struct
import subprocess
import wave

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "img")
MUSIC = os.path.join(ROOT, "music")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:
        return ImageFont.load_default()


def gradient(w, h, top, bottom):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img


def landscape(w=1600, h=900, top=(38, 70, 120), bottom=(240, 180, 110), title=None, dark=False):
    img = gradient(w, h, top, bottom)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([w * 0.78, h * 0.08, w * 0.78 + 130, h * 0.08 + 130], fill=(255, 214, 90, 255))
    random.seed(7)
    for layer, (base, col) in enumerate([(0.62, (70, 90, 110, 255)), (0.74, (52, 84, 62, 255))]):
        pts = [(0, h)]
        for x in range(0, w + 200, 200):
            pts.append((x, h * base - random.randint(0, int(h * 0.16))))
        pts.append((w, h))
        d.polygon(pts, fill=col)
    d.rectangle([0, h * 0.88, w, h], fill=(46, 64, 40, 255))
    for x in range(40, w, 160):  # palm-ish silhouettes
        d.line([(x, h * 0.92), (x + 14, h * 0.78)], fill=(30, 48, 32, 255), width=10)
        for a in range(-70, 80, 35):
            d.line([(x + 14, h * 0.78), (x + 14 + 70 * math.cos(math.radians(a)),
                    h * 0.78 - 46 * abs(math.sin(math.radians(a))) - 8)], fill=(30, 70, 40, 255), width=7)
    if title:
        f = font(92)
        d.text((w / 2 + 4, h * 0.16 + 4), title, font=f, anchor="mm", fill=(0, 0, 0, 180))
        d.text((w / 2, h * 0.16), title, font=f, anchor="mm", fill=(255, 240, 200, 255))
    if dark:
        d.rectangle([0, 0, w, h], fill=(10, 8, 30, 110))
    return img


def dino(size=512, body=(74, 160, 84), belly=(210, 235, 190), accent=(240, 120, 60), kind="rex"):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size / 512
    def P(*pts):
        return [(x * s, y * s) for x, y in pts]
    # tail + body + neck/head
    d.polygon(P((70, 360), (210, 300), (230, 390), (90, 430)), fill=body)
    d.ellipse(P((170, 240), (400, 440)), fill=body)
    d.ellipse(P((230, 320), (380, 435)), fill=belly)
    d.polygon(P((340, 300), (400, 150), (470, 150), (430, 330)), fill=body)
    d.ellipse(P((390, 105), (500, 215)), fill=body)
    d.polygon(P((455, 165), (512, 190), (455, 215)), fill=body)  # snout
    for x in range(462, 505, 12):  # teeth
        d.polygon(P((x, 196), (x + 7, 196), (x + 3, 214)), fill=(255, 255, 255, 255))
    d.ellipse(P((428, 132), (452, 156)), fill=(255, 255, 255, 255))
    d.ellipse(P((436, 140), (448, 152)), fill=(20, 20, 20, 255))
    # legs + arm
    for x in (215, 330):
        d.rectangle(P((x, 405), (x + 42, 492)), fill=body)
        d.polygon(P((x, 492), (x + 66, 492), (x + 42, 468)), fill=body)
    d.line(P((385, 330), (440, 385)), fill=body, width=int(22 * s))
    # back plates / spikes
    for i, x in enumerate(range(185, 380, 42)):
        y = 258 - 26 * math.sin(i / 4 * math.pi)
        d.polygon(P((x, y), (x + 20, y - 52), (x + 42, y)), fill=accent)
    if kind == "trike":  # frill + horn
        d.ellipse(P((350, 60), (505, 250)), fill=accent)
        d.ellipse(P((395, 105), (500, 215)), fill=body)
        d.polygon(P((478, 150), (512, 118), (500, 175)), fill=(245, 240, 220, 255))
        d.ellipse(P((428, 132), (452, 156)), fill=(255, 255, 255, 255))
        d.ellipse(P((436, 140), (448, 152)), fill=(20, 20, 20, 255))
    elif kind == "stego":
        for i, x in enumerate(range(180, 400, 36)):
            y = 250 - 30 * math.sin(i / 6 * math.pi)
            d.polygon(P((x, y), (x + 18, y - 78), (x + 38, y)), fill=accent)
    elif kind == "ptero":
        d.polygon(P((60, 300), (300, 150), (330, 260), (120, 360)), fill=body)
        d.polygon(P((452, 300), (512, 300), (452, 360)), fill=body)
    elif kind == "boss":  # cyborg eye + plating
        d.ellipse(P((424, 128), (458, 162)), fill=(255, 60, 60, 255))
        d.rectangle(P((200, 270), (330, 360)), outline=(180, 200, 220, 255), width=int(8 * s))
        d.line(P((200, 315), (330, 315)), fill=(180, 200, 220, 255), width=int(6 * s))
    return img


def save(img, name):
    path = os.path.join(IMG, name)
    img.convert("RGB" if name.endswith(".jpg") else "RGBA").save(path)
    print("img/" + name)


def make_images():
    os.makedirs(IMG, exist_ok=True)
    save(landscape(title="DINOSAUR CANNON"), "dinosaurscreen.png")
    save(landscape(), "background1.png")
    save(landscape(top=(60, 30, 70), bottom=(230, 110, 60), dark=True), "estinzione_background.png")
    save(landscape(top=(90, 140, 190), bottom=(250, 210, 150)), "dinosfondo.jpg")
    # podium
    img = landscape(top=(40, 40, 90), bottom=(150, 120, 180), title="TOP 3")
    d = ImageDraw.Draw(img)
    for cx, top, label in [(800, 330, "1"), (500, 520, "2"), (1100, 520, "3")]:
        d.rectangle([cx - 150, top, cx + 150, 900], fill=(194, 178, 128))
        d.text((cx, top + 90), label, font=font(110), anchor="mm", fill=(60, 45, 20))
    save(img, "podium.png")
    # mascotte: tall dino
    m = Image.new("RGBA", (600, 1000), (0, 0, 0, 0))
    m.alpha_composite(dino(600, body=(90, 180, 200), accent=(250, 200, 70)), (0, 380))
    save(m, "mascotte.png")
    avatars = {
        "tricerabro_icon.png": dict(body=(200, 140, 80), kind="trike"),
        "pterodabro_icon.png": dict(body=(150, 110, 200), kind="ptero"),
        "stegosabro_icon.png": dict(body=(90, 170, 120), kind="stego"),
        "tyrannobro_icon.png": dict(body=(74, 160, 84)),
        "velocibro_icon.png": dict(body=(220, 170, 60)),
        "brontosabro.png": dict(body=(110, 190, 170)),
        "calciosabro.png": dict(body=(240, 240, 240), accent=(40, 40, 40)),
        "tramontosabro.png": dict(body=(240, 130, 90), accent=(120, 60, 160)),
        "pokersabro.png": dict(body=(60, 60, 70), accent=(220, 50, 60)),
        "gamersabro.png": dict(body=(70, 220, 160), accent=(40, 40, 90)),
        "pancakesabro.png": dict(body=(235, 200, 140), accent=(160, 100, 50)),
        "piscinasabro.png": dict(body=(80, 190, 235), accent=(255, 240, 160)),
    }
    for name, kw in avatars.items():
        save(dino(512, **kw), name)
    save(dino(512, body=(200, 90, 70), accent=(255, 210, 80)), "winipo.png")
    boss = Image.new("RGBA", (1024, 962), (0, 0, 0, 0))
    boss.alpha_composite(dino(962, body=(120, 70, 160), accent=(255, 70, 70), kind="boss"), (30, 0))
    save(boss, "bossosauro.png")
    # tank + cannon
    t = Image.new("RGBA", (512, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle([60, 90, 452, 230], 40, fill=(90, 110, 70, 255))
    d.rounded_rectangle([170, 40, 350, 120], 30, fill=(70, 90, 55, 255))
    for x in range(80, 450, 62):
        d.ellipse([x, 205, x + 56, 261], fill=(40, 40, 40, 255))
        d.ellipse([x + 16, 221, x + 40, 245], fill=(150, 150, 150, 255))
    d.text((256, 150), "DINO-1", font=font(44), anchor="mm", fill=(240, 240, 210, 255))
    save(t, "TankV1.png")
    c = Image.new("RGBA", (128, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([34, 30, 94, 512], 24, fill=(60, 65, 75, 255))
    d.rectangle([22, 0, 106, 70], fill=(35, 38, 45, 255))
    d.rectangle([34, 150, 94, 185], fill=(240, 160, 60, 255))
    save(c, "Cannons.png")
    # meteor / rock / ptero / small sprites
    for name, col in [("meteor.png", (150, 110, 90)), ("roccia_grossa.png", (130, 130, 140))]:
        r = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(r)
        random.seed(len(name))
        pts = [(256 + 210 * math.cos(a), 256 + 210 * math.sin(a) * random.uniform(0.8, 1.0))
               for a in [i * math.pi / 7 for i in range(14)]]
        d.polygon(pts, fill=col + (255,))
        for _ in range(9):
            x, y, rad = random.randint(130, 380), random.randint(130, 380), random.randint(18, 48)
            d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=tuple(max(c - 35, 0) for c in col) + (255,))
        if name == "meteor.png":
            d.polygon([(180, 90), (330, 90), (256, 0)], fill=(255, 140, 50, 200))
        save(r, name)
    p = Image.new("RGBA", (512, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.polygon([(20, 200), (230, 90), (260, 190), (90, 260)], fill=(150, 110, 200, 255))
    d.polygon([(492, 200), (290, 90), (262, 190), (420, 260)], fill=(130, 95, 180, 255))
    d.ellipse([225, 130, 300, 230], fill=(170, 130, 220, 255))
    d.polygon([(285, 140), (390, 115), (300, 175)], fill=(240, 190, 90, 255))
    d.ellipse([262, 148, 282, 168], fill=(20, 20, 20, 255))
    save(p, "ptero.png")
    for name, col, rad in [("goma.png", (245, 245, 245), 60), ("meteor_caller.png", (255, 170, 60), 90)]:
        b = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.ellipse([128 - rad, 128 - rad, 128 + rad, 128 + rad], fill=col + (255,))
        d.ellipse([128 - rad // 2, 128 - rad // 2, 128 + rad // 3, 128 + rad // 3], fill=(255, 255, 255, 160))
        save(b, name)
    tg = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(tg)
    for rad, col in [(120, (220, 40, 40)), (88, (255, 255, 255)), (56, (220, 40, 40)), (26, (255, 255, 255))]:
        d.ellipse([128 - rad, 128 - rad, 128 + rad, 128 + rad], fill=col + (255,))
    save(tg, "target.png")
    pb = Image.new("RGBA", (948, 215), (0, 0, 0, 0)); d = ImageDraw.Draw(pb)
    d.rounded_rectangle([6, 6, 942, 209], 60, outline=(240, 240, 240, 255), width=14)
    d.rounded_rectangle([30, 30, 918, 185], 45, outline=(240, 170, 60, 255), width=8)
    save(pb, "powerbar.png")


def synth(seconds, notes, sr=22050, kind="loop"):
    """notes: list of (start_s, dur_s, freq_hz, amp). Returns 16-bit PCM bytes."""
    n = int(seconds * sr)
    buf = [0.0] * n
    for start, dur, freq, amp in notes:
        i0, i1 = int(start * sr), min(n, int((start + dur) * sr))
        for i in range(i0, i1):
            t = (i - i0) / sr
            env = min(t / 0.02, 1.0) * math.exp(-2.2 * t / dur)
            f = freq * (1 - 0.5 * t / dur) if kind == "drop" else freq
            buf[i] += amp * env * (math.sin(2 * math.pi * f * t) + 0.3 * math.sin(4 * math.pi * f * t))
    peak = max(0.001, max(abs(v) for v in buf))
    scale = 0.85 / peak
    return b"".join(struct.pack("<h", int(max(-1, min(1, v * scale)) * 32767)) for v in buf)


def write_audio(name, seconds, notes, kind="loop"):
    wav_path = os.path.join(MUSIC, name + ".tmp.wav")
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
        w.writeframes(synth(seconds, notes, kind=kind))
    mp3 = os.path.join(MUSIC, name)
    try:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav_path,
                        "-codec:a", "libmp3lame", "-b:a", "64k", mp3], check=True)
        os.remove(wav_path)
    except (OSError, subprocess.CalledProcessError):
        os.replace(wav_path, mp3.replace(".mp3", ".wav"))
        print("WARNING: ffmpeg missing, wrote .wav for", name)
    print("music/" + name)


def loop_notes(root, pattern, bars=4, step=0.25):
    notes = []
    scale = [0, 3, 5, 7, 10, 12, 15]
    for bar in range(bars):
        for i, deg in enumerate(pattern):
            t = (bar * len(pattern) + i) * step
            notes.append((t, step * 1.8, root * 2 ** (scale[deg % len(scale)] / 12), 0.5))
        notes.append((bar * len(pattern) * step, len(pattern) * step, root / 2, 0.35))
    return notes


def make_audio():
    os.makedirs(MUSIC, exist_ok=True)
    write_audio("Your Jurassic Era.mp3", 8, loop_notes(220, [0, 2, 4, 5, 4, 2, 1, 2]))
    write_audio("Jurassic Groove.mp3", 8, loop_notes(196, [0, 0, 3, 0, 4, 3, 2, 1]))
    write_audio("Survive the dinos.mp3", 8, loop_notes(174, [0, 1, 0, 3, 0, 4, 3, 1]))
    write_audio("CYRANNUS ROARING.mp3", 8, loop_notes(130, [0, 0, 1, 0, 0, 3, 1, 0]))
    write_audio("End of Days.mp3", 8, loop_notes(146, [5, 4, 3, 2, 3, 1, 0, 0]))
    write_audio("roar.mp3", 1.6, [(0, 1.5, 140, 0.9), (0.1, 1.3, 95, 0.8)], kind="drop")
    write_audio("meteor.mp3", 2.0, [(0, 1.9, 900, 0.6)], kind="drop")
    write_audio("caller.mp3", 0.8, [(0, 0.35, 880, 0.6), (0.35, 0.4, 1320, 0.6)])
    write_audio("impatto.mp3", 1.2, [(0, 1.1, 90, 1.0), (0, 0.5, 55, 0.9)], kind="drop")


if __name__ == "__main__":
    make_images()
    make_audio()
    print("Done.")
