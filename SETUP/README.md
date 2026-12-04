
# Deployment on the supplied cluster

This guide assumes the CHPC cluster already has working SSH, NFS and private networking. Do not reinstall the shared OS or repair system packages without authorization. The source expects the project at `~/campusgpt` on shared `/home`.

| Role | Private address | Service |
|---|---|---|
| mainnode | 10.10.0.1 | localhost:5000 web / NFS |
| compute1–4 | 10.10.0.100–103 | TCP 8080 inference |
| compute5 | 10.10.0.104 | TCP 5001 retrieval |

Private addresses are lab configuration examples; adapt if necessary. No VPN profile or external access address is published.

## 1. Prerequisites

On head and workers, check `uname -m`, `nproc`, `free -h`, and `findmnt /home`. Python 3 with SQLite FTS5, curl, GNU time (benchmarks), and Bash are used. Verify SQLite with `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.execute('CREATE VIRTUAL TABLE t USING fts5(x)')"`. No pip packages are required.

## 2. Inference binaries and weights

On the head, after cloning or copying the repository into `~/campusgpt`, download the official recorded release:

```bash
cd ~/campusgpt
mkdir -p llama-bin/llama-b12969 logs data results
curl -fL --retry 3 https://github.com/ggml-org/llama.cpp/releases/download/b12969/llama-b12969-bin-ubuntu-arm64.tar.gz -o /tmp/llama-b12969.tar.gz
tar -tzf /tmp/llama-b12969.tar.gz | head
```

Inspect archive layout before extraction. Extract so `~/campusgpt/llama-bin/llama-b12969/llama-server` and its shared libraries are directly in that directory. Check `ldd` and `--version` on a worker. If the archive contains a top-level folder, strip it as appropriate. See [model download instructions](../models/README.md).

## 3. Launch workers

On each of compute1–4, run `bash ~/campusgpt/scripts/start_worker.sh`. This uses the local Ethernet IP to determine worker identity. Production parameters: 135M Q4, four threads, 1024 context tokens, batch and microbatch 64, CPU only, one inference slot. Do not run benchmarks on a worker concurrently with its production server.

## 4. Launch retrieval on compute5

```bash
cd ~/campusgpt/rag
python3 index_documents.py
nohup python3 retrieval_server.py > ../logs/compute5-retrieval.log 2>&1 < /dev/null &
```

The RAM index is rebuilt from text; the NFS snapshot is retained in `data/`. The reconstructed sample corpus differs from the original 51-passage corpus; export the original documents before attempting exact replication.

## 5. Launch web interface on head

```bash
cd ~/campusgpt/web
nohup python3 app.py > ../logs/web-server.log 2>&1 < /dev/null &
echo $! > ../logs/web-server.pid
bash ../scripts/cluster_status.sh
```

From your workstation, use your authorized SSH login: `ssh -N -L 5000:127.0.0.1:5000 USER@HEAD_ADDRESS`. Open `http://127.0.0.1:5000/`. Use RAG, baseline or retrieval-only mode. Access is intended for a trusted private network; authentication is not implemented. Do not publish raw web logs, which may contain student queries.
