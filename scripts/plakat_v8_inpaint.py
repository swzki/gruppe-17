#!/usr/bin/env python3
"""Inpaint-Relight: Sheet-Roboter-Composite in die Plakat-Base einarbeiten.

Krea 2 Turbo (lokal) mit SetLatentNoiseMask: nur der Maskenbereich (Roboter + Schattenband)
wird neu gesampelt (Denoise 0.55), Rest — Typografie, Szene — bleibt pixelidentisch.
Die Robotergeometrie kommt 1:1 aus dem Character Sheet (Init-Latent), das Modell liefert nur
Lichtintegration, Kantenuebergaenge und Schatten.
"""
import json
import subprocess
import sys
import time
import urllib.request

REPO = "/Volumes/HOME5/AI/fd0001576/5. semester/gruppe-17"
BASE_WF = f"{REPO}/comfy_workflows/image_krea2_turbo_t2i.json"
CAPTION = sys.argv[2] if len(sys.argv) > 2 else f"{REPO}/scripts/plakat_v8_caption.txt"
COMP = f"{REPO}/renders/plakat/v8_composite.png"
MASK = f"{REPO}/renders/plakat/v8_mask.png"
SUFFIX = sys.argv[1] if len(sys.argv) > 1 else "01"
OUT = f"{REPO}/renders/plakat/Krea2_turbo_plakat_prima_v8inpaint_{SUFFIX}_.png"


def upload(path):
    out = subprocess.run(
        ["curl", "-s", "-m", "60", "-F", f"image=@{path}", "-F", "type=input",
         "-F", "overwrite=true", "http://127.0.0.1:8188/upload/image"],
        capture_output=True, text=True, check=True)
    name = json.loads(out.stdout)["name"]
    print("uploaded", path, "->", name)
    return name


def main():
    comp_name = upload(COMP)
    mask_name = upload(MASK)

    with open(BASE_WF) as f:
        wf = json.load(f)
    wf["30:19"]["inputs"]["value"] = open(CAPTION).read().strip()
    wf["30:6"]["inputs"]["text"] = ["30:21", 0]  # bleibt wie im Base-WF (Switch -> User-Prompt)
    # Init-Pfad: LoadImage(Composite) -> VAEEncode -> SetLatentNoiseMask(LoadImage Maske)
    wf["40"] = {"inputs": {"image": comp_name}, "class_type": "LoadImage"}
    wf["41"] = {"inputs": {"image": mask_name}, "class_type": "LoadImage"}
    wf["42"] = {"inputs": {"image": ["41", 0], "channel": "red"}, "class_type": "ImageToMask"}
    wf["43"] = {"inputs": {"pixels": ["40", 0], "vae": ["30:12", 0]}, "class_type": "VAEEncode"}
    wf["44"] = {"inputs": {"samples": ["43", 0], "mask": ["42", 0]}, "class_type": "SetLatentNoiseMask"}
    del wf["30:5"]  # EmptyLatentImage entfaellt
    wf["30:3"]["inputs"]["latent_image"] = ["44", 0]
    wf["30:3"]["inputs"]["denoise"] = float(sys.argv[3]) if len(sys.argv) > 3 else 0.45
    import random
    seed = random.randrange(1, 2**53)
    wf["30:3"]["inputs"]["seed"] = seed
    wf["29"]["inputs"]["filename_prefix"] = "krea2/plakat_prima_v8inpaint"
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
                    fn, sub = im["filename"], im.get("subfolder", "")
                    subprocess.run(["curl", "-s", "-m", "60", "-G", "http://127.0.0.1:8188/view",
                                    "--data-urlencode", f"filename={fn}",
                                    "--data-urlencode", f"subfolder={sub}",
                                    "--data-urlencode", "type=output", "-o", OUT], check=True)
                    print("saved", OUT)
            return
        if st in ("error", "failed"):
            for m in (e.get("status") or {}).get("messages", []):
                if m[0] == "execution_error":
                    print("ERROR", m[1].get("node_id"), m[1].get("exception_message", "")[:400])
            sys.exit(1)
    print("TIMEOUT")
    sys.exit(1)


if __name__ == "__main__":
    main()