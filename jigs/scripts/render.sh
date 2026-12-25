#!/bin/bash
# Pictures of the jigs, into snapshots/. Run after build.sh.
set -u
cd "$(dirname "$0")"
CLI=${SOLIDCRAFT_CLI:-solidcraft-cli}
OUT="$PWD/../snapshots"
mkdir -p "$OUT" build/logs
failed=0

# The tube jig at work: a tube, a razor saw, the pad and the screw are drawn in, and the arch is cut open
if python3 -B tube_jig_picture.py "$OUT/tube_jig.png" 1400 1100 > build/logs/tube_jig_picture.txt 2>&1; then
  echo "ok    tube_jig.png"
else
  echo "FAIL  tube_jig.png"; tail -c 500 build/logs/tube_jig_picture.txt; failed=1
fi
# ... and from above, to show the two slots and the engraving
if $CLI snapshot "$PWD/../solidcraft/tube_jig.solidcraft" --out "$OUT/tube_jig_top.png" --width 1400 --height 1100 \
    --camera '{"target":[33,0,40],"yaw":0,"pitch":1.5707,"distance":120}' --no-grid --no-axes \
    > build/logs/tube_jig_top.txt 2>&1; then
  echo "ok    tube_jig_top.png"
else
  echo "FAIL  tube_jig_top.png"; tail -c 500 build/logs/tube_jig_top.txt; failed=1
fi
# ... and the pad by itself: the cone for the screw's end on top, curved underneath to sit on the tube
if python3 -B tube_jig_picture.py "$OUT/tube_jig_pad.png" 800 520 --pad > build/logs/tube_jig_pad.txt 2>&1; then
  echo "ok    tube_jig_pad.png"
else
  echo "FAIL  tube_jig_pad.png"; tail -c 500 build/logs/tube_jig_pad.txt; failed=1
fi
# The gasket templates from above: the valve sheet's slots and engraving
for t in valve_sheet_template tank_gasket_template; do
  if $CLI snapshot "$PWD/../solidcraft/$t.solidcraft" --out "$OUT/$t.png" --width 900 --height 800 --view top \
      --no-grid --no-axes > build/logs/$t.txt 2>&1; then
    echo "ok    $t.png"
  else
    echo "FAIL  $t.png"; tail -c 500 build/logs/$t.txt; failed=1
  fi
done
exit $failed
