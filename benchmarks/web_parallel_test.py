import json
import time
import urllib.request

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:5000/ask"

QUESTIONS = [
    "What is DHCP?",
    "What is TCP?",
    "What is SSH?",
    "What is DNS?"
]


def test(question):

    payload = {
        "question": question,
        "mode": "rag"
    }

    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    started = time.perf_counter()

    try:

        with urllib.request.urlopen(
            request, timeout=300
        ) as response:

            result = json.load(response)

        if "error" in result:
            raise RuntimeError(result["error"])

        return {
            "question": question,
            "success": True,
            "client_latency_seconds":
                time.perf_counter() - started,
            **result
        }

    except Exception as error:

        return {
            "question": question,
            "success": False,
            "error": str(error)
        }


started = time.perf_counter()

with ThreadPoolExecutor(max_workers=4) as pool:

    results = list(
        pool.map(test, QUESTIONS)
    )

wall_time = time.perf_counter() - started

successful = [
    r for r in results if r["success"]
]

total_tokens = sum(
    r.get("usage", {}).get("completion_tokens", 0)
    for r in successful
)

for result in results:

    print("\nQuestion:", result["question"])

    if not result["success"]:

        print("Error:", result["error"])
        continue

    print("Worker:", result["worker"])
    print("Answer:", result["answer"])
    print("Retrieval:", result["retrieval_ms"], "ms")
    print("Latency:", result["total_seconds"], "s")

summary = {
    "requests": len(QUESTIONS),
    "successful": len(successful),
    "wall_time_seconds": wall_time,
    "generated_tokens": total_tokens,
    "aggregate_throughput": total_tokens / wall_time,
    "requests_per_second": len(successful) / wall_time,
    "results": results
}

print("\n===== CAMPUSGPT BENCHMARK =====")
print("Successful requests:", len(successful))
print("Wall time:", round(wall_time, 3), "s")
print("Generated tokens:", total_tokens)

print(
    "Aggregate throughput:",
    round(total_tokens / wall_time, 3),
    "tokens/s"
)

path = (
    Path.home()
    / "campusgpt"
    / "results"
    / f"web-parallel-{time.time_ns()}.json"
)

path.parent.mkdir(parents=True, exist_ok=True)

path.write_text(
    json.dumps(summary, indent=4)
)

print("Results saved:", path)
