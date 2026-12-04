#!/usr/bin/env bash
set -u
failed=0
for ip in 100 101 102 103; do
  echo "Inference worker 10.10.0.$ip"
  curl -fsS --max-time 5 "http://10.10.0.$ip:8080/health" || failed=1
  echo
done
for endpoint in http://10.10.0.104:5001/health http://127.0.0.1:5000/health; do
  echo "$endpoint"
  curl -fsS --max-time 5 "$endpoint" || failed=1
  echo
done
exit "$failed"
