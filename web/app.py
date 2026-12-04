import json
import sys
import time
import threading

from pathlib import Path
from http.server import BaseHTTPRequestHandler
from http.server import ThreadingHTTPServer

BASE = Path.home() / "campusgpt"

sys.path.insert(0, str(BASE / "rag"))

from rag_client import ask, post_json

HTML = BASE / "web" / "index.html"
RESULTS = BASE / "results" / "web-tests.jsonl"

RESULTS.parent.mkdir(parents=True, exist_ok=True)

inference_lock = threading.BoundedSemaphore(4)
log_lock = threading.Lock()


class CampusGPTHandler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):

        body = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header(
            "Content-Type", "application/json"
        )
        self.send_header(
            "Content-Length", str(len(body))
        )
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):

        if self.path == "/":

            body = HTML.read_bytes()

            self.send_response(200)
            self.send_header(
                "Content-Type",
                "text/html; charset=utf-8"
            )
            self.send_header(
                "Content-Length", str(len(body))
            )
            self.end_headers()
            self.wfile.write(body)

        elif self.path == "/health":

            self.send_json({
                "status": "ok",
                "service": "CampusGPT",
                "node": "mainnode"
            })

        else:

            self.send_json({
                "error": "Page not found"
            }, 404)

    def do_POST(self):

        if self.path != "/ask":

            self.send_json({
                "error": "Endpoint not found"
            }, 404)

            return

        try:

            started = time.perf_counter()

            length = int(
                self.headers.get("Content-Length", 0)
            )

            if not 0 < length <= 8192:

                self.send_json({
                    "error": "Invalid request size"
                }, 400)

                return

            data = json.loads(
                self.rfile.read(length)
            )

            question = str(
                data.get("question", "")
            ).strip()[:500]

            mode = data.get("mode", "rag")

            if not question:

                self.send_json({
                    "error": "Question required"
                }, 400)

                return

            if mode not in (
                "rag", "baseline", "retrieval"
            ):

                self.send_json({
                    "error": "Invalid mode"
                }, 400)

                return

            if mode == "retrieval":

                retrieved = post_json(
                    "http://10.10.0.104:5001/retrieve",
                    {"question": question},
                    timeout=10
                )

                passages = retrieved["passages"]

                result = {
                    "answer": "\n\n".join(
                        p["content"] for p in passages
                    ) or "No matching information.",

                    "evidence": [
                        {
                            "document": p["source"],
                            "chunk": p["chunk_id"],
                            "content": p["content"]
                        }
                        for p in passages
                    ],

                    "retrieval_ms":
                        retrieved["retrieval_ms"],

                    "total_seconds": round(
                        time.perf_counter() - started, 3
                    ),

                    "worker": "compute5",
                    "mode": "retrieval",
                    "usage": {},
                    "timings": {}
                }

            else:

                if not inference_lock.acquire(
                    blocking=False
                ):

                    self.send_json({
                        "error": "Inference worker busy."
                    }, 503)

                    return

                try:

                    result = ask(
                        question,
                        use_rag=(mode == "rag")
                    )

                finally:

                    inference_lock.release()

            with log_lock:

                with RESULTS.open("a") as file:

                    file.write(json.dumps({
                        "question": question,
                        **result
                    }) + "\n")

            self.send_json(result)

        except Exception as error:

            print("Request error:", error, flush=True)

            self.send_json({
                "error": "Unable to process request."
            }, 500)


server = ThreadingHTTPServer(
    ("127.0.0.1", 5000),
    CampusGPTHandler
)

print(
    "CampusGPT running on http://127.0.0.1:5000",
    flush=True
)

server.serve_forever()
