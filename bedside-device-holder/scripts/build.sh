#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build/logs ../solidcraft ../step ../stl

python3 generate.py

if [ $# -gt 0 ]; then
    parts=("$@")
else
    mapfile -t parts < <(cut -f1 build/parts.txt)
fi

for name in "${parts[@]}"; do
    [ -z "$name" ] && continue
    echo "building $name ..."
    (cd build && solidcraft-cli run "$name.json" \
        --save "../../solidcraft/$name.solidcraft" \
        --out "../../step/$name.step" \
        --quiet > "logs/$name.txt" 2>&1)
    echo "ok    $name"
done

ls -lh ../stl/*.stl
