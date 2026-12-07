#!/usr/bin/env python3
"""Character Sheet v3-Delta: Sheet-Roboter in Richtung Plakat-v3-Look inpainten.

Init = bestehendes vollstaendiges Sheet (Multi-View-Geometrie bleibt als Init-Latent
verankert), Maske = die sechs Roboter-Silhouetten (pro Panel per Flood-Fill segmentiert,
Labels ausserhalb der Masken-Rechtecke => Labels pixelidentisch), Caption = exakte v2-Sheet-
Caption aus comfy_workflows/image_krea2_turbo_charsheet_v2.json + Plaakat-v3-Delta-Saetze
(Schulter-Riemenstufen + Pack-Vorsprung, leicht gekippte Antenne mit roter Kugel, staerkere
vertikale Rost-Sprenkel, plain Front-Brust ohne Seiten-Sensor).
"""
import json
import random
import subprocess
import sys
import time
import urllib.request
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

REPO = "/Volumes/HOME5/AI/fd0001576/5. semester/gruppe-17"
SHEET = f"{REPO}/renders/final/charactersheet_prima_final_vollstaendig.png"
MASK_OUT = f"{REPO}/renders/plakat/v3_sheet_mask.png"
BASE_WF = f"{REPO}/comfy_workflows/image_krea2_turbo_charsheet_v2.json"
OUT = f"{REPO}/renders/charsheet/Krea2_turbo_charsheet_v3delta_01_.png"

DELTA = (" Consistent with the final poster: small brown leather backpack strap tabs sit on both "
         "shoulders with the olive canvas pack edge peeking behind them; the thin antenna rod leans "
         "slightly to the right and ends in a bright signal-red ball tip; the cream shells carry "
         "heavier vertical rust drip streaks below the seams; the front chest panel stays plain "
         "cream metal with no side sensor circle beside the amber eye.")


def flood_robot(region):
    rh, rw = region.shape[:2]
    flood = np.zeros((rh, rw), dtype=bool)
    q = deque()
    for sy, sx in [(0, 0), (0, rw - 1), (rh - 1, 0), (rh - 1, rw - 1), (0, rw // 2), (rh - 1, rw // 2)]:
        flood[sy, sx] = True
        q.append((sy, sx))
    seed_col = region[0, 0]
    while q:
        y, x = q.popleft()
        cy = region[y, x]
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < rh and 0 <= nx < rw and not flood[ny, nx]:
                cn = region[ny, nx]
                if np.abs(cn - cy).max() <= 7 and np.abs(cn - seed_col).max() <= 50:
                    flood[ny, nx] = True
                    q.append((ny, nx))
    robot = ~flood
    lbl = np.zeros((rh, rw), dtype=np.int32)
    cur = 0
    sizes = None
    for sy in range(rh):
        for sx in np.where(robot[sy])[0]:
            if lbl[sy, sx] == 0:
                cur += 1
                q = deque([(sy, sx)])
                lbl[sy, sx] = cur
                while q:
                    y, x = q.popleft()
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < rh and 0 <= nx < rw and robot[ny, nx] and lbl[ny, nx] == 0:
                            lbl[ny, nx] = cur
                            q.append((ny, nx))
    sz = np.bincount(lbl.ravel())
    sz[0] = 0
    return lbl == int(sz.argmax())


sheet_img = Image.open(SHEET).convert("RGB")
W, H = sheet_img.size
arr = np.asarray(sheet_img).astype(np.int16)

COLS = [(6, 506), (518, 1018), (1030, W - 6)]
ROWS = [(0, 505), (545, 975)]
mask = Image.new("L", (W, H), 0)
for (ry0, ry1) in ROWS:
    for (cx0, cx1) in COLS:
        region = arr[ry0:ry1, cx0:cx1]
        rob = flood_robot(region)
        m = Image.fromarray((rob * 255).astype(np.uint8), "L")
        mask.paste(m, (cx0, ry0))
        print("panel", cx0, ry0, "robot px", int(rob.sum()))
mask = mask.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(2))
mask.save(MASK_OUT)
print("mask saved", MASK_OUT)


def upload(path):
    out = subprocess.run(["curl", "-s", "-m", "60", "-F", f"image=@{path}", "-F", "type=input",
                          "-F", "overwrite=true", "http://127.0.0.1:8188/upload/image"],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)["name"]


sheet_name = upload(SHEET)
mask_name = upload(MASK_OUT)

with open(BASE_WF) as f:
    wf = json.load(f)
wf["30:19"]["inputs"]["value"] = wf["30:19"]["inputs"]["value"].strip() + DELTA
wf["40"] = {"inputs": {"image": sheet_name}, "class_type": "LoadImage"}
wf["41"] = {"inputs": {"image": mask_name}, "class_type": "LoadImage"}
wf["42"] = {"inputs": {"image": ["41", 0], "channel": "red"}, "class_type": "ImageToMask"}
wf["43"] = {"inputs": {"pixels": ["40", 0], "vae": ["30:12", 0]}, "class_type": "VAEEncode"}
wf["44"] = {"inputs": {"samples": ["43", 0], "mask": ["42", 0]}, "class_type": "SetLatentNoiseMask"}
del wf["30:5"]
wf["30:3"]["inputs"]["latent_image"] = ["44", 0]
wf["30:3"]["inputs"]["denoise"] = 0.5
seed = random.randrange(1, 2**53)
wf["30:3"]["inputs"]["seed"] = seed
wf["29"]["inputs"]["filename_prefix"] = "krea2/charsheet_v3delta"
print("seed", seed)

req = urllib.request.Request("http://127.0.0.1:8188/prompt",
                             data=json.dumps({"prompt": wf}).encode(),
                             headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=30) as r:
    pid = json.load(r)["prompt_id"]
print("prompt_id", pid)

for _ in range(150):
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