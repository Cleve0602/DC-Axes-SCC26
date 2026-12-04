# CampusGPT — Running modern technology on old hardware

**Team DC Axes | CHPC Student Cluster Competition Nationals 2026**

Amaan Jappie · JP Kalenda Tambuy Kitambala · Cleo Omar · Cleve Williams

CampusGPT is an offline educational AI assistant designed to evaluate language-model inference on resource-constrained edge hardware. Six Raspberry Pi 3 Model B devices host local inference, retrieval and a web interface. The system distributes independent student requests rather than splitting one model across multiple nodes.

## Research objectives

Evaluate deployment feasibility on legacy hardware, quantify the effects of model size, quantization and CPU threading, measure multi-node throughput scaling, and assess whether retrieval-augmented generation (RAG) improves educational answer quality without retraining.

## System architecture

```mermaid
flowchart TD
  U[Student browser] <-->|SSH tunnel / HTTP| H[Head node: web app and worker queue]
  H <-->|retrieve passages| R[Compute5: SQLite FTS5]
  H <-->|independent requests| W1[Compute1: llama-server]
  H <--> W2[Compute2: llama-server]
  H <--> W3[Compute3: llama-server]
  H <--> W4[Compute4: llama-server]
  N[(Shared NFS home)] --- H
  N --- R
  N --- W1
  N --- W2
  N --- W3
  N --- W4
```

Six Cortex-A53 quad-core boards (1.2 GHz maximum), 24 total CPU cores; 16 inference cores; workers have 906 MiB usable RAM and no swap. Head: Ubuntu 26.10; workers: Ubuntu 25.10; AArch64. The supplied physical cluster was configured and verified remotely. NFS shares project files, not RAM. Private HTTP services must not be exposed to the public internet.

## Implementation and methodology

1. Verify hardware, private Ethernet networking and NFS.
2. Deploy precompiled ARM64 llama.cpp build 12969 (commit `74e7f4465`) to avoid existing Ubuntu package dependency failures.
3. Run four independent inference servers; route requests through a Python worker queue and four-slot semaphore.
4. Index networking/Linux notes using SQLite FTS5 (BM25-ranked keyword retrieval); pass up to two passages to the model.
5. Benchmark three model configurations, 1–4 CPU threads and 1–4 workers. Use three repetitions for synthetic and scaling tests.
6. Compare baseline and RAG answers to five educational questions per model (30 responses total), with manual scores of 0, 1 or 2.
7. Retain 135M Q4 with RAG; verify all six service endpoints.

## Results

### Model performance (single Pi, four threads)

| Model | Prompt tokens/s | Generation tokens/s | Peak RSS (MiB) | Process CPU |
|---|---:|---:|---:|---:|
| 135M Q4 | 15.07 | 8.48 | 169.42 | 371% |
| 135M Q8 | 36.48 | 7.84 | 313.18 | 272% |
| 360M Q4 | 5.42 | 3.45 | 355.21 | 327% |

CPU percentages are process averages (400% corresponds to four fully utilized cores). RSS is process memory, not total system RAM. Q8 prompt processing was 2.42× faster than Q4 but consumed more memory; its best tested generation rate was at three threads. No measured run reported swapping.

### Direct inference scalability

| Workers | Throughput (tokens/s) | Speedup | Efficiency |
|---:|---:|---:|---:|
| 1 | 5.862 | 1.000× | 100.00% |
| 2 | 11.676 | 1.992× | 99.59% |
| 3 | 15.963 | 2.723× | 90.77% |
| 4 | 21.141 | 3.606× | 90.16% |

All 30 measured scaling requests succeeded. This is aggregate request throughput, not acceleration of a single answer. The separate concurrent web/RAG test completed 4/4 requests, generated 208 tokens in 16.102 seconds (12.918 tokens/s), and had mean retrieval latency of 2.873 ms. Final health checks confirmed all six endpoints were online.

### Answer quality

| Model | Baseline rubric score | RAG rubric score | Mean RAG latency |
|---|---:|---:|---:|
| 135M Q4 | 50% | 80% | 14.79 s |
| 135M Q8 | 40% | 70% | 12.85 s |
| 360M Q4 | 60% | 80% | 44.03 s |

![Final model comparison](graphs/CampusGPT_Final_RAG_Configuration_Comparison.png)

Mean score improved from 50.0% to 76.7%. Scores are preliminary manual marks divided by maximum marks, not the fraction of wholly correct answers. The chosen 135M Q4 model balances quality, memory and latency. RAG added knowledge through document indexing, not model-weight training.

## Reproduction

See [deployment instructions](docs/SETUP.md), [model downloads](models/README.md), and [benchmark instructions](docs/BENCHMARKS.md). Recorded measurements are available in [results](results/README.md). Source files are partly recovered and partly reconstructed; see [provenance](docs/PROVENANCE.md) before treating this package as an exact copy of the tested implementation.

## Limitations and recommendations

The test set is small, scoring is subjective and factual mistakes remain. Physical assembly was supplied by CHPC. Electrical power was not measured, and hardware profiling and continuous model training were not performed. Future work includes a larger independent question set, improved retrieval, authentication, service supervision and physical energy measurement.

## References

- S. Mathekga, *Inference Performance Evaluation for LLMs on Edge Devices*, CHPC project brief.
- [Edge inference benchmarking study, arXiv:2508.11269](https://arxiv.org/abs/2508.11269).
- [llama.cpp](https://github.com/ggml-org/llama.cpp).
- [SmolLM2-135M GGUF](https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF) and [SmolLM2-360M GGUF](https://huggingface.co/bartowski/SmolLM2-360M-Instruct-GGUF).

The team already has the technical report and A0 poster; add their final approved versions to `docs/` before submission. No license for team-authored material has been assumed; confirm with the team before selecting one.
