#!/bin/bash
# Serve Muse Glimmer 1.5 on Basalt. Settings come from the environment (config/muse-glimmer15.env when run by systemd).
# The API has no login. It listens on this machine only, unless you set HOST to an address of your own network.
ROOT=${ROOT:-/opt/muse-glimmer15}
CUDA_HOME=${CUDA_HOME:-/usr/local/cuda-13.2}
cd "$ROOT/app" || exit 1
export HOME=$ROOT/home PYTHONPATH=$ROOT/app PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 LD_LIBRARY_PATH=$CUDA_HOME/lib64
# Keep LAZY. With two or more requests at once Basalt picks EAGER by itself, and on our machine cuBLAS then failed in about half
# of the starts ("cuBLAS status 13", 14 or 3). See results/2026-12-20.md.
export CUDA_MODULE_LOADING=LAZY

names=()
for n in ${ALLOWED_HOSTS:-}; do names+=(--allowed-host "$n"); done

exec "$ROOT/venv/bin/python" -m serve.server --engine-bin "$ROOT/app/bin/basalt" --model "${PACK:-$ROOT/muse-glimmer15.basalt}" \
  --alias "${MODEL_NAME:-muse-glimmer-1-5}" --host "${HOST:-127.0.0.1}" --port "${PORT:-8080}" \
  --web-host "${PAGE_HOST:-127.0.0.1}" --web-port "${PAGE_PORT:-8088}" "${names[@]}" \
  --kv int8 --max-context "${MAX_CONTEXT:-262144}" --max-running "${MAX_RUNNING:-2}" --vision dynamic --image-remote-only \
  --conversation-cache-mib "${CHAT_CACHE_MIB:-12288}" --conversation-cache-slots 24 \
  --reasoning-effort "${EFFORT:-low}" --fit-max-tokens --health-loading 503 --totals-file none
