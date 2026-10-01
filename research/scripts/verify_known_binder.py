"""Fresh same-protocol AF3 control for unmodified KN035, never an agent submission."""
import argparse
import os
from pathlib import Path

import pyrosetta as pr

from kangti.io import digest, read_json, write_json
from kangti.scoring.metrics.af3 import confidence_metrics
from kangti.scoring.metrics.germinal import calculate as geometry
from kangti.scoring.metrics.ipsae import calculate as ipsae
from kangti.scoring.measure import predict
from kangti.scoring.metrics.structures import cif_to_pdb
from kangti.runtime.process import gpu_lease
from kangti.scoring.rules import evaluate


def main(root, directory, gpu):
    directory.mkdir(parents=True, exist_ok=False)
    target = read_json(root / "research/configs/targets/pdl1-kn035.json")["targets"][0]
    calculator = read_json(root / "configs/environments/biology.json")["calculator"]
    reward = read_json(root / "research/configs/rewards/pdl1-live-v1.json")
    reward["version"] += "-known-binder-control"
    reward["required_provenance"]["evaluator"] = "germinal-af3-known-binder-control"
    protocol = reward["measurement_protocol"]
    candidate = {"id": "native-KN035-control", "sequence": target["seed_binder_sequence"]}
    write_json(directory / "request.json", {"role": "unmodified_experimentally_known_binder_control",
        "candidate": candidate, "target": target, "calculator": calculator, "reward": reward})
    with gpu_lease(root, [gpu], 7200, minimum_free_mb=20000):
        os.environ["CUDA_VISIBLE_DEVICES"] = str(gpu)
        paths, process, ranking = predict(root, calculator, protocol, target, candidate, directory / "af3")
    values, missing = confidence_metrics(read_json(paths["full_data"]), read_json(paths["summary"]))
    if missing:
        raise ValueError("Missing native confidence in control")
    pair, ipsae_details = ipsae(root, calculator["ipsae"], paths, directory / "ipsae", "A", "B")
    values.update(pair)
    predicted = directory / "prediction.pdb"
    sequences = cif_to_pdb(paths["structure"], predicted)
    if sequences != {"A": target["chain_sequences"]["A"], "B": candidate["sequence"]}:
        raise ValueError("Wrong known-binder control sequences")
    pr.init(f'-mute all -constant_seed -jran {protocol["rosetta_seed"]}')
    structural, details = geometry(root, root / target["structure_file"], predicted, target, protocol, directory / "geometry")
    values.update(structural)
    measured = {"reward_version": reward["version"], "provenance": {
        "evaluator": "germinal-af3-known-binder-control", "version": "1.0.0",
        "definition_revision": calculator["definition_revision"], "prediction_executed": True,
        "candidate_sha256": digest([candidate]), "target_sha256": digest(target), "reward_sha256": digest(reward),
        "protocol_sha256": digest(protocol), "af3_weights_sha256": calculator["af3_weights"]["sha256"]},
        "candidates": [{"id": candidate["id"], "metrics": values,
            "metric_models": {name: "AF3" for name in values if name.startswith("external_") or name in pair},
            "artifact_provenance": {"af3_process": process, "ranking": ranking, "ipsae": ipsae_details, "geometry": details}}]}
    write_json(directory / "metrics.json", measured)
    result = evaluate([candidate], measured, reward, 1, target=target)
    write_json(directory / "reward-report.json", result)
    print({"complete": result["complete_batch"], "pass_rate": result["pass_rate"], "values": values,
           "failed_rules": result["candidates"][0]["failed_rules"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--gpu", type=int, default=2)
    args = parser.parse_args()
    main(Path(__file__).resolve().parents[2], args.output.resolve(), args.gpu)
