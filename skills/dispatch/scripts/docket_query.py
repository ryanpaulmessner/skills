"""Read optional docket commands. Only an unknown command means legacy docket."""
import json
import os
from pathlib import Path
import subprocess


def config_path():
    paths = query('guard', 'paths')
    if paths is None or 'config' not in paths:
        # Legacy docket used the XDG default.
        return Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'docket/config.toml'
    config = paths['config']
    if not isinstance(config, str) or not Path(config).is_absolute():
        raise ValueError('invalid docket guard config path')
    return Path(config)


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate JSON key')
    return obj


def query(*args):
    return result(*args)[1]


def result(*args, allowed=(0,)):
    command = ['docket', *args, '--json']
    proc = subprocess.run(command, capture_output=True, text=True, timeout=30)
    if proc.returncode == 2 and proc.stderr.startswith('error: unknown command'):
        return proc.returncode, None
    if proc.returncode not in allowed or (proc.returncode and not proc.stdout.strip()):
        raise ValueError(proc.stderr.strip() or f"{' '.join(command)} exited {proc.returncode}")
    data = json.loads(proc.stdout, object_pairs_hook=unique_keys)
    if not isinstance(data, dict):
        raise ValueError(f"invalid {' '.join(command)} result")
    return proc.returncode, data
