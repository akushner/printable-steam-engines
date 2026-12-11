"""Write a script that hides some parts of the assembly, for a picture.

    python3 hide.py build/hide.json ../solidcraft/assembly.solidcraft foot_screws flywheel tyre

hides every part whose name starts with one of the words. The assembly names its parts by where they
were inserted; the script hides them by their placement in the saved file, which is what the picture
tools take."""
import json
import os
import subprocess
import sys

out, asm = sys.argv[1:3]
prefixes = tuple(sys.argv[3:])
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "build", "assembly.json")) as f:
    names = [c["params"]["name"] for c in json.load(f)["commands"]
             if c["command"] == "component.insert_design" and c["params"]["name"].startswith(prefixes)]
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
print("hidden: %s" % ", ".join(names))
