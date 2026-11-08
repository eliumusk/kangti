"""Pinned Germinal geometry functions plus a focused PyRosetta gate adapter.

The upstream functions are loaded verbatim after checksum verification, without
importing Germinal's unrelated design/model dependencies. Only the named audited
functions execute. InterfaceAnalyzer settings mirror score_interface; unscored
SAP, loop-shape and buried-unsatisfied extras are omitted.
"""
import ast
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
import os
import shutil

from utils import read_json
from utils import verified_file

PINNED_FUNCTIONS = {
    "germinal/utils/utils.py": {"clean_pdb", "idx_from_ranges", "hotspot_residues", "calculate_clash_score", "interface_cdrs"},
    "germinal/filters/pyrosetta_utils.py": {"pr_relax", "align_pdbs", "unaligned_rmsd", "get_chain_length",
        "get_cb_coordinates", "get_key_atoms", "get_residue_contacts", "find_nearby_residues_from_pdb"},
    "germinal/filters/filter_utils.py": {"is_binder_near_hotspot"},
}


def upstream(root):
    import numpy as np
    import pyrosetta as pr
    from Bio.PDB import PDBParser, Selection
    from Bio.Data.PDBData import protein_letters_3to1
    from scipy.spatial import cKDTree

    base = Path(root) / "assets/sources/germinal"
    manifest = read_json(base / "manifest.json")
    env = {"np": np, "os": os, "pr": pr, "pose_from_pdb": pr.pose_from_pdb,
           "PDBParser": PDBParser, "Selection": Selection, "cKDTree": cKDTree,
           "three_to_one_map": protein_letters_3to1, "defaultdict": defaultdict,
           "MoveMap": pr.rosetta.core.kinematics.MoveMap,
           "FastRelax": pr.rosetta.protocols.relax.FastRelax,
           "AlignChainMover": pr.rosetta.protocols.simple_moves.AlignChainMover,
           "ChainSelector": pr.rosetta.core.select.residue_selector.ChainSelector,
           "RMSDMetric": pr.rosetta.core.simple_metrics.metrics.RMSDMetric,
           "get_residues_from_subset": pr.rosetta.core.select.get_residues_from_subset,
           "pose_from_pose": pr.rosetta.core.io.pose_from_pose}
    names = PINNED_FUNCTIONS
    for relative, selected in names.items():
        entry = next(e for e in manifest["files"] if e["path"] == relative)
        source = verified_file(base, entry)
        tree = ast.parse(source.read_text())
        functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in selected]
        if {n.name for n in functions} != selected:
            raise ValueError("Pinned Germinal function set changed")
        module = ast.Module(body=[ast.ImportFrom(module="__future__", names=[ast.alias(name="annotations")], level=0), *functions], type_ignores=[])
        exec(compile(ast.fix_missing_locations(module), str(source), "exec"), env)
    return SimpleNamespace(**env)


def interface_metrics(pdb, source):
    """Use exactly the four requested score_interface definitions/settings."""
    import pyrosetta as pr
    pose = pr.pose_from_pdb(str(pdb))
    iam = pr.rosetta.protocols.analysis.InterfaceAnalyzerMover()
    # Rosetta 2026 represents docking partners explicitly; the A_B semantics
    # match the pinned Germinal string API.
    partners = pr.rosetta.core.pose.DockingPartners.docking_partners_from_string("A_B")
    iam.set_interface(partners)
    iam.set_scorefunction(pr.get_fa_scorefxn())
    iam.set_compute_packstat(True)
    iam.set_compute_interface_energy(True)
    iam.set_calc_dSASA(True)
    iam.set_calc_hbond_sasaE(True)
    iam.set_compute_interface_sc(True)
    iam.set_pack_separated(True)
    iam.apply(pose)
    scores = iam.get_all_data()
    interface = source.hotspot_residues(str(pdb), binder_chain="B", target_chain="A")
    binder = {pose.pdb_info().chain(pose.conformation().chain_begin(i)): p
              for i, p in zip(range(1, pose.num_chains() + 1), pose.split_by_chain())}["B"]
    selector = pr.rosetta.core.select.residue_selector.LayerSelector()
    selector.set_layers(pick_core=False, pick_boundary=False, pick_surface=True)
    surface = selector.apply(binder)
    exposed = [binder.residue(i) for i in range(1, len(surface) + 1) if surface[i]]
    if not exposed:
        raise ValueError("PyRosetta could not identify any binder surface residues")
    metrics = {
        "interface_shape_comp": float(scores.sc_value),
        "interface_hbonds": float(scores.interface_hbonds),
        "surface_hydrophobicity": sum(r.is_apolar() or r.name() in ("PHE", "TRP", "TYR") for r in exposed) / len(exposed),
        "interface_hydrophobicity": 100 * sum(aa in set("ACFILMPVWY") for aa in interface.values()) / len(interface) if interface else 0.0,
    }
    return {name: round(value, 2) for name, value in metrics.items()}, interface


