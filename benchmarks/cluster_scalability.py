import json
import csv
import time
import statistics
import urllib.request

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

WORKERS = [
    ("compute1", "10.10.0.100"),
    ("compute2", "10.10.0.101"),
    ("compute3", "10.10.0.102"),
    ("compute4", "10.10.0.103")
]

QUESTION = "Explain what DNS is in two sentences."

REPETITIONS = 3

OUTPUT = (
    Path.home()
    / "campusgpt"
    / "results"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

RUN_ID = str(time.time_ns())


def benchmark(worker):

    node, ip = worker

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

    url = (
        f"http://{ip}:8080"
        "/v1/chat/completions"
    )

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
            request, timeout=180
        ) as response:

            data = json.load(response)

        return {
            "node": node,
            "success": True,
            "latency": time.perf_counter() - started,
            "tokens": data["usage"]["completion_tokens"],
            "timings": data.get("timings", {}),
            "answer": data["choices"][0]["message"]["content"]
        }

    except Exception as error:

        return {
            "node": node,
            "success": False,
            "error": str(error)
        }


raw = []
summary = []

for count in range(1, 5):

    print("\n" + "=" * 50)
    print("Testing", count, "inference workers")
    print("=" * 50)

    workers = WORKERS[:count]

    # Warm up each worker before measurement.

    with ThreadPoolExecutor(
        max_workers=count
    ) as pool:

        warmup = list(
            pool.map(benchmark, workers)
        )

    if not all(r["success"] for r in warmup):
        raise RuntimeError("Warmup failed")

    rates = []
    request_rates = []
    latencies = []

    for repeat in range(REPETITIONS):

        started = time.perf_counter()

        with ThreadPoolExecutor(
            max_workers=count
        ) as pool:

            results = list(
                pool.map(benchmark, workers)
            )

        wall = time.perf_counter() - started

        valid = [
            r for r in results if r["success"]
        ]

        tokens = sum(
            r["tokens"] for r in valid
        )

        rate = tokens / wall

        raw.append({
            "nodes": count,
            "repetition": repeat + 1,
            "successful": len(valid),
            "wall_time": wall,
            "generated_tokens": tokens,
            "aggregate_throughput": rate,
            "results": results
        })

        print(
            "Run:", repeat + 1,
            "| Success:", len(valid), "/", count,
            "| Time:", round(wall, 3),
            "| Throughput:", round(rate, 3)
        )

        if len(valid) != count:
            print("Incomplete run excluded")
            continue

        rates.append(rate)

        request_rates.append(
            len(valid) / wall
        )

        latencies.extend(
            r["latency"] for r in valid
        )

    if not rates:
        raise RuntimeError(
            f"No successful runs for {count} workers"
        )

    summary.append({
        "nodes": count,
        "cores": count * 4,
        "valid_runs": len(rates),
        "mean_throughput": statistics.mean(rates),
        "std_throughput": (
            statistics.stdev(rates)
            if len(rates) > 1 else 0
        ),
        "mean_latency": statistics.mean(latencies),
        "requests_per_second":
            statistics.mean(request_rates)
    })


baseline = summary[0]["mean_throughput"]

for row in summary:

    speedup = row["mean_throughput"] / baseline

    row["speedup"] = speedup

    row["efficiency_percent"] = (
        speedup / row["nodes"] * 100
    )


json_path = OUTPUT / f"scalability-{RUN_ID}.json"

json_path.write_text(
    json.dumps({
        "question": QUESTION,
        "repetitions": REPETITIONS,
        "summary": summary,
        "raw": raw
    }, indent=4)
)


csv_path = OUTPUT / f"scalability-{RUN_ID}.csv"

with csv_path.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=list(summary[0].keys())
    )

    writer.writeheader()
    writer.writerows(summary)


print("\n===== FINAL SCALABILITY RESULTS =====")

for row in summary:

    print(
        "Nodes:", row["nodes"],
        "| Throughput:", round(row["mean_throughput"], 3),
        "| Speedup:", round(row["speedup"], 3),
        "| Efficiency:", round(row["efficiency_percent"], 2),
        "%"
    )

print("\nJSON:", json_path)
print("CSV:", csv_path)
