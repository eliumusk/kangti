"""Execute and parse pinned official ipSAE; never use its missing-summary ipTM fallback."""
import math
import shutil
import sys

from kangti.runtime.process import run_process
from kangti.scoring.protocol import verified_file


def read_table(path):
    lines = [line.strip() for line in path.read_text().splitlines() if line.strip()]
    if not lines:
        raise ValueError("ipSAE table is empty")
    header = lines[0].split()
    rows = [line.split(maxsplit=len(header)-1) for line in lines[1:]]
    if len(set(header)) != len(header) or any(len(row) != len(header) for row in rows):
        raise ValueError("Malformed ipSAE table")
    return [dict(zip(header, row)) for row in rows]


def select_pair(rows, target_chain, binder_chain):
    matches = [row for row in rows if row.get("Type") == "max" and
               {row.get("Chn1"), row.get("Chn2")} == {target_chain, binder_chain}]
    if len(matches) != 1:
        raise ValueError("Expected one explicit target/binder max-summary row from ipSAE")
    return matches[0]


def calculate(root, config, paths, directory, target_chain, binder_chain):
    directory.mkdir(parents=True, exist_ok=False)
    script = verified_file(root, config["script"])
    # ipSAE writes beside the structure: isolate outputs and preserve source artifacts.
    structure, confidence = directory / "complex.cif", directory / "confidences.json"
    shutil.copyfile(paths["structure"], structure)
    shutil.copyfile(paths["full_data"], confidence)
    if "summary" in paths:
        shutil.copyfile(paths["summary"], directory / "summary_confidences.json")
    pae, distance = config["pae_cutoff"], config["distance_cutoff"]
    if type(pae) is not int or type(distance) is not int or not 1 <= pae <= 99 or not 1 <= distance <= 99:
        raise ValueError("ipSAE cutoffs must be integer angstrom values in 1..99")
    result = run_process([sys.executable, str(script), str(confidence), str(structure), str(pae), str(distance)],
                         directory, directory / "process", config["timeout_seconds"])
    if result["status"] != "completed":
        raise RuntimeError(f"ipSAE {result['status']}; see {directory / 'process'}")
    path = directory / f"complex_{pae:02d}_{distance:02d}.txt"
    rows = read_table(path)
    row = select_pair(rows, target_chain, binder_chain)
    if int(row["PAE"]) != pae or int(row["Dist"]) != distance:
        raise ValueError("ipSAE output cutoffs mismatch")
    metrics = {"ipsae": float(row["ipSAE"]), "pdockq2": float(row["pDockQ2"])}
    if any(not math.isfinite(x) for x in metrics.values()):
        raise ValueError("ipSAE returned nonfinite scores")
    return metrics, {"table": str(path), "selected_row": row, "script_sha256": config["script"]["sha256"]}
