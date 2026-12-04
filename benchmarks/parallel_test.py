import json
import time
import urllib.request

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

WORKERS = {
    "compute1": "10.10.0.100",
    "compute2": "10.10.0.101",
    "compute3": "10.10.0.102",
    "compute4": "10.10.0.103"
}

QUESTION = "Explain what DNS is in two sentences."

RESULTS = (
    Path.home()
    / "campusgpt"
    / "results"
)

RESULTS.mkdir(parents=True, exist_ok=True)


def benchmark(worker):

    node, ip = worker

    url = (
        f"http://{ip}:8080"
        "/v1/chat/completions"
    )

    payload = {
        "messages": [
            {
                "role": "user",
                "content": QUESTION
            }
        ],
        "max_tokens": 64,
        "temperature": 0.1,
        "seed": 42,
        "stream": False,
        "cache_prompt": False
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json"
        }
    )

    started = time.perf_counter()

    try:

        with urllib.request.urlopen(
            request,
            timeout=120
        ) as response:

            data = json.load(response)

        elapsed = time.perf_counter() - started

        return {
            "node": node,
            "ip": ip,
            "success": True,
            "latency_seconds": elapsed,
            "answer": data["choices"][0]
                          ["message"]["content"],
            "finish_reason": data["choices"][0]
                                 .get("finish_reason"),
            "usage": data.get("usage", {}),
            "timings": data.get("timings", {})
        }

    except Exception as error:

        return {
            "node": node,
            "ip": ip,
            "success": False,
            "error": str(error)
        }


started = time.perf_counter()

with ThreadPoolExecutor(max_workers=4) as executor:

    results = list(
        executor.map(
            benchmark,
            WORKERS.items()
        )
    )

wall_time = time.perf_counter() - started

total_tokens = 0
successful = 0

for result in results:

    print("\n" + "=" * 45)
    print("Worker:", result["node"])

    if not result["success"]:

        print("ERROR:", result["error"])
        continue

    successful += 1

    tokens = result["usage"].get(
        "completion_tokens", 0
    )

    total_tokens += tokens

    print(
        "Latency:",
        round(result["latency_seconds"], 3),
        "seconds"
    )

    print("Generated tokens:", tokens)

    print(
        "Generation speed:",
        round(
            result["timings"].get(
                "predicted_per_second", 0
            ), 3
        ),
        "tokens/s"
    )

    print("Answer:", result["answer"])

throughput = total_tokens / wall_time

summary = {
    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    "workers": len(WORKERS),
    "successful_requests": successful,
    "question": QUESTION,
    "wall_time_seconds": wall_time,
    "total_generated_tokens": total_tokens,
    "aggregate_throughput": throughput,
    "requests_per_second": successful / wall_time,
    "results": results
}

print("\n" + "=" * 45)
print("CLUSTER BENCHMARK SUMMARY")
print("=" * 45)

print("Workers:", len(WORKERS))
print("Successful requests:", successful)
print("Wall time:", round(wall_time, 3), "seconds")
print("Total generated tokens:", total_tokens)

print(
    "Aggregate throughput:",
    round(throughput, 3),
    "tokens/s"
)

print(
    "Requests per second:",
    round(successful / wall_time, 3)
)

filename = (
    RESULTS
    / f"parallel-4nodes-{time.time_ns()}.json"
)

filename.write_text(
    json.dumps(summary, indent=4)
)

print("Results saved:", filename)
