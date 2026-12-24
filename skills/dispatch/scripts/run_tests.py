#!/usr/bin/env python3
"""Run a folder's test modules in parallel: one `python -m unittest <module>` per module.

Replaces `python -m unittest discover -s <folder>` as the dispatch suite gate. Modules are
discovered with unittest's default pattern (test*.py, not recursive). Each runs in its own
process in the folder, so tests see the same import path as discovery. Parallel jobs default
to a quarter of the cores, the house cap for a machine shared with other builds.

A module still running after its timeout is killed with its whole process group and fails
the run by name. The default is generous enough for test_closeout under load.

Usage: run_tests.py [-s FOLDER] [-j JOBS] [--timeout SECONDS]
"""
import argparse
import os
import re
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAN = re.compile(r'^Ran (\d+) tests? in ', re.MULTILINE)
DEFAULT_TIMEOUT = 1800  # seconds per module


def default_jobs(cpus):
    return max(1, (cpus or 1) // 4)


def modules(start):
    """Largest files first: the slow modules start early and the short ones fill the gaps."""
    files = [path for path in Path(start).glob('test*.py') if path.is_file()]
    return [path.stem for path in sorted(files, key=lambda path: (-path.stat().st_size, path.name))]


def run_module(start, name, timeout):
    """Return (name, exit code, output); the exit code is None when the module timed out."""
    proc = subprocess.Popen([sys.executable, '-m', 'unittest', name], cwd=start,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            start_new_session=True)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)  # the module's own children must not outlive it
        except ProcessLookupError:
            pass
        except PermissionError:
            if sys.platform != 'darwin':  # macOS: the group holds only exited, uncollected processes
                raise
        out, err = proc.communicate()
        return name, None, out + err + f'\n{name}: timed out after {timeout:g}s\n'
    return name, proc.returncode, out + err


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('-s', '--start', default='.', help='folder holding the test*.py modules')
    parser.add_argument('-j', '--jobs', type=int, default=default_jobs(os.cpu_count()),
                        help='parallel test processes (default: a quarter of the cores)')
    parser.add_argument('--timeout', type=float, default=DEFAULT_TIMEOUT,
                        help=f'seconds per module before it is killed and fails (default: {DEFAULT_TIMEOUT})')
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error('--jobs must be at least 1')
    if not args.timeout > 0:
        parser.error('--timeout must be a positive number of seconds')
    names = modules(args.start)
    if not names:
        print(f'no test modules in {args.start}', file=sys.stderr)
        return 1
    began = time.monotonic()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(lambda name: run_module(args.start, name, args.timeout), names))
    seconds = time.monotonic() - began
    failed = [(name, output) for name, code, output in results if code != 0]
    for name, output in failed:
        print(f'===== {name} =====')
        print(output.rstrip())
    ran = sum(int(count) for _, _, output in results for count in RAN.findall(output))
    print(f'Ran {ran} tests in {seconds:.1f}s across {len(names)} modules, {args.jobs} jobs')
    if failed:
        print('FAILED: ' + ', '.join(name for name, _ in failed))
        return 1
    print('OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
