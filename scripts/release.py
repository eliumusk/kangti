"""Source packaging, isolated installation and explicit activation."""
import argparse
from pathlib import Path
from kangti.runtime.releases import package, install, activate


def main():
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="command", required=True)
    p = subs.add_parser("package"); p.add_argument("--output", required=True)
    p = subs.add_parser("install"); p.add_argument("--project", required=True); p.add_argument("--archive", required=True)
    p = subs.add_parser("activate"); p.add_argument("--project", required=True); p.add_argument("--release", required=True)
    args = parser.parse_args()
    if args.command == "package":
        print(package(Path(__file__).resolve().parents[1], args.output)["commit"])
    elif args.command == "install":
        print(install(args.project, args.archive))
    else:
        print(activate(args.project, args.release))


if __name__ == "__main__":
    main()
