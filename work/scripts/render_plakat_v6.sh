#!/bin/zsh
# Plakat v6 (schlanker Roboter nach Character Sheet) — 3 Rolls, je eigener Seed, batch 1
# Renderstraße lt. Skill filmplakat-krea2 §8: HTTP-POST auf lokale ComfyUI, 2:3 @ 1.1 MP, multiple 16
set -u
REPO="/Volumes/HOME5/AI/fd0001576/5. semester/gruppe-17"
BASE="$REPO/comfy_workflows/image_krea2_turbo_t2i.json"
DOC="$REPO/comfy_workflows/image_krea2_turbo_plakat_v6.json"
OUT="$REPO/renders/plakat"
mkdir -p "$OUT"

CAPTION_FILE="$REPO/scripts/plakat_v6_caption.txt"

for i in 2 3; do
  SEED=$(python3 -c "import random; print(random.randrange(1, 2**53))")
  WF="$REPO/scripts/.wf_plakat_v6_roll$i.json"
  python3 - "$BASE" "$WF" "$CAPTION_FILE" "$SEED" "$i" "$DOC" <<'PY'
import json, sys, shutil
base, wf_path, cap_path, seed, idx, doc_path = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], sys.argv[6]
with open(base) as f:
    wf = json.load(f)
with open(cap_path) as f:
    caption = f.read().strip()
wf["30:19"]["inputs"]["value"] = caption
wf["49"]["inputs"]["aspect_ratio"] = "2:3 (Portrait Photo)"
wf["49"]["inputs"]["megapixels"] = 1.1
wf["49"]["inputs"]["multiple"] = 16
wf["30:5"]["inputs"]["batch_size"] = 1
wf["30:3"]["inputs"]["seed"] = seed
wf["29"]["inputs"]["filename_prefix"] = f"krea2/plakat_prima_schlank_v6_roll{idx}"
with open(wf_path, "w") as f:
    json.dump(wf, f, indent=2, ensure_ascii=False)
    f.write("\n")
if idx == "1":  # Doc-Exemplar ins comfy_workflows/ (Roll 1 mit Seed)
    shutil.copyfile(wf_path, doc_path)
print("seed", seed)
PY
  [ $? -ne 0 ] && exit 1

  PROMPT_ID=$(python3 - "$WF" <<'PY'
import json, sys, urllib.request
with open(sys.argv[1]) as f:
    wf = json.load(f)
req = urllib.request.Request(
    "http://127.0.0.1:8188/prompt",
    data=json.dumps({"prompt": wf}).encode(),
    headers={"Content-Type": "application/json"},
)
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(json.load(r)["prompt_id"])
except urllib.error.HTTPError as e:
    print("ERROR:", e.code, e.read().decode()[:2000], file=sys.stderr)
    sys.exit(1)
PY
  ) || exit 1
  echo "roll $i prompt_id: $PROMPT_ID"

  DONE=""
  for p in $(seq 1 90); do
    sleep 10
    DONE=$(curl -s -m 10 "http://127.0.0.1:8188/history/$PROMPT_ID" | python3 -c '
import json, sys
h = json.load(sys.stdin)
if not h:
    print("pending"); sys.exit(0)
e = h[list(h)[0]]
st = (e.get("status") or {}).get("status_str")
imgs = []
for o in (e.get("outputs") or {}).values():
    for im in o.get("images", []):
        imgs.append(im["filename"] + "|" + str(im.get("subfolder", "")))
if imgs:
    print("done|" + ",".join(imgs))
elif st in ("error", "failed"):
    print("error|" + json.dumps((e.get("status") or {}).get("messages", []))[:1200])
else:
    print("pending")
')
    case "$DONE" in
      done*) break ;;
      error*) echo "RENDER ERROR roll $i: $DONE"; exit 1 ;;
    esac
  done
  case "$DONE" in
    done*) ;;
    *) echo "TIMEOUT roll $i"; exit 1 ;;
  esac

  FN="${DONE#done|}"; FN="${FN%%,*}"; SUB="${FN#*|}"; FN="${FN%%|*}"
  curl -s -m 60 -G "http://127.0.0.1:8188/view" \
    --data-urlencode "filename=$FN" \
    --data-urlencode "subfolder=$SUB" \
    --data-urlencode "type=output" \
    -o "$OUT/Krea2_turbo_plakat_prima_schlank_v6_0${i}_.png"
  echo "saved: $OUT/Krea2_turbo_plakat_prima_schlank_v6_0${i}_.png"
done
echo "ALL ROLLS DONE"