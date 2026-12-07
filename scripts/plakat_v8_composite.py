#!/usr/bin/env python3
"""Composite v2: Sheet-Roboter ALPHA-gefedert auf das alte Final-Plakat + gezeichnetes
Kontaktschatten-Ellipsen + enge Maske (Silhouette dilatiert UNION Schattenband).

Ziel: Das Init-Latent enthaelt den Roboter bereits weich in die Szene eingeblendet; die
Inpaint-Maske bleibt eng, damit Krea 2 (denoise ~0.45) nur Lichtintegration/Kanten macht
und die Sheet-Geometrie + Details nicht reinterpretiert (Lerp-Fehler v8inpaint_01:
Rucksackriemen vorne, Antennen-Kugel verloren).
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = "renders/final/plakat_prima_final.png"
RGBA = "renders/plakat/v7_robot_rgba.png"
OUT_COMP = "renders/plakat/v8_composite.png"
OUT_MASK = "renders/plakat/v8_mask.png"

# Roboter-Ausdehnung im RGBA-Crop (Sheet-bbox 64,25..473,485; Crop-Schnitt auf bbox => 0,0-basiert)
ANT_TOP, WHEEL_BOT = 0, 485 - 25
ROBOT_CX = (473 - 64) / 2

base = Image.open(BASE).convert("RGB")
W, H = base.size
rgba = Image.open(RGBA).convert("RGBA")

target_h = 0.34 * H
s = target_h / (WHEEL_BOT - ANT_TOP)
rw, rh = int(round(rgba.width * s)), int(round(rgba.height * s))
rgba_s = rgba.resize((rw, rh), Image.LANCZOS)

paste_x = int(round(0.50 * W - ROBOT_CX * s))
paste_y = int(round(0.72 * H - WHEEL_BOT * s))

comp = base.copy()
comp.paste(rgba_s, (paste_x, paste_y), rgba_s)

# Kontaktschatten unter den Reifen (weich, asphaltgrau)
shadow = Image.new("L", (W, H), 0)
sd = ImageDraw.Draw(shadow)
cx, cy = int(0.50 * W), int(paste_y + WHEEL_BOT * s + 4)
rx, ry = int(0.155 * W), int(0.016 * H)
sd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=150)
shadow = shadow.filter(ImageFilter.GaussianBlur(10))
comp_np = np.asarray(comp).astype(np.int16)
sh_np = (np.asarray(shadow).astype(np.float32) / 255.0)[..., None]
comp_np = (comp_np * (1 - sh_np) + np.array([58, 56, 52]) * sh_np).astype(np.uint8)
comp = Image.fromarray(comp_np)
comp.save(OUT_COMP)

# Maske: Silhouette (dilatiert) UNION Schattenellipsen-Flaeche, gefedert
sil = rgba_s.split()[3].point(lambda p: 255 if p > 128 else 0)
mask = Image.new("L", (W, H), 0)
mask.paste(sil, (paste_x, paste_y))
mask = mask.filter(ImageFilter.MaxFilter(23))
mask_np = np.maximum(np.asarray(mask), (np.asarray(shadow) > 12).astype(np.uint8) * 255)
mask = Image.fromarray(mask_np).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(3))
mask.save(OUT_MASK)

print("base", W, H, "scale", round(s, 3), "paste", paste_x, paste_y, "robot", rw, rh)
print("saved", OUT_COMP, OUT_MASK)