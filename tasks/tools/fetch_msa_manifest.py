"""Fetch UniRef A3M alignments for sequences named in a JSON manifest.

Generalizes ``fetch_binder_msa.py`` to arbitrary calibration candidates.  The
public ColabFold MMseqs2 endpoint is used from the host; the pipeline container
stays offline.  Outputs are resumable and content-addressed.
"""
import argparse
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(ROOT / "tasks/tools"))
from fetch_binder_msa import save, sha256, split_records  # noqa: E402


def request(url, data=None, timeout=240):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    return urllib.request.urlopen(url, body, timeout=timeout).read()


def entries_from_manifest(manifest, kind):
    if kind == "binder":
        return [(entry["id"], entry["binder_sequence"]) for entry in manifest["entries"]
                if entry.get("panel_target") or not manifest.get("prepared_only", True)]
    found = {}
    for entry in manifest["entries"]:
        if not entry.get("panel_target"):
            continue
        found.setdefault(entry["panel_target"], entry["target_sequence"])
    return [(f"target-{key}", sequence) for key, sequence in sorted(found.items())]


def fetch_batch(output, state, batch, start_id, mode):
    query = {str(start_id + index): [name, sequence]
             for index, (name, sequence) in enumerate(batch)}
    fasta = "".join(f">{query_id}\n{sequence}\n" for query_id, (_, sequence) in query.items())
    ticket = json.loads(request("https://api.colabfold.com/ticket/msa", {"q": fasta, "mode": mode}))
    state["tickets"].append({"query_ids": list(query), "ticket": ticket,
                             "created_at": datetime.now(timezone.utc).isoformat()})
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
    archive = output / f"msa-{ticket_id}.tar.gz"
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
            raise ValueError(f"{name}: UniRef query row does not match the input sequence")
        (output / f"{name}.a3m").write_text(record)
        save(output / f"{name}.json", {
            "id": name,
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
    parser.add_argument("--manifest", type=Path,
                        default=Path("calibration/data/adaptyv-nano-20261018/manifest.json"))
    parser.add_argument("--kind", choices=("binder", "target"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--start-id", type=int, default=801)
    parser.add_argument("--mode", default="uniref", choices=("uniref", "all", "env"))
    parser.add_argument("--adaptyv-targets", nargs="+", help="Only these Adaptyv target names")
    args = parser.parse_args()
    manifest = json.loads((ROOT / args.manifest if not args.manifest.is_absolute() else args.manifest).read_text())
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    if args.adaptyv_targets:
        manifest = dict(manifest)
        manifest["entries"] = [entry for entry in manifest["entries"]
                               if entry["adaptyv_target"] in args.adaptyv_targets]
        manifest["prepared_only"] = False
    entries = entries_from_manifest(manifest, args.kind)
    state_path = output / "state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {
        "created_at": datetime.now(timezone.utc).isoformat(), "tickets": []}
    state.update({"kind": args.kind, "mode": args.mode, "entries": [name for name, _ in entries]})
    save(state_path, state)
    pending = [(name, sequence) for name, sequence in entries if not (output / f"{name}.a3m").exists()]
    for offset in range(0, len(pending), args.batch_size):
        fetch_batch(output, state, pending[offset:offset + args.batch_size], args.start_id + offset, args.mode)
    save(output / "manifest.json", {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "kind": args.kind,
        "source_manifest": str(args.manifest),
        "entries": [{"id": name, "sequence_sha256": sha256(sequence)}
                    for name, sequence in entries],
    })
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
