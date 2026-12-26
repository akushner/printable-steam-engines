#!/bin/bash
set -u
cd "$(dirname "$0")"
CLI=${SOLIDCRAFT_CLI:-solidcraft-cli}
ASM="$PWD/../solidcraft/assembly.solidcraft"
OUT="$PWD/../snapshots"
mkdir -p "$OUT" build

shot() {
  $CLI snapshot --in "$ASM" --out "$OUT/$1.png" --camera "$4" --width "$2" --height "$3" --no-grid --no-axes \
      > /dev/null 2>&1 && echo "ok    $1.png" || echo "FAIL  $1.png"
}

shot governor   1600 1200 '{"target":[-108,60,104],"yaw":-0.48,"pitch":0.18,"distance":295}'
shot front      1600 1200 '{"target":[-108,58,104],"yaw":0,"pitch":0.04,"distance":290}'
shot rear       1600 1200 '{"target":[-108,62,104],"yaw":2.72,"pitch":0.18,"distance":295}'
shot valve      1400 1100 '{"target":[-132,54,90],"yaw":-0.32,"pitch":0.14,"distance":105}'

cat > build/anim.json <<EOF
{"commands":[{"command":"motion.export_animation","params":{"study":"Governing","path":"$OUT/governing.gif","samples":73,
 "width":800,"height":600,"fps":20,"grid":false,"axes":false,
 "camera":{"target":[-108,60,108],"yaw":-0.42,"pitch":0.16,"distance":285}}}]}
EOF
if $CLI run build/anim.json --in "$ASM" --quiet > build/logs/anim.txt 2>&1; then
  echo "ok    governing.gif"
else
  echo "FAIL  governing.gif"; tail -c 500 build/logs/anim.txt
fi
