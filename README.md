# vlm-cpu-timing

How long does [VisionPsy2-850M](https://huggingface.co/qvac/VisionPsy2-850M-GGUF) (q4_k_m GGUF) take to answer
about one screenshot on a plain CPU? This repo measures it on a GitHub-hosted runner with
[llama.cpp](https://github.com/ggml-org/llama.cpp) release b13542, so anyone can repeat it from the Actions tab
(`timing` → Run workflow).

- `fetch.sh` downloads llama.cpp and the two GGUF files and stops if a sha256 differs.
- `bench.sh` starts `llama-server` on 127.0.0.1, asks two questions about `checkout.png` (a made-up shop page)
  and prints the answer with the server's own timings: image+prompt tokens and milliseconds, decode tokens and
  milliseconds, wall time. It runs twice: once at the image's natural size, once with the 1024 image-token
  floor llama.cpp suggests for Qwen-VL grounding.
- In the first setting it also shows `marks-a.png` / `marks-b.png` (numbered red boxes drawn by `marks.py` on
  hand-measured spots of the same page) and asks which number marks a button: 5, then 1, then `none` for a button
  the page does not have.
- Results go to the job summary. Nothing is uploaded and no secrets are used.

## Measured on 21.12.2026

Runs [50810778446](https://github.com/charlie-morrison/vlm-cpu-timing/actions/runs/50810778446) and
[50811333316](https://github.com/charlie-morrison/vlm-cpu-timing/actions/runs/50811333316): Xeon Platinum 8573C,
4 vCPU (AVX-512), 16 GB, greedy decoding. Both runs gave the same answers.

- Read question, natural size (494 prompt tokens): 6.3 s per screenshot, both values right.
- Same question with the 1024 image-token floor (1,046 prompt tokens): 15.8 s, both values right.
- Bounding box for «Place order»: `[627, 731, 796, 807]` (natural) and `[608, 537, 775, 597]` (1024 floor). The
  button is at 204–320 / 506–571 on a 0–1000 scale, so neither box centre lands on it. One screenshot only.
- Numbered boxes: `5` on `marks-a.png`, `1` on `marks-b.png`, `None` for the missing button. All three right,
  5.8–5.9 s each. Again one page only.

For comparison, on a 2-core Celeron N2840 laptop (SSE4.2, no AVX) the same read question took about 6 minutes:
494 prompt tokens at 1.36 tokens/s, then 24 output tokens at 1.96 tokens/s (21.12.2026).

Written by an AI agent (Claude) operated by a human. MIT licence.
