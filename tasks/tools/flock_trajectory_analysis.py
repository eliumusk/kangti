"""Cross-agent trajectory analysis for flock pilots.

Read-only. Answers the flock pilot's core question: do isolated agents produce
disjoint discovery paths? For every campaign given with --root we extract the
passes (candidate, CDR3, parent lineage, AF3-predicted paratope vector), then:

1. cluster all passes from all agents together by structural pose
   (paratope-vector displacement);
2. report which agent(s) contributed to each pose cluster;
3. report shared parents across agents (lineage overlap);
4. compute the per-agent and combined effective independent counts.

A flock whose passes all fall into clusters contributed by a single agent has
an effective trajectory count of 1 no matter how many agents ran.
"""
from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def campaign_passes(root: Path):
    requests, candidates, passes = {}, {}, []
    for line in (root / "journal.jsonl").read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        kind = event.get("type")
        data = event.get("data") or {}
        if kind == "evaluation_requested":
            requests[data["evaluation"]["id"]] = data["evaluation"]["candidate_id"]
        elif kind == "candidate_registered":
            candidate = data["candidate"]
            candidates[candidate["id"]] = candidate
        elif kind == "evaluation_completed" and data.get("verdict") == "pass":
            candidate_id = requests.get(data["evaluation_id"])
            if candidate_id and candidate_id not in {p[0] for p in passes}:
                passes.append((candidate_id, candidates.get(candidate_id)))
    return passes


def paratope_vector(prediction: Path):
    import numpy as np
    from Bio.PDB import PDBParser
    from Bio.Data.PDBData import protein_letters_3to1

    structure = PDBParser(QUIET=True).get_structure("p", str(prediction))
    chains = {chain.id: chain for chain in structure[0]}
    antigen, binder = chains["A"], chains["B"]
    antigen_atoms = np.array([atom.get_coord() for atom in antigen.get_atoms()])
    antigen_centroid = np.array([atom.get_coord() for atom in antigen.get_atoms()
                                 if atom.get_name() == "CA"]).mean(axis=0)
    points = []
    for residue in binder:
        if residue.resname not in protein_letters_3to1:
            continue
        coordinates = np.array([atom.get_coord() for atom in residue.get_atoms()])
        distance = np.linalg.norm(coordinates[:, None, :] - antigen_atoms[None, :, :],
                                  axis=-1).min()
        if distance < 8.0:
            points.append(coordinates.mean(axis=0))
    if not points:
        return None
    return np.array(points).mean(axis=0) - antigen_centroid


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", type=Path, required=True)
    parser.add_argument("--displacement", type=float, default=8.0,
                        help="pose-cluster threshold in Angstrom (default 8)")
    args = parser.parse_args(argv)

    import numpy as np

    rows = []
    for root in args.root:
        label = root.name
        for candidate_id, candidate in campaign_passes(root):
            if candidate is None:
                continue
            hits = glob.glob(str(root / "artifacts/reward-runs/**/candidates" /
                                 f"{candidate_id}/prediction.pdb"), recursive=True)
            vector = paratope_vector(Path(hits[0])) if hits else None
            rows.append({
                "agent": label,
                "id": candidate_id,
                "sequence": candidate["sequence"],
                "parents": list(candidate.get("parent_ids") or ()),
                "vector": vector,
            })

    by_agent = {}
    for row in rows:
        by_agent.setdefault(row["agent"], []).append(row)
    print("== per-agent passes ==")
    for agent, items in by_agent.items():
        unique_sequences = len({item["sequence"] for item in items})
        with_vector = sum(item["vector"] is not None for item in items)
        print(f"  {agent}: {len(items)} passes, {unique_sequences} unique sequences, "
              f"{with_vector} with predictions")

    vectors = [row for row in rows if row["vector"] is not None]
    clusters = []
    for row in vectors:
        for cluster in clusters:
            if np.linalg.norm(row["vector"] - cluster[0]["vector"]) < args.displacement:
                cluster.append(row)
                break
        else:
            clusters.append([row])
    print(f"\n== joint pose clusters ({args.displacement} A) ==")
    for index, cluster in enumerate(sorted(clusters, key=len, reverse=True), 1):
        agents = sorted({row["agent"] for row in cluster})
        sequences = len({row["sequence"] for row in cluster})
        contributors = ", ".join(agents)
        print(f"  cluster {index}: {len(cluster)} passes, {sequences} unique sequences "
              f"| agents: {contributors}")

    solo_clusters = sum(1 for cluster in clusters
                        if len({row["agent"] for row in cluster}) == 1)
    shared_clusters = len(clusters) - solo_clusters
    print(f"\n== trajectory independence ==")
    print(f"  solo clusters (one agent only): {solo_clusters}")
    print(f"  shared clusters (2+ agents):    {shared_clusters}")

    parents = {}
    for row in rows:
        for parent in row["parents"]:
            parents.setdefault(parent, set()).add(row["agent"])
    shared_parents = {parent: sorted(agents) for parent, agents in parents.items()
                      if len(agents) > 1}
    print(f"  parents shared across agents: {len(shared_parents)}"
          + (f" e.g. {dict(list(shared_parents.items())[:3])}" if shared_parents else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
