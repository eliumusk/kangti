"""Fetch and freeze UniRef A3M alignments for calibration binder sequences.

This is calibration-only input preparation. It never writes into ``targets/`` and
never runs a predictor. The public ColabFold MMseqs2 endpoint is used because the
host has network access while the pipeline container deliberately does not.
"""
import argparse
import hashlib
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[2]
TRUE_SEED_KINDS = {
    "experimental_cognate_complex",
    "experimental_cognate_single_domain_complex",
    "predicted_complex_measured_binder",
    "cognate_vhh_pose_transferred",
    "cognate_vhh_on_cropped_domain",
}


def sha256(value):
    if isinstance(value, str):
        value = value.encode()
    return hashlib.sha256(value).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def request(url, data=None, timeout=180):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    return urllib.request.urlopen(url, body, timeout=timeout).read()


def targets():
    found = []
    for provenance in sorted((ROOT / "targets").glob("*/provenance.json")):
        kind = json.loads(provenance.read_text()).get("seed_kind")
        if kind not in TRUE_SEED_KINDS:
            continue
        name = provenance.parent.name
        target = json.loads((provenance.parent / "target.json").read_text())["targets"][0]
        sequence = target.get("seed_binder_sequence")
        if not isinstance(sequence, str) or not sequence:
            raise ValueError(f"{name}: no seed binder sequence")
        found.append((name, sequence, kind))
    return found


def split_records(text):
    records = {}
    for raw in text.split("\x00"):
        raw = raw.strip()
        if not raw:
            continue
        header = raw.splitlines()[0].strip()
        records[header.split()[0]] = raw + "\n"
    return records


def fetch_batch(output, state, batch, start_id, mode):
    query = {str(start_id + index): [name, sequence]
             for index, (name, sequence, _) in enumerate(batch)}
    fasta = "".join(f">{query_id}\n{sequence}\n" for query_id, (_, sequence) in query.items())
    ticket = json.loads(request("https://api.colabfold.com/ticket/msa", {"q": fasta, "mode": mode}))
    state["tickets"].append({"query_ids": list(query), "ticket": ticket, "created_at": datetime.now(timezone.utc).isoformat()})
    save(output / "state.json", state)
    ticket_id = ticket["id"]
    polls = []
    while True:
        poll = json.loads(request(f"https://api.colabfold.com/ticket/{ticket_id}"))
        polls.append({**poll, "at": datetime.now(timezone.utc).isoformat()})
        state["tickets"][-1]["polls"] = polls
        save(output / "state.json", state)
        print(f"ticket {ticket_id}: {poll.get('status')}", flush=True)
        if poll.get("status") == "COMPLETE":
            break
        if poll.get("status") in ("ERROR", "MAINTENANCE", "UNKNOWN"):
            raise RuntimeError(poll)
        time.sleep(20)
    archive = output / f"binder-msa-{ticket_id}.tar.gz"
    if not archive.exists():
        archive.write_bytes(request(f"https://api.colabfold.com/result/download/{ticket_id}"))
    with tarfile.open(archive, "r:gz") as tar:
        member = next(item for item in tar.getmembers() if item.name.endswith("uniref.a3m"))
        records = split_records(tar.extractfile(member).read().decode())
    archive_hash = sha256(archive.read_bytes())
    for query_id, (name, sequence) in query.items():
        record = records.get(">" + query_id)
        if record is None:
            raise ValueError(f"{name}: missing UniRef record for query {query_id}")
        rows = []
        for line in record.splitlines():
            if line.startswith(">"):
                rows.append("")
            elif line.strip() and rows:
                rows[-1] += line.strip()
            elif line.strip():
                raise ValueError(f"{name}: A3M without a header")
        if not rows or rows[0] != sequence:
            raise ValueError(f"{name}: UniRef query row does not match the seed binder")
        path = output / f"{name}.a3m"
        path.write_text(record)
        save(output / f"{name}.json", {
            "target": name,
            "sequence_sha256": sha256(sequence),
            "rows": len(rows),
            "unique_aligned_rows": len(set(rows)),
            "sha256": sha256(record),
            "archive_file": archive.name,
            "archive_sha256": archive_hash,
            "service": "ColabFold public MMseqs2 API",
            "mode": mode,
            "source_query": int(query_id),
            "transformation": "select matching NUL-delimited UniRef A3M record",
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
        })
        print(f"{name}: {len(rows)} rows", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("calibration/data/binder-msa-20261018"))
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--start-id", type=int, default=201)
    parser.add_argument("--mode", default="uniref", choices=("uniref", "all", "env"))
    args = parser.parse_args()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    entries = targets()
    state = json.loads((output / "state.json").read_text()) if (output / "state.json").exists() else {
        "created_at": datetime.now(timezone.utc).isoformat(), "tickets": []}
    state["targets"] = [name for name, _, _ in entries]
    state["mode"] = args.mode
    save(output / "state.json", state)
    pending = [entry for entry in entries if not (output / f"{entry[0]}.a3m").exists()]
    for offset in range(0, len(pending), args.batch_size):
        batch = pending[offset:offset + args.batch_size]
        fetch_batch(output, state, batch, args.start_id + offset, args.mode)
    save(output / "manifest.json", {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "targets": [name for name, _, _ in entries],
        "seed_kinds": {name: kind for name, _, kind in entries},
        "mode": args.mode,
    })
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
