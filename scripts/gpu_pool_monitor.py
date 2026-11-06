"""Sample real GPU utilization on selected hosts until explicitly stopped."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import socket
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from gpu_pool import host_spec, remote


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hosts", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--interval", type=float, default=1.0)
    args = parser.parse_args(argv)
    hosts = [host_spec(name) for name in args.hosts.split(",")]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    stop = threading.Event()
    lock = threading.Lock()

    def sample(host):
        with args.output.open("a", encoding="utf-8") as stream:
            while not stop.is_set():
                started = time.monotonic()
                command = ["nvidia-smi", "--query-gpu=index,utilization.gpu,memory.used",
                           "--format=csv,noheader,nounits"]
                try:
                    result = (subprocess.run(command, capture_output=True, text=True, timeout=15)
                              if host["name"] == socket.gethostname()
                              else remote(host["ip"], command, timeout=20))
                    with lock:
                        for line in result.stdout.strip().splitlines():
                            index, utilization, memory = [int(value.strip()) for value in line.split(",")]
                            stream.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(),
                                                     "host": host["name"], "gpu": index,
                                                     "utilization": utilization, "memory_mb": memory}) + "\n")
                        stream.flush()
                except Exception as exc:
                    with lock:
                        stream.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(),
                                                 "host": host["name"], "error": f"{type(exc).__name__}: {exc}"}) + "\n")
                        stream.flush()
                stop.wait(max(0.1, args.interval - (time.monotonic() - started)))

    with ThreadPoolExecutor(max_workers=len(hosts)) as pool:
        futures = [pool.submit(sample, host) for host in hosts]
        try:
            while not all(future.done() for future in futures):
                time.sleep(1)
        except KeyboardInterrupt:
            stop.set()
        finally:
            stop.set()
            for future in futures:
                future.result()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
