#!/bin/bash
# Work on one module: write its parts, build them, measure them, check their overhangs and take pictures.
#
#   ./dev.sh crank                 every part of crank.py
#   ./dev.sh crank crank_hub       only that part
#
# The pictures go to build/shots/<part>_<view>.png. Nothing here touches the other modules' files.
set -u
cd "$(dirname "$0")"
CLI=${SOLIDCRAFT_CLI:-solidcraft-cli}
mod=$1; shift
python3 generate.py "$mod" || exit 1
mkdir -p build/logs build/shots ../solidcraft ../step ../stl
if [ $# -gt 0 ]; then parts=("$@"); else parts=($(cut -f1 "build/parts_$mod.txt")); fi
fail=0
for p in "${parts[@]}"; do
  if (cd build && $CLI run "$p.json" --save "../../solidcraft/$p.solidcraft" --out "../../step/$p.step" --quiet > "logs/$p.txt" 2>&1); then
    python3 - "$p" <<'PY'
import json, subprocess, sys, os
p = sys.argv[1]
cli = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
out = subprocess.run([cli, "eval", "--in", "../solidcraft/%s.solidcraft" % p], capture_output=True, text=True).stdout
bodies = json.loads(out).get("bodies", [])
for b in bodies:
    bb = b.get("bbox") or b.get("bounding_box") or {}
    lo, hi = bb.get("min"), bb.get("max")
    size = "  box %s .. %s" % (["%.2f" % v for v in lo], ["%.2f" % v for v in hi]) if lo else ""
    print("ok    %-18s %-30s %9.1f mm3%s" % (p, b.get("name", "?"), b.get("volume", b.get("volume_mm3", 0.0)), size))
if not bodies:
    print("ok    %-18s (no bodies?)" % p)
PY
  else
    echo "FAIL  $p"; tail -c 700 "build/logs/$p.txt"; echo; fail=1
  fi
done
[ $fail = 0 ] || exit 1
printed=()
for p in "${parts[@]}"; do
  if grep -q "^$p	.*	print	" "build/parts_$mod.txt"; then printed+=("$p"); fi
done
if [ ${#printed[@]} -gt 0 ]; then
  PARTS_FILE="parts_$mod.txt" python3 ../../scripts/overhangs.py .. "${printed[@]}" || echo "(overhangs marked <-- above need a look)"
fi
if [ "${SHOTS:-1}" = 1 ]; then
  for p in "${parts[@]}"; do
    python3 shots.py "../solidcraft/$p.solidcraft" "build/shots/$p" > /dev/null 2>&1 || echo "no pictures of $p"
  done
  echo "pictures in build/shots/"
fi
