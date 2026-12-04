#!/bin/bash

set -e

BASE="$HOME/campusgpt"
BIN="$BASE/llama-bin/llama-b12969"
MODEL="$BASE/models/smollm2-135m-q4.gguf"

export LD_LIBRARY_PATH="$BIN${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

IP=$(ip -4 -o addr show dev eth0 |
     awk '{print $4}' |
     cut -d/ -f1 |
     head -n 1)

case "$IP" in
    10.10.0.100) NODE="compute1" ;;
    10.10.0.101) NODE="compute2" ;;
    10.10.0.102) NODE="compute3" ;;
    10.10.0.103) NODE="compute4" ;;
    *)
        echo "Invalid inference worker IP: $IP"
        exit 1
        ;;
esac

echo "================================="
echo "CampusGPT Inference Worker"
echo "================================="
echo "Reported hostname: $(hostname)"
echo "Assigned worker: $NODE"
echo "IP address: $IP"

if [ ! -x "$BIN/llama-server" ]; then
    echo "ERROR: llama-server missing"
    exit 1
fi

if [ ! -f "$MODEL" ]; then
    echo "ERROR: Model missing"
    exit 1
fi

if curl -fsS --max-time 3 \
    "http://$IP:8080/health" > /dev/null 2>&1; then

    echo "$NODE: Server already responding"
    exit 0
fi

if ss -ltn | grep -q ':8080 '; then
    echo "ERROR: Port 8080 already occupied"
    exit 1
fi

mkdir -p "$BASE/logs"

nohup "$BIN/llama-server" \
    -m "$MODEL" \
    --host "$IP" \
    --port 8080 \
    -t 4 \
    -c 1024 \
    -b 64 \
    -ub 64 \
    -ngl 0 \
    --parallel 1 \
    > "$BASE/logs/$NODE-server.log" \
    2>&1 < /dev/null &

PID=$!

echo "$PID" > "$BASE/logs/$NODE-server.pid"

echo "Starting server..."
echo "PID: $PID"

for attempt in $(seq 1 30); do

    if ! kill -0 "$PID" 2>/dev/null; then

        echo "ERROR: Server process terminated"

        tail -n 20 "$BASE/logs/$NODE-server.log"

        exit 1
    fi

    if curl -fsS --max-time 2 \
        "http://$IP:8080/health" \
        > /dev/null 2>&1; then

        echo "$NODE inference server ready"
        echo "Address: http://$IP:8080"

        exit 0
    fi

    sleep 1
done

echo "ERROR: Server readiness check timed out"
exit 1
