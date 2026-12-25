#!/bin/bash
# Download the model and the drafter at fixed revisions (about 19 GB) and check every weight file's sha256.
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd)/common.sh"
get() { # repo revision folder
  local D=$ROOT/models/$3; mkdir -p "$D"
  curl -sf -m 60 "https://huggingface.co/api/models/$1/tree/$2?recursive=true" > "$D.tree.json" || { echo "no file list for $1"; exit 1; }
  python3 -I -c "
import json, sys
for e in json.load(open(sys.argv[1])):
    if e['type'] == 'file': print(e['path'], e['size'], (e.get('lfs') or {}).get('oid', '-'))" "$D.tree.json" > "$D.files.txt"
  while read -r f size oid; do
    case "$f" in *.py|*.sh|.gitattributes) continue;; esac
    case "$f" in abliteration_edit*) continue;; esac      # not part of the model's weights, and the converter stops on it
    mkdir -p "$(dirname "$D/$f")"
    [ "$(stat -c %s "$D/$f" 2>/dev/null)" = "$size" ] ||
      for try in 1 2 3 4 5; do curl -sfL -C - --retry 3 -o "$D/$f" "https://huggingface.co/$1/resolve/$2/$f" && break; sleep 5; done
    [ "$(stat -c %s "$D/$f")" = "$size" ] || { echo "wrong size: $f"; exit 2; }
    [ "$oid" = "-" ] || [ "$(sha256sum "$D/$f" | cut -d' ' -f1)" = "$oid" ] || { echo "wrong sha256: $f"; exit 2; }
    echo "ok $f"
  done < "$D.files.txt"
}
get "$DRAFTER_REPO" "$DRAFTER_REV" drafter
get "$MODEL_REPO" "$MODEL_REV" checkpoint
