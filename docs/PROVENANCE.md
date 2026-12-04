# Source provenance and reproducibility

This is a GitHub-ready recovery package assembled from Team DC Axes' terminal transcripts and historical results, not a direct checkout from the live Raspberry Pi cluster.

**Recovered from complete terminal heredocs:** `web/app.py` (with the later verified four-slot semaphore patch applied), `web/index.html`, `rag/worker_pool.py`, `scripts/start_worker.sh`, `benchmarks/parallel_test.py`, `benchmarks/web_parallel_test.py`, `benchmarks/cluster_scalability.py`. The Linux notes were recovered from numbered terminal output.

**Reconstructed:** `rag/index_documents.py`, `rag/retrieve.py`, `rag/retrieval_server.py`, `rag/rag_client.py`, `benchmarks/accuracy_test.py`, and `documents/networking.txt`. These implement the documented architecture and settings but exact prompts, corpus and API implementation may differ. The supplied original benchmark logs are the authority for historical measurements; do not claim reconstructed code generated them. The source edited via `vi` was not present in full in the transcripts.

**New convenience files:** deployment and benchmark guides, README, health-check and export scripts, model benchmark runner, model checksum manifest, curated CSVs and Git ignore rules. The original Phase 13 was a health check, not another performance test.

For publication, prefer exact original source and educational documents: run `scripts/export_live_project.sh` on mainnode (copy the script there first), download the archive via authorized SSH, inspect it, and replace reconstructed files with their live equivalents. Review educational content rights and secret exposure before public upload. Do not include raw terminal logs, private credentials, user prompts, binary weights or system configuration. Results CSVs preserve the recorded measurements and manual scores, and are not synthetic data.
