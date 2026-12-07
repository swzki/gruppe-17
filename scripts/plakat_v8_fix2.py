#!/usr/bin/env python3
"""Mikro-Fix auf Take 05: oliver Fleck am linken Unterarm + helle Glow-Flaeche unter dem
Roboter werden zu plain creme bzw. weichem dunklem Kontaktschatten. Init = v8inpaint_05,
Maske = zwei enge Rechtecke, Denoise 0.45.
"""
import json
import random
import subprocess
import sys
import time
import urllib.request

from PIL import Image, ImageDraw

REPO = "/Volumes/HOME5/AI/fd0001576/5. semester/gruppe-17"
TAKE = f"{REPO}/renders/plakat/Krea2_turbo_plakat_prima_v8inpaint_05_.png"
MASK_OUT = f"{REPO}/renders/plakat/v8fix2_mask.png"
BASE_WF = f"{REPO}/comfy_workflows/image_krea2_turbo_t2i.json"
OUT = f"{REPO}/renders/plakat/Krea2_turbo_plakat_prima_v8fix2_01_.png"

W, H = 880, 1312
RECTS = [
    (243, 776, 317, 856),   # linker Unterarm: oliver Fleck weg
    (293, 903, 582, 972),   # Glow unter dem Roboter -> Kontaktschatten
]
mask = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(mask)
for x0, y0, x1, y1 in RECTS:
    d.rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 5], fill=255)
mask.save(MASK_OUT)
print("mask saved", MASK_OUT)

caption = open(f"{REPO}/scripts/plakat_v8_caption_hardened.txt").read().strip()
caption += (" Both cream forearm shells are plain with rust streaks and no olive fabric patch; on the "
            "asphalt directly under the robot only a soft dark contact shadow, no bright glow.")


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
wf["30:3"]["inputs"]["denoise"] = 0.45
seed = random.randrange(1, 2**53)
wf["30:3"]["inputs"]["seed"] = seed
wf["29"]["inputs"]["filename_prefix"] = "krea2/plakat_prima_v8fix2"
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