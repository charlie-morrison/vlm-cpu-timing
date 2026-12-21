#!/usr/bin/env bash
# Download llama.cpp b13542 (CPU x64) and the VisionPsy2-850M GGUFs; refuse anything whose sha256 differs.
set -euo pipefail
mkdir -p dl && cd dl
get() {  # url file sha256
  curl -fsSL --retry 5 --retry-delay 5 -o "$2" "$1"
  echo "$3  $2" | sha256sum -c -
}
get https://github.com/ggml-org/llama.cpp/releases/download/b13542/llama-b13542-bin-ubuntu-x64.tar.gz \
    llama.tar.gz 6d3d812a772d3f6ab0af3111d8229fb685e7cb1d8f91d2fb0b16cd3732f0f926
HF=https://huggingface.co/qvac/VisionPsy2-850M-GGUF/resolve/main
get $HF/VisionPsy2-850M-q4_k_m-imat.gguf lm.gguf 099b4eb34a15721bcc30f0213b8e46de86b2a7a4408b9d3c27cb1770233b4c46
get $HF/mmproj-VisionPsy2-850M-q8.gguf mmproj.gguf fb80f1cd24bc14b359cc19e5507bcd27b002b52bf82efe9e2810fed435cbc5d8
tar -xzf llama.tar.gz
ls -d llama-b13542
