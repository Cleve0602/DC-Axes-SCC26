#!/usr/bin/env bash
# Run on compute4 after stopping its production inference server.
set -euo pipefail
BASE="$HOME/campusgpt"; BIN="$BASE/llama-bin/llama-b12969"
export LD_LIBRARY_PATH="$BIN${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
mkdir -p "$BASE/logs"
for model in smollm2-135m-q4 smollm2-135m-q8 smollm2-360m-q4; do
  /usr/bin/time -v "$BIN/llama-bench" -m "$BASE/models/$model.gguf" -t 4 -p 128 -n 64 -b 64 -ub 64 -ngl 0 -r 3 2>&1 | tee "$BASE/logs/$model-benchmark.log"
done
for model in smollm2-135m-q4 smollm2-135m-q8; do
  /usr/bin/time -v "$BIN/llama-bench" -m "$BASE/models/$model.gguf" -t 1,2,3,4 -p 128 -n 64 -b 64 -ub 64 -ngl 0 -r 3 2>&1 | tee "$BASE/logs/$model-thread-scaling.log"
done
