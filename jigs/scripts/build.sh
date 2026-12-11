#!/bin/bash
# Rebuild the jigs from their generator.
#
#   ./build.sh             every jig, the report, the overhang check and the print project
#   ./build.sh tube_jig    only that jig, then the rest as above
#
# Each jig's script in build/ becomes solidcraft/<jig>.solidcraft, step/<jig>.step and
# stl/<jig>.stl, already lying on its print face.
set -u
# Your own fits (see the README): the file $FITS names, or else fits.json in this folder.
#   FITS=../fits-petg.json ./build.sh
if [ -n "${FITS:-}" ]; then
  [ -f "$FITS" ] || { echo "no fits file $FITS"; exit 1; }
  export FITS="$(cd "$(dirname "$FITS")" && pwd)/$(basename "$FITS")"
fi
cd "$(dirname "$0")"
if [ -z "${FITS:-}" ] && [ -f ../fits.json ]; then export FITS="$(cd .. && pwd)/fits.json"; fi
export CLI=${SOLIDCRAFT_CLI:-solidcraft-cli}
TOOLS=../../scripts

python3 -B generate.py || exit 1
mkdir -p build/logs ../solidcraft ../step ../stl

if [ $# -gt 0 ]; then
  parts=("$@")
else
  parts=($(cut -f1 build/parts.txt))
fi

one() {
  cd build || exit 1
  # Saved over the old design, the old one would be left behind as a .bak. So the new one is saved beside
  # it, under the same file name (a design keeps the name it is saved by), and moved in only if the run worked.
  mkdir -p new && rm -f "new/$1.solidcraft"
  if $CLI run "$1.json" --save "new/$1.solidcraft" --out "../../step/$1.step" --quiet > "logs/$1.txt" 2>&1 \
      && mv "new/$1.solidcraft" "../../solidcraft/$1.solidcraft"; then
    echo "ok    $1"
  else
    echo "FAIL  $1"
    tail -c 600 "logs/$1.txt"
    echo
    exit 1
  fi
}
export -f one
printf '%s\n' "${parts[@]}" | xargs -P 6 -I{} bash -c 'one {}' || { echo "jig build failed"; exit 1; }
rmdir build/new 2>/dev/null
echo "${FITS:-}" > build/fits_used     # the pictures are drawn with the same fits (tube_jig_picture.py)

python3 $TOOLS/report.py .. > build/report.txt || { echo "report.py found a jig with a split body or a leaky STL:"; grep -- "<--" build/report.txt; exit 1; }
echo "every jig is one solid and every STL is watertight (build/report.txt)"
python3 $TOOLS/overhangs.py .. > build/overhangs.txt || { echo "overhangs.py found faces that print badly without support (above; build/overhangs.txt has them all). Put one in overhangs_ok.txt only once it has been looked at."; exit 1; }
echo "nothing overhangs that would print badly (build/overhangs.txt)"

# The print project is laid out from the STLs, so it is remade when those change.
out=build/plates.txt   # the project's plates, times and weights
python3 $TOOLS/plates.py .. --manifest build/plates.json --refresh > $out.new 2>&1
status=$?
# An unchanged project prints the table saved beside it (print/*.txt). Only a project made before
# those tables were kept has none: then the last report is kept, if there is one.
if grep -q "^unchanged" $out.new && ! grep -q "^ *all [0-9]" $out.new && [ -f $out ]; then
  grep -h "^unchanged" $out.new; rm $out.new; exit 0
fi
mv $out.new $out
case $status in
  0) grep -h -E "^(wrote|unchanged)" $out ;;
  3) echo "Bambu Studio not found: the project in ../print was NOT remade (see plates.py)" ;;
  *) echo "plates.py did not accept a layout:"; tail -12 $out; exit 1 ;;
esac
