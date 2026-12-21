"""Time one VisionPsy2 answer from a llama-server on 127.0.0.1.

    python3 time_one.py IMAGE "PROMPT" [--port 18731] [--max-tokens 64] [--repeat N]
Prints the answer plus the server's own timings (image+prompt prefill ms, decode ms, tokens) and wall time.
Exit 3 = server not reachable, 4 = empty answer (an answer we did not get is not a zero).
"""
import argparse
import base64
import json
import mimetypes
import sys
import time
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("image")
ap.add_argument("prompt")
ap.add_argument("--port", type=int, default=18731)
ap.add_argument("--max-tokens", type=int, default=64)
ap.add_argument("--repeat", type=int, default=1)
a = ap.parse_args()

mime = mimetypes.guess_type(a.image)[0] or "image/png"
b64 = base64.b64encode(open(a.image, "rb").read()).decode()
body = {
    "messages": [{"role": "user", "content": [
        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
        {"type": "text", "text": a.prompt}]}],
    "temperature": 0, "max_tokens": a.max_tokens, "cache_prompt": False,
}
url = f"http://127.0.0.1:{a.port}/v1/chat/completions"
for i in range(a.repeat):
    t0 = time.time()
    try:
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        r = json.load(urllib.request.urlopen(req, timeout=900))
    except Exception as e:  # noqa: BLE001
        print("server not reachable:", e); sys.exit(3)
    wall = time.time() - t0
    msg = r["choices"][0]["message"]
    ans = (msg.get("content") or "").strip()
    t = r.get("timings") or {}
    print(json.dumps({"run": i + 1, "answer": ans, "wall_s": round(wall, 1),
                      "prompt_n": t.get("prompt_n"), "prompt_ms": round(t.get("prompt_ms", 0)),
                      "predicted_n": t.get("predicted_n"), "predicted_ms": round(t.get("predicted_ms", 0)),
                      "tok_per_s": round(t.get("predicted_per_second", 0), 2)}, ensure_ascii=False))
    if not ans:
        print("EMPTY ANSWER (reasoning_content:", (msg.get("reasoning_content") or "")[:200], ")"); sys.exit(4)
