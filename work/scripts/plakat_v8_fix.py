#!/usr/bin/env python3
"""Fix-Pass auf den besten Inpaint-Take (01): Rucksack-Riemen vom Brustpanel wegmalen +
Antennen-Kugel in Signalrot. Init = Take 01, Maske = enge Rechtecke ueber Riemen/Kupfer-
Stuecken + Antennenspitze, Denoise 0.5, Caption sagt explizit: Brust plain, kein Harness,
Antennen-Kugel signalrot.
"""
import json
import random
import subprocess
import sys
import time
import urllib.request

import numpy as np
from PIL import Image, ImageDraw

REPO = "/Volumes/HOME5/AI/fd0001576/5. semester/gruppe-17"
TAKE = f"{REPO}/renders/plakat/Krea2_turbo_plakat_prima_v8inpaint_01_.png"
MASK_OUT = f"{REPO}/renders/plakat/v8fix_mask.png"
BASE_WF = f"{REPO}/comfy_workflows/image_krea2_turbo_t2i.json"
OUT = f"{REPO}/renders/plakat/Krea2_turbo_plakat_prima_v8fix_01_.png"

W, H = 880, 1312
RECTS = [
    (330, 625, 354, 790),   # linker Riemen Laeuft
    (350, 625, 398, 662),   # linker Schultersteg
    (288, 718, 318, 786),   # linker Rand-Umschlag
    (488, 625, 514, 790),   # rechter Riemen Laeuft
    (462, 625, 503, 662),   # rechter Schultersteg
    (508, 470, 532, 496),   # Antennenspitze
]
mask = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(mask)
for x0, y0, x1, y1 in RECTS:
    d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=255)
mask.save(MASK_OUT)
print("mask saved", MASK_OUT)

caption = open(f"{REPO}/scripts/plakat_v8_caption.txt").read().strip()
caption += (" From the front only the olive pack edges show at the shoulders; the chest panel "
            "stays plain cream metal with its rust streaks — no straps, no harness and no buckles "
            "cross the chest or shoulders; the thin antenna rod ends in a bright signal-red ball tip.")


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
wf["29"]["inputs"]["filename_prefix"] = "krea2/plakat_prima_v8fix"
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
                                "--data-urlencode", f"filename={im['filename']}",
                                "--data-urlencode", f"subfolder={im.get('subfolder', '')}",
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