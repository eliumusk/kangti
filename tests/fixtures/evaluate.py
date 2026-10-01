"""Independent infrastructure fixture; never used for antibody evaluation."""
import argparse
import json
import math
import hashlib
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--request", required=True)
parser.add_argument("--output", required=True)
args = parser.parse_args()
request = json.loads(Path(args.request).read_text())
rows = []
for candidate in request["candidates"]:
    x = candidate.get("x")
    if type(x) not in (float, int) or not math.isfinite(x):
        metrics = {}
    else:
        error = (x - 3) ** 2
        metrics = {"squared_error": error} if math.isfinite(error) else {}
    rows.append({"id": candidate["id"], "metrics": metrics})
output = {"reward_version": request["reward"]["version"],
          "provenance": {"evaluator": "synthetic-quadratic", "version": "1", "biological": False},
          "candidates": rows}
for name, value in (("candidate", request["candidates"]), ("target", request["target"]), ("reward", request["reward"])):
    output["provenance"][name + "_sha256"] = hashlib.sha256(
        json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()
Path(args.output).write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
