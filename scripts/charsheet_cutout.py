#!/usr/bin/env python3
"""Segmentiert den FRONT-Roboter aus dem Character Sheet (Top-Left-Panel) per Flood-Fill
vom Panelrand aus (gradiententolerant, uebernimmt Vignette).

Erzeugt:
  renders/plakat/v7_robot_rgba.png    RGBA-Crop (alpha = Robotersilhouette, gefedert)
  renders/plakat/v7_robot_crop.png    Rechteck-Crop (bbox + Marge, RGB) fuer den Composite
  renders/plakat/v7_robot_bbox.json   bbox im Sheet-Koordinatensystem
  renders/plakat/v7_cutout_vis.png    QA-Visualisierung
"""
import json
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

SHEET = "renders/final/charactersheet_prima_final_vollstaendig.png"
OUT_RGB = "renders/plakat/v7_robot_rgba.png"
OUT_CROP = "renders/plakat/v7_robot_crop.png"
OUT_BBOX = "renders/plakat/v7_robot_bbox.json"
OUT_VIS = "renders/plakat/v7_cutout_vis.png"

sheet = Image.open(SHEET).convert("RGB")
W, H = sheet.size
x0, x1 = 0, W // 3
y0, y1 = 0, int(H * 0.52)
region = np.asarray(sheet)[y0:y1, x0:x1].astype(np.int16)
rh, rw = region.shape[:2]

# Flood-Fill ueber den weichen Hintergrund (Nachbarschritt-Toleranz klein, globale Kappe gross)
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
# groesste Komponente
lbl = np.zeros((rh, rw), dtype=np.int32)
cur = 0
for sy in range(rh):
    row = robot[sy]
    for sx in np.where(row)[0]:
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
sizes = np.bincount(lbl.ravel())
sizes[0] = 0
robot = lbl == int(sizes.argmax())
print("robot px", int(robot.sum()))

ys, xs = np.where(robot)
by0, by1, bx0, bx1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1
print("bbox region", bx0, by0, bx1, by1)

M = 14
cy0, cy1 = max(0, by0 - M), min(rh, by1 + M)
cx0, cx1 = max(0, bx0 - M), min(rw, bx1 + M)

alpha = Image.fromarray((robot * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.5))
rgba = np.dstack([region.astype(np.uint8), np.asarray(alpha)])
Image.fromarray(rgba, "RGBA").crop((bx0, by0, bx1, by1)).save(OUT_RGB)
Image.fromarray(region.astype(np.uint8)).crop((cx0, cy0, cx1, cy1)).save(OUT_CROP)
json.dump({"sheet": [W, H], "bbox_in_sheet": [x0 + bx0, y0 + by0, x0 + bx1, y0 + by1],
           "crop_in_region": [cx0, cy0, cx1, cy1]},
          open(OUT_BBOX, "w"), indent=1)

vis = Image.new("RGB", (rw, rh), (255, 0, 255))
vis.paste(Image.fromarray(region.astype(np.uint8)), (0, 0), Image.fromarray((robot * 255).astype(np.uint8)))
vis.save(OUT_VIS)
print("saved", OUT_RGB, OUT_CROP, OUT_BBOX, OUT_VIS)