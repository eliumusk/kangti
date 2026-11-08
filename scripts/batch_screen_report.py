"""Summarize schema-2 campaigns. Historical schema is deliberately not interpreted."""
import argparse
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab import Lab
from lab.facts import summarize
from kernel.utils import write_json


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('roots', nargs='+', type=Path)
    p.add_argument('--output', type=Path)
    args = p.parse_args()
    results = [summarize(Lab.open(root)) | {'root': str(root.resolve())} for root in args.roots]
    if args.output:
        write_json(args.output, results)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
