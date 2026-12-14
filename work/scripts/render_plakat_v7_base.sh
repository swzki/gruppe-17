#!/bin/zsh
# Plakat v7 Base-Roll: Front-Ansicht des Roboters ( fuer Sheet-Cutout + Inpaint-Relight )
set -u
REPO="/Volumes/HOME5/AI/fd0001576/5. semester/gruppe-17"
BASE="$REPO/comfy_workflows/image_krea2_turbo_t2i.json"
OUT="$REPO/renders/plakat"
WF="$REPO/scripts/.wf_plakat_v8base.json"
SEED=$(python3 -c "import random; print(random.randrange(1, 2**53))")
echo "seed $SEED"

python3 - "$BASE" "$WF" "$REPO/scripts/plakat_v8_caption.txt" "$SEED" <<'PY'
import json, sys
base, wf_path, cap_path, seed = sys.argv[1:5]
with open(base) as f:
    wf = json.load(f)
wf["30:19"]["inputs"]["value"] = open(cap_path).read().strip()
wf["49"]["inputs"]["aspect_ratio"] = "2:3 (Portrait Photo)"
wf["49"]["inputs"]["megapixels"] = 1.1
wf["49"]["inputs"]["multiple"] = 16
wf["30:5"]["inputs"]["batch_size"] = 1
wf["30:3"]["inputs"]["seed"] = int(seed)
wf["29"]["inputs"]["filename_prefix"] = "krea2/plakat_prima_v8base"
with open(wf_path, "w") as f:
    json.dump(wf, f, indent=2, ensure_ascii=False)
PY

PROMPT_ID=$(python3 - "$WF" <<'PY'
import json, sys, urllib.request
with open(sys.argv[1]) as f:
    wf = json.load(f)
req = urllib.request.Request("http://127.0.0.1:8188/prompt",
    data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=30) as r:
    print(json.load(r)["prompt_id"])
PY
) || exit 1
echo "prompt_id: $PROMPT_ID"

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
    print("error")
else:
    print("pending")
')
  [ "$DONE" = done ] && break
  case "$DONE" in
    done*) break ;;
    error*) echo "RENDER ERROR"; exit 1 ;;
  esac
done
case "$DONE" in
  done*) ;;
  *) echo "TIMEOUT"; exit 1 ;;
esac
FN="${DONE#done|}"; FN="${FN%%,*}"; SUB="${FN#*|}"; FN="${FN%%|*}"
curl -s -m 60 -G "http://127.0.0.1:8188/view" \
  --data-urlencode "filename=$FN" --data-urlencode "subfolder=$SUB" --data-urlencode "type=output" \
  -o "$OUT/Krea2_turbo_plakat_prima_v8base_01_.png"
echo "saved: $OUT/Krea2_turbo_plakat_prima_v8base_01_.png"