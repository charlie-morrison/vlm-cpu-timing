#!/usr/bin/env bash
# Time VisionPsy2-850M (q4_k_m) on one fictional screenshot with llama-server on this machine's CPU.
# Two image settings: the model's natural size (min 64 / max 1024 image tokens) and the 1024-token floor
# llama.cpp recommends for Qwen-VL grounding. Two prompts each: read two values, locate one button.
set -uo pipefail
L=dl/llama-b13542
READ='This is a screenshot of a web checkout page. What is the order total, and what is the label of the green button? Answer in one short line.'
LOCATE='Locate the "Place order" button. Output its bounding box as JSON: {"bbox_2d": [x1, y1, x2, y2]}'
rc_all=0
for cfg in "natural 64 1024" "grounding 1024 1024"; do
  set -- $cfg; name=$1; mn=$2; mx=$3
  LD_LIBRARY_PATH=$L $L/llama-server -m dl/lm.gguf --mmproj dl/mmproj.gguf -c 8192 -ngl 0 -t "$(nproc)" --jinja \
    --no-warmup --image-min-tokens "$mn" --image-max-tokens "$mx" \
    --chat-template-kwargs '{"enable_thinking":false}' --host 127.0.0.1 --port 18731 > "srv-$name.log" 2>&1 &
  pid=$!
  for i in $(seq 1 60); do curl -s --max-time 2 http://127.0.0.1:18731/health | grep -q ok && break; sleep 2; done
  echo "## $name (image tokens min $mn max $mx)"
  python3 time_one.py checkout.png "$READ" --repeat 2 || rc_all=1
  python3 time_one.py checkout.png "$LOCATE" --max-tokens 48 || rc_all=1
  kill "$pid"; wait "$pid" 2>/dev/null
done
# Truth for LOCATE: the button is at x 184-288, y 263-297 px in the 900x520 image
# = 204-320 / 506-571 on a 0-1000 scale.
exit $rc_all
