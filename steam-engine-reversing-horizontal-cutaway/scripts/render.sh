#!/bin/bash
# Pictures and animations of the assembly, into snapshots/.
# Run after build.sh.  ffmpeg, if present, also writes an .mp4 of each animation.
set -u
cd "$(dirname "$0")"
CLI=${SOLIDCRAFT_CLI:-solidcraft-cli}
ASM="$PWD/../solidcraft/assembly.solidcraft"
OUT="$PWD/../snapshots"
mkdir -p "$OUT" build

# The engine's own pictures leave the governor out; the last two show it. None shows the wood screws
# that go down into a board: the engine is drawn standing free.
python3 hide.py gov_,base_screws "$ASM" build/hide.json || exit 1
python3 hide.py base_screws "$ASM" build/hide_board.json || exit 1

shot() {   # name width height camera [script run before the picture]
  $CLI snapshot ${5:-} --in "$ASM" --out "$OUT/$1.png" --camera "$4" --width "$2" --height "$3" --no-grid --no-axes \
      > /dev/null 2>&1 && echo "ok    $1.png" || echo "FAIL  $1.png"
}

shot engine      1800 1000 '{"target":[-97,8,64],"yaw":-0.45,"pitch":0.30,"distance":262}' build/hide.json
shot front       1800  900 '{"target":[-97,0,64],"yaw":0,"pitch":0,"distance":236}' build/hide.json
shot rear        1800 1000 '{"target":[-97,8,64],"yaw":2.65,"pitch":0.30,"distance":262}' build/hide.json
shot top         1800  700 '{"target":[-97,10,60],"yaw":0,"pitch":1.5707,"distance":236}' build/hide.json
shot valve_gear  1800 1100 '{"target":[-62,-6,84],"yaw":-0.35,"pitch":0.22,"distance":150}' build/hide.json
shot cylinder    1500 1200 '{"target":[-188,0,82],"yaw":0,"pitch":0,"distance":92}' build/hide.json
shot with_governor 2000 1000 '{"target":[-95,15,72],"yaw":2.62,"pitch":0.30,"distance":330}' build/hide_board.json
shot governor   1500 1300 '{"target":[-112,42,96],"yaw":2.55,"pitch":0.24,"distance":190}' build/hide_board.json

anim() {   # study name samples [camera]; without a camera the governor is hidden
  cam=${4:-'{"target":[-97,6,66],"yaw":-0.38,"pitch":0.24,"distance":250}'}
  file=build/hide.json
  [ -n "${4:-}" ] && file=build/hide_board.json
  hide="$(python3 -c 'import json, sys; print(json.dumps(json.load(open(sys.argv[1]))["commands"][0]))' $file),"
  cat > build/anim.json <<EOF
{"commands":[$hide{"command":"motion.export_animation","params":{"study":"$1","path":"$OUT/$2.gif","samples":$3,
 "width":800,"height":450,"fps":20,"grid":false,"axes":false,"camera":$cam}}]}
EOF
  if $CLI run build/anim.json --in "$ASM" --quiet > build/logs/anim.txt 2>&1; then
    echo "ok    $2.gif"
    if command -v ffmpeg > /dev/null; then
      ffmpeg -y -loglevel error -i "$OUT/$2.gif" -movflags faststart -pix_fmt yuv420p \
             -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" "$OUT/$2.mp4" && echo "ok    $2.mp4"
    fi
  else
    echo "FAIL  $2.gif"; tail -c 500 build/logs/anim.txt
  fi
}

# the whole engine running ahead with the governor, four turns that loop without a jump
anim Running   running   145 '{"target":[-100,12,72],"yaw":-0.5,"pitch":0.3,"distance":310}'
anim Reversing reversing 161
anim Ahead     ahead      73
anim Governor  governor  121 '{"target":[-85,25,80],"yaw":2.6,"pitch":0.26,"distance":260}'
