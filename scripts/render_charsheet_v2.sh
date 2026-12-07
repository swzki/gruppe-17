#!/bin/zsh
# Render character sheet v2 (vollstaendig) via lokale ComfyUI HTTP-API (Projektpfad, s. log.md)
set -u
REPO="/Volumes/HOME5/AI/fd0001576/5. semester/gruppe-17"
WF="$REPO/comfy_workflows/image_krea2_turbo_charsheet_v2.json"
OUT="$REPO/renders/charsheet"
mkdir -p "$OUT"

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
echo "prompt_id: $PROMPT_ID"

for i in $(seq 1 120); do
  sleep 10
  HIST=$(curl -s -m 10 "http://127.0.0.1:8188/history/$PROMPT_ID")
  DONE=$(printf '%s' "$HIST" | python3 -c '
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
    print("error|" + json.dumps(e.get("status", {}).get("messages", []))[:1500])
else:
    print("pending")
')
  case "$DONE" in
    done*)
      printf '%s\n' "${DONE#done|}" | tr ',' '\n' | while IFS='|' read -r fn sub; do
        curl -s -m 60 -G "http://127.0.0.1:8188/view" \
          --data-urlencode "filename=$fn" \
          --data-urlencode "subfolder=$sub" \
          --data-urlencode "type=output" \
          -o "$OUT/$fn"
        echo "saved: $OUT/$fn"
      done
      exit 0
      ;;
    error*)
      echo "RENDER ERROR: $DONE"
      exit 1
      ;;
  esac
  echo "poll $i: pending"
done
echo "TIMEOUT after 20 min"
exit 1