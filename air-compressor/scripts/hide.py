"""Write a script that hides every part whose name starts with a prefix, for pictures of the pump.

    python3 hide.py base_screws ../solidcraft/assembly.solidcraft build/hide.json
    python3 hide.py base_screws,motor ../solidcraft/assembly.solidcraft build/hide.json     several prefixes

The parts' names are read from build/assembly.json, the script that made the assembly. The script written
here hides them by their placement in the saved file, which is what the picture tools take. Every prefix
has to match a part: one that matches none is an error."""
import json
import os
import subprocess
import sys

prefix, asm, out = sys.argv[1:4]
prefixes = tuple(prefix.split(","))
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "build", "assembly.json")) as f:
    parts = [c["params"]["name"] for c in json.load(f)["commands"] if c["command"] == "component.insert_design"]
unmatched = [p for p in prefixes if not any(n.startswith(p) for n in parts)]
if unmatched:
    raise SystemExit("hide.py: no part of the assembly starts with %s" % " or ".join(unmatched))
names = [n for n in parts if n.startswith(prefixes)]
ask = os.path.join(here, "build", "hide_ask.json")
with open(ask, "w") as f:
    json.dump({"commands": [{"command": "occurrence.properties", "params": {"occurrence": n}} for n in names]}, f)
cli = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
res = json.loads(subprocess.run([cli, "run", ask, "--in", asm, "--results", "--quiet"],
                                capture_output=True, text=True, check=True).stdout)
paths = sorted({tuple(b["path"][:1]) for r in res for b in r["bodies"]})
with open(out, "w") as f:
    json.dump({"commands": [{"command": "browser.visibility",
                             "params": {"visible": False, "paths": [list(p) for p in paths]}}]}, f)
print("hidden %d part%s starting %s" % (len(names), "" if len(names) == 1 else "s", " or ".join(prefixes)))
