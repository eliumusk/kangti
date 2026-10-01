"""Archived restricted CDR pilot validation; not the production submission contract."""
from kangti.scoring.metrics.structures import pdb_sequences


def validate_design(candidate, target, source):
    sequence = candidate["sequence"]
    original = target["seed_binder_sequence"]
    if not isinstance(sequence, str) or len(sequence) != len(original) or set(sequence) - set("ACDEFGHIKLMNPQRSTVWY"):
        raise ValueError("Invalid pilot binder sequence")
    changes = [(i + 1, a, b) for i, (a, b) in enumerate(zip(original, sequence)) if a != b]
    if not 1 <= len(changes) <= target["max_mutations"]:
        raise ValueError("Candidate is not a permitted genuine seed variant")
    if any(i not in target["cdr_positions"] or a == "C" or b == "C" for i, a, b in changes):
        raise ValueError("Candidate violates the frozen CDR/cysteine constraints")
    if pdb_sequences(source) != {"A": target["chain_sequences"]["A"], "B": sequence}:
        raise ValueError("Submitted design coordinates do not match candidate and target sequences")
    return [f"{a}{i}{b}" for i, a, b in changes]
