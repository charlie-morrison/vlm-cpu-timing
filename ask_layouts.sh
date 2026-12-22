#!/usr/bin/env bash
# VisionPsy2-850M on the five numbered layouts: name the box of the «Place order» button, list all of them, or none.
set -uo pipefail
L=dl/llama-b13542
ONE='Red numbered boxes mark parts of this page. Which number marks the "Place order" button? Answer with the number only. If no box marks it, answer none.'
ALL='Red numbered boxes mark parts of this page. List every number that marks a button labelled "Place order". Answer with the numbers separated by commas, or none.'
LD_LIBRARY_PATH=$L $L/llama-server -m dl/lm.gguf --mmproj dl/mmproj.gguf -c 8192 -ngl 0 -t "$(nproc)" --jinja \
  --no-warmup --image-min-tokens 64 --image-max-tokens 1024 \
  --chat-template-kwargs '{"enable_thinking":false}' --host 127.0.0.1 --port 18731 > srv.log 2>&1 &
pid=$!
for _ in $(seq 1 60); do curl -s --max-time 2 http://127.0.0.1:18731/health | grep -q ok && break; sleep 2; done
rc=0
LABEL='What text is written on the button inside the red box number NUM? Answer with the text only.'
for n in original mirrored rearranged missing twins; do
  want=$(python3 -c "import json;print(json.load(open('layouts/truth.json'))['$n']['place_order'] or 'none')")
  echo "## $n: right answer $want"
  python3 time_one.py "layouts/$n-marks.png" "$ONE" --max-tokens 12 || rc=1
  python3 time_one.py "layouts/$n-marks.png" "$ALL" --max-tokens 16 || rc=1
  # the check after a pick: read the label back and compare it with the target
  for num in $(python3 -c "import json;b=json.load(open('layouts/truth.json'))['$n']['boxes'];print(*[i for i,x in enumerate(b,1) if x[0] in ('Place order','Save draft','Back to cart')])"); do
    echo "label of $num: $(python3 -c "import json;print(json.load(open('layouts/truth.json'))['$n']['boxes'][$num-1][0])")"
    python3 time_one.py "layouts/$n-marks.png" "${LABEL/NUM/$num}" --max-tokens 12 || rc=1
  done
done
kill "$pid"; wait "$pid" 2>/dev/null
exit $rc
