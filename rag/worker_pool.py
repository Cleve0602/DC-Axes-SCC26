import json
import queue
import urllib.request

WORKERS = [
    ("compute1", "10.10.0.100"),
    ("compute2", "10.10.0.101"),
    ("compute3", "10.10.0.102"),
    ("compute4", "10.10.0.103")
]

available = queue.Queue()

for worker in WORKERS:
    available.put(worker)


def worker_healthy(ip):

    try:
        url = f"http://{ip}:8080/health"

        with urllib.request.urlopen(
            url, timeout=3
        ) as response:

            data = json.load(response)

        return data.get("status") == "ok"

    except Exception:
        return False


def generate(payload):

    errors = []
    reserved = []

    try:

        for attempt in range(len(WORKERS)):

            try:

                worker = available.get(timeout=30)

            except queue.Empty:

                raise RuntimeError(
                    "No inference workers available"
                )

            reserved.append(worker)

            node, ip = worker

            if not worker_healthy(ip):

                errors.append(
                    f"{node}: unavailable"
                )

                continue

            url = (
                f"http://{ip}:8080"
                "/v1/chat/completions"
            )

            request = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json"
                },
                method="POST"
            )

            try:

                print(
                    f"Dispatching request to {node}",
                    flush=True
                )

                with urllib.request.urlopen(
                    request, timeout=120
                ) as response:

                    result = json.load(response)

                if not result.get("choices"):
                    raise RuntimeError(
                        "Invalid inference response"
                    )

                return result, node

            except Exception as error:

                errors.append(
                    f"{node}: {error}"
                )

        raise RuntimeError(
            "Inference failed: " + "; ".join(errors)
        )

    finally:

        for worker in reserved:
            available.put(worker)
