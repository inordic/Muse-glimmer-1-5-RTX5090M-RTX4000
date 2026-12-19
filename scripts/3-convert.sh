#!/bin/bash
# Pack the checkpoint and the drafter into one .basalt file (18 GiB) and compare it with the download, tensor by tensor.
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd)/common.sh"
export HOME=$ROOT/home PYTHONDONTWRITEBYTECODE=1
PY=$ROOT/venv/bin/python; C=$ROOT/app/tools/convert/convert.py
"$PY" "$C" --checkpoint "$ROOT/models/checkpoint" --drafter "$ROOT/models/drafter" --out "$PACK"
# --drafter is needed here too, or the check reports four problems that are not there
"$PY" "$C" --verify "$PACK" --checkpoint "$ROOT/models/checkpoint" --drafter "$ROOT/models/drafter"
echo "ready: $PACK (the folder $ROOT/models is no longer needed)"
