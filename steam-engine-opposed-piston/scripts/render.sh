#!/bin/bash
# Pictures and an animation of the assembly, into snapshots/. Run after build.sh.
set -u
cd "$(dirname "$0")"
CLI=${SOLIDCRAFT_CLI:-solidcraft-cli}
ASM="$PWD/../solidcraft/assembly.solidcraft"
OUT="$PWD/../snapshots"
mkdir -p "$OUT" build/logs

# The pictures leave out the screws that go down into a board. The picture of the valve also leaves out
# the flywheel, which stands in front of it.
python3 hide.py build/hide.json "$ASM" foot_screws || exit 1
python3 hide.py build/hide_wheel.json "$ASM" foot_screws flywheel tyre || exit 1

shot() {   # name width height camera [script run before the picture]
  $CLI snapshot "${5:-build/hide.json}" --in "$ASM" --out "$OUT/$1.png" --camera "$4" --width "$2" --height "$3" \
      --no-grid --no-axes > /dev/null 2>&1 && echo "ok    $1.png" || echo "FAIL  $1.png"
}

shot engine   1600 1400 '{"target":[0,5,64],"yaw":-0.5,"pitch":0.25,"distance":215}'
shot front    1400 1500 '{"target":[0,0,66],"yaw":0,"pitch":0,"distance":215}'
shot rear     1600 1400 '{"target":[0,10,64],"yaw":2.55,"pitch":0.28,"distance":215}'
shot cylinder 1500 900  '{"target":[0,-24,108],"yaw":-0.3,"pitch":0.3,"distance":135}'
shot crank    1300 1000 '{"target":[0,-18,60],"yaw":-0.75,"pitch":0.2,"distance":110}'
shot valve    1300 1100 '{"target":[0,24,60],"yaw":2.75,"pitch":0.15,"distance":105}' build/hide_wheel.json

hide="$(python3 -c 'import json; print(json.dumps(json.load(open("build/hide.json"))["commands"][0]))')"
cat > build/anim.json <<EOF2
{"commands":[$hide,{"command":"motion.export_animation","params":{"study":"Running","path":"$OUT/running.gif","samples":73,
 "width":640,"height":620,"fps":20,"grid":false,"axes":false,
 "camera":{"target":[0,0,64],"yaw":-0.35,"pitch":0.2,"distance":225}}}]}
EOF2
if $CLI run build/anim.json --in "$ASM" --quiet > build/logs/anim.txt 2>&1; then
  echo "ok    running.gif"
else
  echo "FAIL  running.gif"; tail -c 500 build/logs/anim.txt
fi
