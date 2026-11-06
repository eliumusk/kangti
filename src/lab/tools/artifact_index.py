"""Publish explicit output files on the producing host, then verify by pathname.

Shared filesystems may cache directory listings on another host after a worker
has finished. A receipt avoids rediscovering outputs with a stale glob. It also
detects missing/truncated/corrupt files before registering scientific objects.
"""
import argparse
import hashlib
import json
from pathlib import Path
import os
import subprocess


def publishing_command(repo, directory, argv, patterns):
    command=[str(Path(repo)/'assets/envs/biology/bin/python'),str(Path(__file__).resolve()),
             '--root',str(directory),'--output',str(Path(directory)/'artifact-index.json')]
    for pattern in patterns:command += ['--glob',pattern]
    return command+['--run',*map(str,argv)]


def checksum(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def publish(root, patterns, destination):
    root=Path(root).resolve()
    files=[]
    paths=sorted({p for pattern in patterns for p in root.glob(pattern) if p.is_file()})
    for path in paths:
        path=path.resolve()
        if not path.is_relative_to(root):
            raise ValueError('Artifact publication must stay inside the output directory')
        files.append({'path':str(path.relative_to(root)),'size':path.stat().st_size,'sha256':checksum(path)})
    destination=Path(destination)
    temporary=destination.with_suffix(destination.suffix+'.tmp')
    with temporary.open('w') as stream:
        json.dump({'version':1,'files':files},stream)
        stream.flush();os.fsync(stream.fileno())
    temporary.replace(destination)


def published_files(root, index):
    root=Path(root).resolve()
    receipt=json.loads(Path(index).read_text())
    if receipt.get('version')!=1:
        raise ValueError('Unsupported artifact index')
    paths=[]
    for item in receipt['files']:
        path=(root/item['path']).resolve()
        if not path.is_relative_to(root):
            raise ValueError('Published artifact escapes its output directory')
        # Open the named file directly; do not trust another host's cached
        # directory listing as evidence that an output was never produced.
        if path.stat().st_size!=item['size'] or checksum(path)!=item['sha256']:
            raise RuntimeError(f'Published artifact failed integrity verification: {item["path"]}')
        paths.append(path)
    return paths


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--glob',action='append',required=True)
    parser.add_argument('--run',nargs=argparse.REMAINDER)
    args=parser.parse_args()
    if args.run:
        result=subprocess.run(args.run)
        if result.returncode:
            raise SystemExit(result.returncode)
    publish(args.root,args.glob,args.output)
