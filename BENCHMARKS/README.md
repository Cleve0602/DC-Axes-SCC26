# Experiments

Run the original or exported source files from `~/campusgpt`. All measurements in `results/` are historical experimental results, not measurements made by this packaging process.

## Single-node model and thread tests

On compute4, verify the production server PID, stop that process only, and confirm port 8080 is free. Run `bash ~/campusgpt/scripts/benchmark_models.sh`. Restore it using `bash ~/campusgpt/scripts/start_worker.sh`. The benchmark uses 128 prompt tokens, 64 generated tokens, batch/microbatch 64, CPU-only execution and three repetitions. Record temperatures and conditions when repeating. GNU time records peak RSS and CPU usage.

## Multi-node and web experiments

On mainnode, verify all endpoints using `bash ~/campusgpt/scripts/cluster_status.sh`. From `~/campusgpt/benchmarks`, execute `python3 parallel_test.py`, `python3 cluster_scalability.py`, and `python3 web_parallel_test.py` separately. The scalability test uses one independent DNS request per worker, fixed seed and settings, warm-up, and three measured repetitions per worker count. Throughput = total generated tokens / batch wall time; speedup = throughput(N)/throughput(1); efficiency = speedup/N × 100%.

## Quality comparison

On compute4 with its production inference stopped and compute5 online, run `python3 ~/campusgpt/benchmarks/accuracy_test.py`. It starts each model sequentially on localhost:8081. The recovered measurements were scored on five questions (DNS, DHCP, TCP, SSH, Ethernet) in baseline and RAG modes: 0 incorrect, 1 partial/erroneous, 2 correct. Score = marks / 10 × 100 per configuration. Manual scoring and the limited dataset constrain conclusions. Restore compute4 after testing. The reconstructed driver is not byte-identical to the original; use the live export for exact replication.

