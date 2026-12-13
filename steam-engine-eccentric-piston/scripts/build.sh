#!/bin/bash
# Rebuild the Unusual Steam Engine from the generator.
#
#   ./build.sh               every part, the assembly, then the verification sweep
#   ./build.sh piston crank  only those parts, then the assembly and the sweep
#   ./build.sh assembly      only the assembly and the sweep
#
# Each part script in build/ becomes solidcraft/<part>.solidcraft, step/<part>.step
# and (for printed parts) stl/<part>.stl, already lying on its print face.
# Dimensions are in inches (see docs/SOURCE.md); exports are in mm, as with the
# rest of this repo.
set -u
# Your own fits (see the README): the file $FITS names, or else fits.json in the model's folder.
#   FITS=../fits-pla-basic.json ./build.sh
if [ -n "${FITS:-}" ]; then
  [ -f "$FITS" ] || { echo "no fits file $FITS" >&2; exit 1; }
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
    echo "ok    $1"
  else
    echo "FAIL  $1"
    tail -c 600 "logs/$1.txt"
    echo
    exit 1
  fi
}
export -f one
export TOOLS
if [ ${#parts[@]} -gt 0 ]; then
  printf '%s\n' "${parts[@]}" | xargs -P 6 -I{} bash -c 'one {}' || { echo "part build failed" >&2; exit 1; }
fi

echo "assembly"
(cd build && $CLI run assembly.json --save ../../solidcraft/assembly.solidcraft --out ../../step/assembly.step \
    --quiet > logs/assembly.txt 2>&1) || { echo "FAIL  assembly"; tail -c 900 build/logs/assembly.txt; exit 1; }

python3 verify.py "${VERIFY_STEP:-5}" ${VERIFY_FLAGS:---fast} || exit 1
python3 $TOOLS/report.py .. > build/report.txt || { echo "report.py found a part with a split body or a leaky STL:"; grep -- "<--" build/report.txt; exit 1; }
echo "every printed part is one solid and every STL is watertight (build/report.txt)"
python3 $TOOLS/overhangs.py .. > build/overhangs.txt || { echo "overhangs.py found faces that print badly without support (above; build/overhangs.txt has them all). Put one in overhangs_ok.txt only once it has been looked at."; exit 1; }
echo "nothing overhangs that would print badly (build/overhangs.txt)"

# No print projects during iteration: plates.py makes large .3mf files that bloat the repo.
# The plates are made once, at the end, when the design is agreed and committed (see README).
