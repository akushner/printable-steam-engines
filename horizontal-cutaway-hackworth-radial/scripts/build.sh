#!/bin/bash
set -u
if [ -n "${FITS:-}" ]; then
  [ -f "$FITS" ] || { echo "no fits file $FITS"; exit 1; }
  export FITS="$(cd "$(dirname "$FITS")" && pwd)/$(basename "$FITS")"
fi
cd "$(dirname "$0")"
if [ -z "${FITS:-}" ] && [ -f ../fits.json ]; then export FITS="$(cd .. && pwd)/fits.json"; fi
export CLI=${SOLIDCRAFT_CLI:-solidcraft-cli}
TOOLS=../../scripts

python3 generate.py || exit 1
mkdir -p build/logs ../solidcraft ../step ../stl

if [ "${1:-}" = "assembly" ]; then
  parts=()
elif [ $# -gt 0 ]; then
  parts=("$@")
else
  parts=($(cut -f1 build/parts.txt))
fi

one() {
  cd build || exit 1
  if $CLI run "$1.json" --save "../../solidcraft/$1.solidcraft" --out "../../step/$1.step" --quiet \
      > "logs/$1.txt" 2>&1; then
    case $1 in
      flywheel_tyre|pto_pulley) python3 ../$TOOLS/stl_rotate.py "../../stl/$1.stl" 1 ;;
    esac
    echo "ok    $1"
  else
    echo "FAIL  $1"
    tail -c 800 "logs/$1.txt"
    echo
    exit 1
  fi
}
export -f one
export TOOLS
if [ ${#parts[@]} -gt 0 ]; then
  printf '%s\n' "${parts[@]}" | xargs -P 6 -I{} bash -c 'one {}' || { echo "part build failed"; exit 1; }
fi

echo "assembly"
(cd build && $CLI run assembly.json --save ../../solidcraft/assembly.solidcraft --out ../../step/assembly.step \
    --quiet > logs/assembly.txt 2>&1) || { echo "FAIL  assembly"; tail -c 1000 build/logs/assembly.txt; exit 1; }

python3 verify.py "${VERIFY_STEP:-45}" || exit 1
python3 $TOOLS/report.py .. > build/report.txt || { echo "report.py found issues:"; grep -- "<--" build/report.txt; exit 1; }
echo "every printed part is one solid and every STL is watertight (build/report.txt)"
python3 $TOOLS/overhangs.py .. > build/overhangs.txt || { echo "overhangs.py flagged faces (build/overhangs.txt):"; cat build/overhangs.txt; exit 1; }
echo "100% support-free! zero flagged overhangs (build/overhangs.txt)"
