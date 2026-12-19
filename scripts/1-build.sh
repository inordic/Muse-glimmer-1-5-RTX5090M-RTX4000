#!/bin/bash
# Get Basalt at the measured commit, apply our two patches, build it for Muse Glimmer only, make the Python environment.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); . "$HERE/common.sh"
[ -e "$ROOT/app" ] && { echo "$ROOT/app exists already; move it away first"; exit 1; }
mkdir -p "$ROOT/app" "$ROOT/home"
cd "$ROOT/app"
# the pull request has been rebased since, so the commit is fetched by its id and not from a branch
git init -q
git fetch -q --depth 1 "$BASALT_REPO" "$BASALT_COMMIT"
git checkout -q FETCH_HEAD
git apply --check "$HERE"/../patches/*.patch
git apply "$HERE"/../patches/*.patch

export PATH=$CUDA_HOME/bin:$PATH
cmake -S . -B "$ROOT/build" -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DBASALT_MODELS=museglimmer -DBASALT_PYTHON_ENV=OFF -DCMAKE_CUDA_COMPILER="$CUDA_HOME/bin/nvcc"
cmake --build "$ROOT/build" -j "${JOBS:-6}"

python3 -m venv "$ROOT/venv"
"$ROOT/venv/bin/pip" install -q jinja2==3.1.6 markupsafe==3.0.3 regex==2026.11.19 pillow==12.3.0 numpy==2.2.6
install -m 755 "$HERE/serve.sh" "$ROOT/serve.sh"
echo "built: $ROOT/app/bin/basalt"
