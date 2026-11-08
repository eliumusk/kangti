"""Campaign-local, verified sequence predictions; design coordinates are never keys."""
from contextlib import contextmanager, ExitStack
import fcntl
from pathlib import Path
import shutil
import time
import uuid

from kernel.utils import digest, file_hash, read_json, write_json


@contextmanager
def locked(directory, keys, cancel=None):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        for key in sorted(set(keys)):
            handle = stack.enter_context((directory / (key + '.lock')).open('a'))
            while True:
                if cancel is not None and cancel.is_set():
                    raise InterruptedError('Cancelled while waiting for shared prediction')
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    time.sleep(.2)
        yield


def read_entry(path):
    """Incomplete writes are misses; committed but corrupt evidence is an error."""
    if not path.is_file():
        return None
    value = read_json(path)
    checksum = value.pop('sha256')
    if digest(value) != checksum:
        raise ValueError(f'Corrupt prediction cache manifest: {path}')
    for entry in value['files'].values():
        artifact = path.parent / entry['path']
        if not artifact.is_file() or file_hash(artifact) != entry['sha256']:
            raise ValueError(f'Corrupt prediction cache artifact: {artifact}')
    return value


def write_entry(path, value):
    write_json(path, value | {'sha256': digest(value)})


def identity(root, cfg, protocol, target, candidate):
    from .predict import prediction_input
    # Canonical name removes candidate/structure IDs. Input embeds the verified
    # MSA contents, both sequences, seeds and templates exactly as sent to AF3.
    return digest({'input': prediction_input(root, protocol, target, candidate),
                   'predictor_config': {k: cfg[k] for k in (
                       'af3_commit', 'af3_script', 'af3_weights', 'af3_python', 'af3_environment')},
                   'protocol': {k: protocol[k] for k in (
                       'num_recycles', 'num_diffusion_samples', 'buckets',
                       'flash_attention_implementation', 'sample_selection')},
                   'adapter_sha256': file_hash(Path(__file__).with_name('predict.py'))})


def predict_batch(root, cfg, protocol, target, jobs, directory, cache, cancel=None, execution=None):
    """Batch only misses; overlapping processes share the same committed prediction."""
    from .predict import predict_batch as execute
    cache = Path(cache)
    keys = {name: identity(root, cfg, protocol, target, candidate) for name, candidate in jobs}
    results = {}
    process = {'elapsed_seconds': 0., 'prediction_executed_this_call': False}
    with locked(cache, keys.values(), cancel):
        entries = {key: read_entry(cache / key / 'prediction.json') for key in set(keys.values())}
        if any(entry is not None and entry.get('cache_key') != key for key, entry in entries.items()):
            raise ValueError('Prediction cache identity does not match the requested sequence/conditions')
        missing = {}
        for name, candidate in jobs:
            if entries[keys[name]] is None:
                missing.setdefault(keys[name], (name, candidate))
        if missing:
            native, process = execute(root, cfg, protocol, target, list(missing.values()), directory,
                                      cancel=cancel, execution=execution)
            process = process | {'prediction_executed_this_call': True}
            for key, (name, _) in missing.items():
                base = cache / key
                if base.exists():
                    shutil.rmtree(base)  # only uncommitted output; a valid manifest was already a hit
                base.mkdir(parents=True, exist_ok=True)
                prediction_id = 'pred-' + uuid.uuid4().hex[:16]
                files = {}
                for kind, source in native[name]['paths'].items():
                    source = Path(source)
                    dest = base / (prediction_id + '-' + kind + source.suffix)
                    shutil.copyfile(source, dest)
                    files[kind] = {'path': dest.name, 'sha256': file_hash(dest)}
                entries[key] = {'prediction_id': prediction_id, 'cache_key': key, 'input_type': 'sequence_only',
                                'files': files, 'ranking': native[name]['ranking'],
                                'prediction_elapsed_seconds': process['elapsed_seconds'],
                                'af3_batch_size': len(missing)}
                write_entry(base / 'prediction.json', entries[key])
        consumed = set()
        for name, _ in jobs:
            key = keys[name]
            entry = entries[key]
            reused = key not in missing or key in consumed
            consumed.add(key)
            results[name] = entry | {
                'paths': {k: cache / key / v['path'] for k, v in entry['files'].items()},
                'prediction_reused': reused,
                'prediction_reused_from': entry['prediction_id'] if reused else None}
    return results, process
