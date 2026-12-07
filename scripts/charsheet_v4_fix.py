#!/usr/bin/env python3
"""Mikro-Delta auf Character-Sheet-Variante 01: Kronen-Luefter sichtbar machen (FRONT+HEAD)
und die Pincer-Klaue im ARM-Panel vollstaendig ins Panel holen.
Init = Krea2_turbo_charsheet_v4_01_.png, enge Rechteck-Masken, Denoise 0.5.
"""
import json
import random
import subprocess
import sys
import time
import urllib.request

from PIL import Image, ImageDraw

REPO = "/Volumes/HOME5/AI/fd0001576/5. semester/gruppe-17"
TAKE = f"{REPO}/renders/charsheet/Krea2_turbo_charsheet_v4_01_.png"
MASK_OUT = f"{REPO}/renders/charsheet/v4fix_mask.png"
BASE_WF = f"{REPO}/comfy_workflows/image_krea2_turbo_charsheet_v4.json"
OUT = f"{REPO}/renders/charsheet/Krea2_turbo_charsheet_v4fix_01_.png"

img = Image.open(TAKE)
W, H = img.size
print("take", W, H)

# Rechtecke als Fraktionen (aus Sichtpruefung der Variante 01)
RECTS = [
    (0.160, 0.045, 0.245, 0.095),   # FRONT: Kronenbereich Dome
    (0.130, 0.590, 0.310, 0.680),   # HEAD: Kronenbereich Dome
    (0.690, 0.900, 0.880, 0.995),   # ARM: Klaue unten vollstaendig
]
mask = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(mask)
for fx0, fy0, fx1, fy1 in RECTS:
    x0, y0, x1, y1 = int(fx0 * W), int(fy0 * H), int(fx1 * W), int(fy1 * H)
    d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=255)
mask.save(MASK_OUT)
print("mask saved", MASK_OUT)

caption = open(f"{REPO}/prompts/charsheet_v4_caption.txt").read().strip()
caption += (" The small dark oval vent on the crown of the dome is clearly visible in the FRONT and "
            "HEAD panels; in the ARM panel the complete three-fingered pincer claw sits fully inside "
            "the panel, not cropped by the panel edge.")


def upload(path):
    out = subprocess.run(["curl", "-s", "-m", "60", "-F", f"image=@{path}", "-F", "type=input",
                          "-F", "overwrite=true", "http://127.0.0.1:8188/upload/image"],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)["name"]


take_name = upload(TAKE)
mask_name = upload(MASK_OUT)

with open(BASE_WF) as f:
    wf = json.load(f)
wf["30:19"]["inputs"]["value"] = caption
wf["40"] = {"inputs": {"image": take_name}, "class_type": "LoadImage"}
wf["41"] = {"inputs": {"image": mask_name}, "class_type": "LoadImage"}
wf["42"] = {"inputs": {"image": ["41", 0], "channel": "red"}, "class_type": "ImageToMask"}
wf["43"] = {"inputs": {"pixels": ["40", 0], "vae": ["30:12", 0]}, "class_type": "VAEEncode"}
wf["44"] = {"inputs": {"samples": ["43", 0], "mask": ["42", 0]}, "class_type": "SetLatentNoiseMask"}
del wf["30:5"]
wf["30:3"]["inputs"]["latent_image"] = ["44", 0]
wf["30:3"]["inputs"]["denoise"] = 0.5
seed = random.randrange(1, 2**53)
wf["30:3"]["inputs"]["seed"] = seed
wf["29"]["inputs"]["filename_prefix"] = "krea2/charsheet_v4fix"
print("seed", seed)

req = urllib.request.Request("http://127.0.0.1:8188/prompt",
                             data=json.dumps({"prompt": wf}).encode(),
                             headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=30) as r:
    pid = json.load(r)["prompt_id"]
print("prompt_id", pid)

for _ in range(120):
    time.sleep(10)
    with urllib.request.urlopen(f"http://127.0.0.1:8188/history/{pid}", timeout=10) as r:
        h = json.load(r)
    if not h:
        continue
    e = h[list(h)[0]]
    st = (e.get("status") or {}).get("status_str")
    if e.get("outputs"):
        for o in e["outputs"].values():
            for im in o.get("images", []):
                subprocess.run(["curl", "-s", "-m", "60", "-G", "http://127.0.0.1:8188/view",
                                "--data-urlencode", "filename=" + im["filename"],
                                "--data-urlencode", "subfolder=" + im.get("subfolder", ""),
                                "--data-urlencode", "type=output", "-o", OUT], check=True)
                print("saved", OUT)
        sys.exit(0)
    if st in ("error", "failed"):
        for m in (e.get("status") or {}).get("messages", []):
            if m[0] == "execution_error":
                print("ERROR", m[1].get("node_id"), m[1].get("exception_message", "")[:400])
        sys.exit(1)
print("TIMEOUT")
sys.exit(1)