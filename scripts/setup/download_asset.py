"""Resumable, bounded parallel HTTP ranges for large public model dependencies."""
import argparse
import concurrent.futures
import hashlib
import json
import shutil
import time
import urllib.request
from pathlib import Path


def download(url, output, size, workers=12, chunk_size=4 * 1024 * 1024):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    parts = output.with_name(output.name + ".chunks")
    parts.mkdir(exist_ok=True)
    if not output.exists():
        def part(index):
            start, end = index * chunk_size, min(size, (index + 1) * chunk_size) - 1
            path = parts / f"{index:05d}"
            if path.exists() and path.stat().st_size == end - start + 1:
                return
            for attempt in range(4):
                try:
                    request = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}"})
                    with urllib.request.urlopen(request, timeout=30) as response:
                        if response.status != 206 or response.headers.get("Content-Range") != f"bytes {start}-{end}/{size}":
                            raise ValueError("Server did not honor requested HTTP byte range")
                        temp = path.with_suffix(".part")
                        with temp.open("wb") as stream:
                            shutil.copyfileobj(response, stream, length=256 * 1024)
                    if temp.stat().st_size != end - start + 1:
                        raise ValueError("Incomplete byte range")
                    temp.replace(path)
                    return
                except Exception:
                    if attempt == 3:
                        raise
                    time.sleep(1 + attempt)
        count = (size + chunk_size - 1) // chunk_size
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(part, i) for i in range(count)]
            for done, future in enumerate(concurrent.futures.as_completed(futures), 1):
                future.result()
                if done % 16 == 0 or done == count:
                    print(f"{output.name}: {done}/{count} chunks", flush=True)
        temp = output.with_name(output.name + ".assembled")
        with temp.open("wb") as stream:
            for index in range(count):
                with (parts / f"{index:05d}").open("rb") as source:
                    shutil.copyfileobj(source, stream, length=1024 * 1024)
        temp.replace(output)
    if output.stat().st_size != size:
        raise ValueError("Downloaded asset has the wrong size")
    checksum = hashlib.sha256()
    with output.open("rb") as source:
        for chunk in iter(lambda: source.read(8 * 1024 * 1024), b""):
            checksum.update(chunk)
    record = {"url": url, "bytes": size, "sha256": checksum.hexdigest()}
    output.with_name(output.name + ".source.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--bytes", type=int, required=True)
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()
    download(args.url, args.output, args.bytes, args.workers)
