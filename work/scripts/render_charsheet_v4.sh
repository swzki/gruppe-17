#!/bin/zsh
# Character Sheet v4 (nach Plakat v4) — 1 Run, batch 2 als zwei Varianten
set -u
REPO="/Volumes/HOME5/AI/fd0001576/5. semester/gruppe-17"
BASE="$REPO/comfy_workflows/image_krea2_turbo_charsheet_v2.json"
WF="$REPO/scripts/.wf_charsheet_v4.json"
CAP="$REPO/prompts/charsheet_v4_caption.txt"
OUT="$REPO/renders/charsheet"
SEED=$(python3 -c "import random; print(random.randrange(1, 2**53))")
echo "seed $SEED"

python3 - "$BASE" "$WF" "$CAP" "$SEED" <<'PY'
import json, sys
base, wf_path, cap_path, seed = sys.argv[1:5]
with open(base) as f:
    wf = json.load(f)
wf["30:19"]["inputs"]["value"] = open(cap_path).read().strip()
wf["30:5"]["inputs"]["batch_size"] = 2
wf["30:3"]["inputs"]["seed"] = int(seed)
wf["29"]["inputs"]["filename_prefix"] = "krea2/charsheet_v4"
with open(wf_path, "w") as f:
    json.dump(wf, f, indent=2, ensure_ascii=False)
    f.write("\n")
import shutil
shutil.copyfile(wf_path, wf_path.replace("/scripts/.wf_charsheet_v4.json", "") + "/comfy_workflows/image_krea2_turbo_charsheet_v4.json")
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

for p in $(seq 1 120); do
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
  case "$DONE" in
    done*) break ;;
    error*) echo "RENDER ERROR"; exit 1 ;;
  esac
done
case "$DONE" in
  done*) ;;
  *) echo "TIMEOUT"; exit 1 ;;
esac
i=0
printf '%s\n' "${DONE#done|}" | tr ',' '\n' | while IFS='|' read -r fn sub; do
  i=$((i+1))
  curl -s -m 60 -G "http://127.0.0.1:8188/view" \
    --data-urlencode "filename=$fn" --data-urlencode "subfolder=$sub" --data-urlencode "type=output" \
    -o "$OUT/Krea2_turbo_charsheet_v4_0${i}_.png"
  echo "saved: $OUT/Krea2_turbo_charsheet_v4_0${i}_.png"
done
echo "DONE"