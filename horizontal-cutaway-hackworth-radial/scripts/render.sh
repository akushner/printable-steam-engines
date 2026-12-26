#!/bin/bash
set -u
cd "$(dirname "$0")"
CLI=${SOLIDCRAFT_CLI:-solidcraft-cli}
ASM="$PWD/../solidcraft/assembly.solidcraft"
OUT="$PWD/../snapshots"
mkdir -p "$OUT" build

python3 hide.py base_screws "$ASM" build/hide.json || exit 1

shot() {
  $CLI snapshot ${5:-} --in "$ASM" --out "$OUT/$1.png" --camera "$4" --width "$2" --height "$3" --no-grid --no-axes \
      > /dev/null 2>&1 && echo "ok    $1.png" || echo "FAIL  $1.png"
}

shot engine       1800 1000 '{"target":[-78,10,72],"yaw":-0.42,"pitch":0.28,"distance":250}' build/hide.json
shot front        1800 1000 '{"target":[-78,0,84],"yaw":0,"pitch":0,"distance":262}' build/hide.json
shot rear         1800 1000 '{"target":[-78,10,72],"yaw":2.65,"pitch":0.28,"distance":250}' build/hide.json
shot top          1800  750 '{"target":[-78,10,60],"yaw":0,"pitch":1.5707,"distance":235}' build/hide.json
shot valve_gear   1800 1100 '{"target":[-24,-6,108],"yaw":-0.28,"pitch":0.18,"distance":138}' build/hide.json
shot cylinder     1500 1200 '{"target":[-160,0,86],"yaw":-0.32,"pitch":0.18,"distance":125}' build/hide.json
shot frame_joint  1500 1100 '{"target":[-135,-2,72],"yaw":-0.48,"pitch":0.18,"distance":115}' build/hide.json
shot pillow_block 1500 1100 '{"target":[0,18,68],"yaw":0.55,"pitch":0.32,"distance":125}' build/hide.json

anim() {
  cam=${4:-'{"target":[-78,8,74],"yaw":-0.36,"pitch":0.22,"distance":245}'}
  hide="$(python3 -c 'import json, sys; print(json.dumps(json.load(open(sys.argv[1]))["commands"][0]))' build/hide.json),"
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

anim Running   running   145
anim Reversing reversing 145
anim Ahead     ahead      73
