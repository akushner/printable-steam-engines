#!/bin/bash
# Pictures and an animation of the assembly, into snapshots/. Run after build.sh.
set -u
cd "$(dirname "$0")"
CLI=${SOLIDCRAFT_CLI:-solidcraft-cli}
ASM="$PWD/../solidcraft/assembly.solidcraft"
OUT="$PWD/../snapshots"
mkdir -p "$OUT" build/logs

# The pictures leave out the screws under the base: four of them go down into a board, which is not drawn.
python3 hide.py base_screws "$ASM" build/hide.json || exit 1

shot() {   # name width height camera
  $CLI snapshot build/hide.json --in "$ASM" --out "$OUT/$1.png" --camera "$4" --width "$2" --height "$3" \
      --no-grid --no-axes > /dev/null 2>&1 && echo "ok    $1.png" || echo "FAIL  $1.png"
}

shot compressor 1600 1400 '{"target":[0,10,78],"yaw":-0.55,"pitch":0.28,"distance":330}'
shot front      1200 1400 '{"target":[0,0,78],"yaw":0,"pitch":0,"distance":300}'
shot rear       1600 1400 '{"target":[0,20,70],"yaw":2.5,"pitch":0.3,"distance":330}'
shot head       1400 1000 '{"target":[0,-20,135],"yaw":-0.5,"pitch":0.45,"distance":140}'

hide="$(python3 -c 'import json; print(json.dumps(json.load(open("build/hide.json"))["commands"][0]))')"
cat > build/anim.json <<EOF
{"commands":[$hide,{"command":"motion.export_animation","params":{"study":"Running","path":"$OUT/running.gif","samples":73,
 "width":600,"height":640,"fps":20,"grid":false,"axes":false,
 "camera":{"target":[0,10,78],"yaw":-0.55,"pitch":0.28,"distance":330}}}]}
EOF
if $CLI run build/anim.json --in "$ASM" --quiet > build/logs/anim.txt 2>&1; then
  echo "ok    running.gif"
else
  echo "FAIL  running.gif"; tail -c 500 build/logs/anim.txt
fi
