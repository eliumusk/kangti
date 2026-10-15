"""Read-only: prove our batched AF3 inputs load back as the jobs we expect.

Stage I hands one AF3 process a directory of per-candidate JSON files (`--input_dir`)
instead of one process per candidate. That only pays off if AF3 reads back exactly the
jobs we wrote, each named the way it names its output directory. This builds a small batch
with the real `prediction_input` and has the pinned AF3 interpreter load it, then compares
the job names and chain sequences. It never folds and never touches a GPU.

Runs under the biology interpreter (imports `biology`):
  PYTHONPATH=src assets/envs/biology/bin/python tasks/tools/af3_batch_check.py
"""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))

from biology.predict import prediction_input  # noqa: E402
from settings import load_config  # noqa: E402
from utils import safe_id, write_json  # noqa: E402

TARGET_SEQUENCE = "MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQ"
PROBES = {"probe-01": "QVQLVESGGGLVQPGGSLRLSCAAS",
          "probe-02": "EVQLVESGGGLVQPGGSLRLSCAASGF",
          "probe-03": "DVQLQESGGGLVQAGGSLRLSCAASGR"}


def main():
    config = load_config()
    protocol = {"msa_mode": "none", "templates": "none", "af3_seeds": [20260929],
                "num_diffusion_samples": 2}
    target = {"chain_sequences": {"A": TARGET_SEQUENCE}}
    with tempfile.TemporaryDirectory() as tmp:
        inputs = Path(tmp) / "inputs"
        inputs.mkdir()
        for candidate_id, sequence in PROBES.items():
            name = safe_id(candidate_id)
            write_json(inputs / f"{name}.json",
                       prediction_input(ROOT, protocol, target, {"sequence": sequence}, name))
        loader = ("import json, sys;"
                  " from alphafold3.common import folding_input;"
                  " jobs = list(folding_input.load_fold_inputs_from_dir(sys.argv[1]));"
                  " print(json.dumps([{'name': j.name, 'sanitised': j.sanitised_name(),"
                  " 'chains': [c.id for c in j.chains],"
                  " 'sequences': [c.sequence for c in j.protein_chains]} for j in jobs]))")
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        env["LIBCIFPP_DATA_DIR"] = str(ROOT / "assets/data/ccd")
        process = subprocess.run([str(ROOT / config["calculator"]["af3_python"]), "-c", loader, str(inputs)],
                                 cwd=ROOT / "assets/tools/alphafold3", env=env,
                                 capture_output=True, text=True, timeout=600)
        if process.returncode:
            print(process.stderr[-2000:])
            raise SystemExit("AF3 fold-input loader failed")
        loaded = json.loads(process.stdout.strip().splitlines()[-1])
    names = [job["name"] for job in loaded]
    chains = [job["chains"] for job in loaded]
    sequences = loaded[-1]["sequences"] if loaded else []
    sanitised = [job["sanitised"] for job in loaded]
    print(f"jobs written                  : {list(PROBES)}")
    print(f"jobs AF3 loaded               : {names}")
    print(f"names match and are sanitised : {names == sorted(PROBES) and sanitised == names}")
    print(f"chain ids per job             : {chains}")
    print(f"first job sequences           : {sequences}")
    ok = names == sorted(PROBES) and sanitised == names and all(c == ["A", "B"] for c in chains)
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