def prediction_geometry(root, prediction_pdb, target, protocol, directory):
    """Eight prediction-only metrics; no invented reference for design RMSD.

    Calibration panels may lack the original design model. The caller must keep
    sc_rmsd unavailable in that case; these eight metrics are not full Reward.
    """
    import pyrosetta as pr
    source = upstream(root)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    if target["binder_chain"] != "B" or set(target["chain_sequences"]) != {"A"}:
        raise ValueError("This calibrated geometry adapter supports target A / binder B")
    pr.rosetta.numeric.random.rg().set_seed(protocol["rosetta_seed"])
    relaxed = directory / "relaxed.pdb"
    source.pr_relax(str(prediction_pdb), str(relaxed))
    values, interface = interface_metrics(relaxed, source)
    values["clashes"] = int(source.calculate_clash_score(str(relaxed), protocol["clash_ca_distance_angstrom"], only_ca=True))
    interface_string = ",".join(f"B{i}" for i in interface)
    cdrs, cdr3 = target["cdr_positions"], target["cdr3_positions"]  # 1-based, local chain positions
    values["percent_interface_cdr"] = source.interface_cdrs(interface_string, [i - 1 for i in cdrs], [i - 1 for i in cdr3])[0]
    hotspots = target["hotspots"]
    if not hotspots:
        raise ValueError("A real pilot requires a fixed hotspot specification")
    region = source.find_nearby_residues_from_pdb(str(relaxed), hotspots, protocol["hotspot_distance_angstrom"], "A")
    contacts = source.get_residue_contacts(str(relaxed), "A", "B", protocol["residue_contact_distance_angstrom"])
    near, cdr3_count, cdr_count = source.is_binder_near_hotspot(
        [a for a, b in contacts], region, [b for a, b in contacts], cdrs, cdr3, protocol["min_cdr_hotspot_contacts"])
    values.update(binder_near_hotspot=bool(near), cdr3_hotspot_contacts=int(cdr3_count))
    details = {"interface_binder_positions": sorted(int(i) for i in interface), "hotspot_region": [int(i) for i in region],
               "cdr_hotspot_contacts": int(cdr_count), "relaxed_pdb": str(relaxed),
               "pyrosetta": pr.version(),
               "germinal_commit": "1e1c1a5b79884ae45abae030c9df90d9423a990a"}
    return values, details


def calculate(root, design_pdb, prediction_pdb, target, protocol, directory, cache_directory=None):
    if cache_directory is None:
        values, details = prediction_geometry(root, prediction_pdb, target, protocol, directory)
    else:
        from utils import digest, file_hash
        from .prediction_cache import locked, read_entry, write_entry
        from lab.cancellation import Cancellation
        key = digest({'prediction': file_hash(prediction_pdb), 'target': target, 'protocol': protocol,
                      'implementation': file_hash(__file__),
                      'upstream': file_hash(Path(root) / 'assets/sources/germinal/manifest.json')})
        base = Path(cache_directory) / key
        with locked(cache_directory, [key], Cancellation()):
            entry = read_entry(base / 'geometry.json')
            reused = entry is not None
            if entry is None:
                # A crash may leave uncommitted relaxation output, never a cache hit.
                if base.exists():
                    shutil.rmtree(base)
                values, details = prediction_geometry(root, prediction_pdb, target, protocol, base / 'geometry')
                relaxed = Path(details['relaxed_pdb'])
                entry = {'values': values, 'details': details,
                         'files': {'relaxed': {'path': str(relaxed.relative_to(base)), 'sha256': file_hash(relaxed)}}}
                write_entry(base / 'geometry.json', entry)
            values, details = dict(entry['values']), dict(entry['details'])
        details['prediction_geometry_reused'] = reused
        Path(directory).mkdir(parents=True, exist_ok=True)
    source = upstream(root)
    aligned = Path(directory) / "design_aligned_to_prediction.pdb"
    shutil.copyfile(design_pdb, aligned)
    source.align_pdbs(str(prediction_pdb), str(aligned), "A", "A")
    values["sc_rmsd"] = float(source.unaligned_rmsd(str(prediction_pdb), str(aligned), "B", "B"))
    details["aligned_design_pdb"] = str(aligned)
    return values, details
