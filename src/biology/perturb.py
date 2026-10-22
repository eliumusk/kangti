"""Rigid-body pose perturbation of the binder chain around the target.

The P3c discovery was a hand-written rigid-body rotation of one pose family;
this module makes that transform family a first-class, journaled tool. It only
moves coordinates: sequences are untouched, and whether a variant is worth
anything is still decided by the fixed evaluator downstream.

Two families are parameterized around the interface anchor (the target-side
centroid of interface residues):

- twist: rotate the binder around the target-to-binder axis; changes the
  rotational register while keeping the approach direction.
- tilt: rotate the binder around axes perpendicular to that axis, sampled
  evenly in azimuth; changes the approach direction itself.

Angles are evenly spaced over +/- angle_max (0 excluded), so a run never
produces the parent back. Every variant rotates from the untouched parent
coordinates. Per-variant diagnostics report the binder CA RMSD against the
parent and the closest inter-chain CA distance, so obviously clashing
variants are visible without extra tool calls.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from Bio.PDB import PDBIO, PDBParser

from biology.structures import pdb_sequences


def perturb(source: Path, directory: Path, *, count: int, mode: str,
            angle_max: float) -> dict:
    if mode not in ("twist", "tilt"):
        raise ValueError("mode must be twist or tilt")
    if type(count) is not int or not 1 <= count <= 256:
        raise ValueError("count must be an integer between 1 and 256")
    if not 0 < angle_max <= 180:
        raise ValueError("angle_max must be in (0, 180] degrees")

    structure = PDBParser(QUIET=True).get_structure("parent", str(source))
    models = list(structure)
    if len(models) != 1 or [chain.id for chain in models[0]] != ["A", "B"]:
        raise ValueError("perturb needs a one-model A/B complex")
    chain_a, chain_b = models[0]["A"], models[0]["B"]
    sequences = pdb_sequences(source)
    original_b = {atom.serial_number: np.array(atom.get_coord(), dtype=float)
                  for atom in chain_b.get_atoms()}
    original_ca = np.array([atom.get_coord() for atom in chain_b.get_atoms()
                            if atom.get_name() == "CA"], dtype=float)
    target_ca = np.array([atom.get_coord() for atom in chain_a.get_atoms()
                          if atom.get_name() == "CA"], dtype=float)

    anchor, axis = _interface_frame(chain_a, chain_b)
    variants = []
    for index, (angle, azimuth) in enumerate(_samples(mode, count, angle_max), 1):
        rotation = _rotation(axis if mode == "twist"
                             else _perpendicular(axis, azimuth), angle)
        output = directory / f"perturbed-{index:03d}.pdb"
        binder_ca = _write_variant(chain_b, original_b, rotation, anchor, output)
        rmsd = _ca_rmsd(original_ca, binder_ca)
        variants.append({
            "index": index,
            "mode": mode,
            "angle_deg": round(angle, 2),
            "azimuth_deg": round(azimuth, 2) if mode == "tilt" else None,
            "structure_file": str(output),
            "sequence": sequences["B"],
            "binder_ca_rmsd": round(rmsd, 3),
            "min_interchain_ca_distance": round(_min_contact(target_ca, binder_ca), 2),
        })
    return {
        "source": str(source),
        "mode": mode,
        "count": count,
        "angle_max": angle_max,
        "axis_anchor": "target-side interface centroid",
        "variants": variants,
    }


def _interface_frame(chain_a, chain_b):
    """Anchor at the target-side interface centroid; axis toward the binder."""
    binder_centroid = _ca_centroid(chain_b)
    contacts = [residue for residue in chain_a
                if _ca_distance(residue, binder_centroid) <= 10.0]
    if not contacts:
        contacts = list(chain_a)
    anchor = _ca_centroid_of(contacts)
    axis = binder_centroid - anchor
    norm = float(np.linalg.norm(axis))
    if norm < 1e-6:
        raise ValueError("degenerate complex: chain centroids coincide")
    return anchor, axis / norm


def _samples(mode: str, count: int, angle_max: float):
    angles = [(-angle_max + 2 * angle_max * index / (count + 1))
              for index in range(1, count + 1)]
    # A symmetric grid hits exactly 0 for odd counts; nudge it so the parent
    # itself is never returned as a variant.
    angles = [angle_max / (count + 1) if abs(angle) < 1e-9 else angle
              for angle in angles]
    if mode == "twist":
        return [(angle, 0.0) for angle in angles]
    azimuths = [360.0 * index / count for index in range(count)]
    return list(zip(angles, azimuths))


def _rotation(axis, angle_deg: float) -> np.ndarray:
    angle = math.radians(angle_deg)
    x, y, z = axis
    cross = np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])
    return (math.cos(angle) * np.eye(3) + math.sin(angle) * cross +
            (1 - math.cos(angle)) * np.outer(axis, axis))


def _perpendicular(axis, azimuth_deg: float) -> np.ndarray:
    azimuth = math.radians(azimuth_deg)
    reference = np.array([1.0, 0.0, 0.0])
    if abs(float(np.dot(reference, axis))) > 0.9:
        reference = np.array([0.0, 0.0, 1.0])
    sideways = reference - float(np.dot(reference, axis)) * axis
    sideways /= float(np.linalg.norm(sideways))
    other = np.cross(axis, sideways)
    return math.cos(azimuth) * sideways + math.sin(azimuth) * other


def _write_variant(chain_b, original_b, rotation, anchor, output: Path):
    """Rotate chain B from its original coordinates; return the new CA array."""
    writer = PDBIO()
    writer.set_structure(chain_b.get_parent().get_parent())
    anchor = np.asarray(anchor, dtype=float)
    for atom in chain_b.get_atoms():
        coordinate = original_b[atom.serial_number]
        atom.set_coord(rotation @ (coordinate - anchor) + anchor)
    binder_ca = np.array([atom.get_coord() for atom in chain_b.get_atoms()
                          if atom.get_name() == "CA"], dtype=float)
    writer.save(str(output))
    return binder_ca


def _ca_rmsd(original_ca, binder_ca) -> float:
    """Element-wise CA RMSD; both arrays follow the same chain iteration order."""
    if len(original_ca) != len(binder_ca):
        raise ValueError("variant lost or gained CA atoms")
    differences = binder_ca - original_ca
    return float(np.sqrt((differences ** 2).sum(axis=1).mean()))


def _min_contact(target_ca, binder_ca) -> float:
    differences = target_ca[:, None, :] - binder_ca[None, :, :]
    distances = np.linalg.norm(differences, axis=-1)
    return float(distances.min())


def _ca_centroid(chain):
    coordinates = np.array([atom.get_coord() for atom in chain.get_atoms()
                            if atom.get_name() == "CA"], dtype=float)
    if not len(coordinates):
        raise ValueError(f"chain {chain.id} has no CA atoms")
    return coordinates.mean(axis=0)


def _ca_centroid_of(residues):
    coordinates = np.array([residue["CA"].get_coord() for residue in residues],
                           dtype=float)
    return coordinates.mean(axis=0)


def _ca_distance(residue, point) -> float:
    coordinate = residue["CA"].get_coord()
    return float(np.linalg.norm(np.asarray(coordinate, dtype=float) - point))
