#!/bin/bash
# Rebuild the engine from the generator.
#
#   ./build.sh               every part, the assembly, then the verification sweep
#   ./build.sh frame link    only those parts, then the assembly and the sweep
#   ./build.sh assembly      only the assembly and the sweep
#
# Each part script in build/ becomes solidcraft/<part>.solidcraft, step/<part>.step
# and (for printed parts) stl/<part>.stl, already lying on its print face.
set -u
# Your own fits (see the README): the file $FITS names, or else fits.json in the model's folder.
#   FITS=../fits-pla-basic.json ./build.sh
if [ -n "${FITS:-}" ]; then
  [ -f "$FITS" ] || { echo "no fits file $FITS"; exit 1; }
  export FITS="$(cd "$(dirname "$FITS")" && pwd)/$(basename "$FITS")"
fi
cd "$(dirname "$0")"
if [ -z "${FITS:-}" ] && [ -f ../fits.json ]; then export FITS="$(cd .. && pwd)/fits.json"; fi
export CLI=${SOLIDCRAFT_CLI:-solidcraft-cli}
TOOLS=../../scripts

# What weights the flywheel: a strip of stick-on wheel weights (the default), or M6 nuts.
#   ./build.sh --nuts                    M6 hex nuts
#   ./build.sh --weights 10.55x13.24x4.5 a strip's segments: round the rim x across it x thick on the tape, mm
#   ./build.sh --pitch 10.67             a strip's length divided by its number of segments, mm
#   ./build.sh --weight-grams 3.54       a segment's mass
# Give the same choice every time you build: the parts it touches are the flywheel and a fit-test coupon.
while [ $# -gt 0 ]; do
  case $1 in
    --nuts) export FLY_WEIGHTS=nuts; shift ;;
    --weights) export FLY_WEIGHTS=strip FLY_WEIGHT_SIZE=$2; shift 2 ;;
    --pitch) export FLY_WEIGHTS=strip FLY_STRIP_PITCH=$2; shift 2 ;;
    --weight-grams) export FLY_WEIGHT_G=$2; shift 2 ;;
    *) break ;;
  esac
done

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
      # the base only fits the A1's plate on the diagonal: leave its STL lying that way
      base) python3 ../$TOOLS/stl_rotate.py ../../stl/base.stl 45 ;;
      # Bambu Studio checks for faces pointing the wrong way by firing rays from 45 degrees.
      # On these round parts those rays land exactly on mesh edges and slip through, which
      # it reports as "reversed faces". Turning them 1 degree moves the edges off those lines.
      flywheel_tyre|pto_pulley|gov_cap) python3 ../$TOOLS/stl_rotate.py "../../stl/$1.stl" 1 ;;
    esac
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
  printf '%s\n' "${parts[@]}" | xargs -P 6 -I{} bash -c 'one {}' || { echo "part build failed"; exit 1; }
fi

echo "assembly"
(cd build && $CLI run assembly.json --save ../../solidcraft/assembly.solidcraft --out ../../step/assembly.step \
    --quiet > logs/assembly.txt 2>&1) || { echo "FAIL  assembly"; tail -c 900 build/logs/assembly.txt; exit 1; }

python3 verify.py "${VERIFY_STEP:-30}" || exit 1
python3 $TOOLS/report.py .. > build/report.txt || { echo "report.py found a part with a split body or a leaky STL:"; grep -- "<--" build/report.txt; exit 1; }
echo "every printed part is one solid and every STL is watertight (build/report.txt)"
python3 $TOOLS/overhangs.py .. > build/overhangs.txt || { echo "overhangs.py found faces that print badly without support (above; build/overhangs.txt has them all). Put one in overhangs_ok.txt only once it has been looked at."; exit 1; }
echo "nothing overhangs that would print badly (build/overhangs.txt)"

# The print projects are laid out from the STLs, so they are remade when those change.
# The governor is a print project of its own, so that adding it leaves the engine's plates alone.
for manifest in plates.json plates_governor.json plates_together.json; do
  out=build/${manifest%.json}.txt   # each project's plates, times and weights
  python3 $TOOLS/plates.py .. --manifest build/$manifest --refresh > $out.new 2>&1
  status=$?
  # An unchanged project prints the table saved beside it (print/*.txt). Only a project made before
  # those tables were kept has none: then the last report is kept, if there is one.
  if grep -q "^unchanged" $out.new && ! grep -q "^ *all [0-9]" $out.new && [ -f $out ]; then
    grep -h "^unchanged" $out.new; rm $out.new; continue
  fi
  mv $out.new $out
  case $status in
    0) grep -h -E "^(wrote|unchanged)" $out ;;
    3) echo "Bambu Studio not found: the projects in ../print were NOT remade (see plates.py)"; break ;;
    *) echo "plates.py did not accept a layout:"; tail -12 $out; exit 1 ;;
  esac
done
