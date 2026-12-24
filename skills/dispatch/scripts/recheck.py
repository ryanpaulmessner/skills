#!/usr/bin/env python3
"""Wake a repo's coordinator once when held or waiting Go work clears."""
import argparse
from datetime import datetime, timedelta, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_fallback

CATEGORIES = ('ready_to_resume', 'stale_holds', 'unclaimed')
DEFAULT_INTERVAL = 900.0
DEFAULT_POLL_STEP = 5.0
MAX_FAILED_PASSES = 3  # consecutive passes where every repo read failed
# go-state marks a hold whose ask docket already settled with one of these flags.
READY_FLAGS = ('pull_request_approved', 'question_answered', 'step_done')


def xdg_state_base():
    xdg = Path(os.getenv('XDG_STATE_HOME', ''))
    return xdg if xdg.is_absolute() else Path.home() / '.local/state'


def default_state_dir():
    return xdg_state_base() / 'dispatch' / 'recheck'


def limited_path():
    return xdg_state_base() / 'dispatch' / 'limited.json'


def limited_signature():
    try:
        st = limited_path().stat()
    except FileNotFoundError:
        return None
    except OSError:
        return None
    return (st.st_ino, st.st_mtime_ns, st.st_size)


def clean_env():
    return {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}


def read_json(command, *, cwd, allowed=(0,)):
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True, timeout=30, env=clean_env())
    if result.returncode not in allowed:
        detail = result.stderr.strip() or f"{' '.join(command)} exited {result.returncode}"
        raise ValueError(detail)
    return json.loads(result.stdout)


def coordinator_address(routes, repo):
    if not isinstance(routes, dict):
        raise ValueError('docket coordinator did not return a JSON object')
    route = routes.get(str(repo))
    if route is None:
        target = Path(repo).resolve()
        for key, value in routes.items():
            if Path(key).is_absolute() and Path(key).resolve() == target:
                route = value
                break
    if not isinstance(route, dict) or route.get('source') == 'parked':
        return None
    if isinstance(route.get('address'), str) and route['address']:
        return route['address']
    if route.get('source') == 'covered' and isinstance(route.get('global_address'), str) and route['global_address']:
        return route['global_address']
    return None


def live_repos(routes):
    repos = []
    for raw_path, route in sorted(routes.items()):
        path = Path(raw_path)
        if not path.is_absolute():
            continue
        if coordinator_address(routes, raw_path) and path.is_dir():
            repos.append(path.resolve())
    return repos


def state_key(repo):
    return hashlib.sha256(os.fsencode(str(repo))).hexdigest()


def load_saved(path):
    try:
        data = json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return None
    return data if isinstance(data, dict) else None


def save_atomic(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        staging = Path(tmp) / path.name
        staging.write_text(json.dumps(payload, indent=2) + '\n')
        staging.replace(path)


def pairs(items):
    return {(cat, tid) for cat in CATEGORIES for tid in items.get(cat, ())}


def format_line(items):
    parts = [f"{cat} {' '.join(items[cat])}" for cat in CATEGORIES if items.get(cat)]
    return f"[dispatch] recheck: {'; '.join(parts)}" if parts else None


def parse_future_reset(value, now):
    if not isinstance(value, str) or not value:
        return None
    try:
        stamp = model_fallback.timestamp(value)
    except ValueError:
        return None
    return stamp if stamp > now else None


def compute_next_wake(limit_holds, interval, now=None):
    now = now or datetime.now(timezone.utc)
    candidates = []
    for row in limit_holds:
        if not isinstance(row, dict):
            continue
        stamp = parse_future_reset(row.get('until'), now)
        if stamp is None and isinstance(row.get('reason'), str):
            extracted = model_fallback.reset_time(row['reason'])
            stamp = parse_future_reset(extracted, now)
        if stamp is not None:
            candidates.append(stamp)
    try:
        marks = model_fallback.limits()
    except (OSError, ValueError):
        marks = {}
    for mark in marks.values():
        if isinstance(mark, dict):
            stamp = parse_future_reset(mark.get('until'), now)
            if stamp is not None:
                candidates.append(stamp)

    fallback_wake = now + timedelta(seconds=interval)
    if not candidates:
        return fallback_wake
    earliest = min(candidates) + timedelta(seconds=1)
    earliest = max(earliest, now + timedelta(seconds=1))
    return min(fallback_wake, earliest)


def valid_id(value):
    return isinstance(value, str) and bool(value) and not any(ch.isspace() for ch in value)


def check_repo(repo, *, go_state, state_dir, routes=None):
    state = read_json([sys.executable, '-E', '-s', '-B', str(go_state)], cwd=repo, allowed=(0, 3, 4))
    if not isinstance(state, dict):
        raise ValueError('go-state did not return a JSON object')
    ready_rows = read_json(['docket', 'ready', '--go', '--json'], cwd=repo)
    if not isinstance(ready_rows, list):
        raise ValueError('docket ready --go did not return a list')

    # A settled hold is ready to resume, not stale.
    settled = {
        row['id'] for row in state.get('stale_holds', ())
        if isinstance(row, dict) and valid_id(row.get('id')) and any(row.get(flag) for flag in READY_FLAGS)
    }
    ready_to_resume = sorted(settled | {
        row['id'] for row in state.get('ready_to_resume', ())
        if isinstance(row, dict) and valid_id(row.get('id'))
    })
    ready_set = set(ready_to_resume)
    stale_holds = sorted({
        row['id'] for row in state.get('stale_holds', ())
        if isinstance(row, dict) and valid_id(row.get('id'))
        and row['id'] not in ready_set and not row.get('limit_cleared')
    })
    covered = ready_set | set(stale_holds)
    unclaimed = sorted({
        row['id'] for row in ready_rows
        if isinstance(row, dict) and row.get('pickup') == 'unclaimed'
        and valid_id(row.get('id')) and row['id'] not in covered
    })
    current = {'ready_to_resume': ready_to_resume, 'stale_holds': stale_holds, 'unclaimed': unclaimed}
    curr_pairs = pairs(current)
    limit_holds = state.get('limit_holds', [])
    if not isinstance(limit_holds, list):
        limit_holds = []

    key = state_key(repo)
    state_dir.mkdir(parents=True, exist_ok=True)
    state_path = state_dir / f'{key}.json'
    lock_path = state_dir / f'{key}.lock'

    with lock_path.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not curr_pairs:
            state_path.unlink(missing_ok=True)
            return {'repo': str(repo), 'sent': False, 'line': None, 'limit_holds': limit_holds}
        if routes is None:
            routes = read_json(['docket', 'coordinator', '--json'], cwd=repo)
        address = coordinator_address(routes, repo)
        if not address:
            return {'repo': str(repo), 'sent': False, 'line': None, 'limit_holds': limit_holds}
        saved = load_saved(state_path)
        prev_pairs = (pairs(saved.get('announced', {}))
                      if saved and saved.get('coordinator') == address and isinstance(saved.get('announced'), dict)
                      else set())
        sent = False
        line = format_line(current)
        if curr_pairs - prev_pairs:
            result = subprocess.run(['hc', 'send', address, line], cwd=repo, text=True,
                                    capture_output=True, timeout=30, env=clean_env())
            if result.returncode:
                raise ValueError(result.stderr.strip() or f'hc send exited {result.returncode}')
            save_atomic(state_path, {
                'repo': str(repo),
                'coordinator': address,
                'announced': current,
                'line': line,
                'at': datetime.now(timezone.utc).isoformat(),
            })
            sent = True
        elif curr_pairs != prev_pairs:
            save_atomic(state_path, {
                'repo': str(repo),
                'coordinator': address,
                'announced': current,
                'line': line,
                'at': datetime.now(timezone.utc).isoformat(),
            })
    return {'repo': str(repo), 'coordinator': address, 'sent': sent, 'line': line if sent else None,
            'limit_holds': limit_holds}


def run_pass(*, repo, all_repos, go_state, state_dir, interval):
    """Return (summary, exit code, ok repo count, error lines)."""
    results = []
    errors = []
    all_limit_holds = []
    had_error = False

    if all_repos:
        probe_cwd = (repo or Path.cwd()).expanduser().resolve()
        try:
            routes = read_json(['docket', 'coordinator', '--json'], cwd=probe_cwd)
            if not isinstance(routes, dict):
                raise ValueError('docket coordinator did not return a JSON object')
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            print(f'recheck: {exc}', file=sys.stderr)
            return None, 1, 0, [str(exc)]
        targets = live_repos(routes)
    else:
        routes = None
        targets = [(repo or Path.cwd()).expanduser().resolve()]

    for target in targets:
        try:
            res = check_repo(target, go_state=go_state, state_dir=state_dir, routes=routes)
            all_limit_holds.extend(res.pop('limit_holds', ()))
            results.append(res)
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            print(f'recheck: {target}: {exc}', file=sys.stderr)
            errors.append(f'{target}: {exc}')
            had_error = True

    next_wake = compute_next_wake(all_limit_holds, interval)
    summary = {
        'checked': results,
        'next_wake': next_wake.isoformat(),
    }
    return summary, (1 if had_error else 0), len(results), errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=None, help='repo main checkout to check (default: cwd)')
    parser.add_argument('--all', action='store_true', dest='all_repos',
                        help='check all non-parked repos with a live coordinator')
    parser.add_argument('--watch', action='store_true',
                        help='stay running, waking at the earliest limit reset or --interval')
    parser.add_argument('--interval', type=float, default=DEFAULT_INTERVAL,
                        help='fallback interval in seconds (default: 900)')
    parser.add_argument('--poll-step', type=float, default=DEFAULT_POLL_STEP,
                        help=argparse.SUPPRESS)
    parser.add_argument('--go-state', type=Path, default=Path(__file__).resolve().with_name('go-state.py'))
    parser.add_argument('--state-dir', type=Path, default=None)
    parser.add_argument('--quiet', action='store_true', help='suppress JSON stdout summary')
    args = parser.parse_args(argv)

    if args.interval <= 0:
        parser.error('--interval must be positive')
    if args.poll_step <= 0:
        parser.error('--poll-step must be positive')

    state_dir = (args.state_dir or default_state_dir()).expanduser()

    if not args.watch:
        summary, code, _, _ = run_pass(
            repo=args.repo, all_repos=args.all_repos, go_state=args.go_state,
            state_dir=state_dir, interval=args.interval,
        )
        if summary is not None and not args.quiet:
            print(json.dumps(summary, indent=2))
        return code

    stop = {'flag': False}
    wake_now = {'flag': False}

    # Handlers write to a pipe so the wait below returns at once; a write is
    # signal-safe, unlike taking a lock inside threading.Event.set().
    wake_r, wake_w = os.pipe()
    os.set_blocking(wake_r, False)
    os.set_blocking(wake_w, False)

    def poke():
        try:
            os.write(wake_w, b'x')
        except OSError:
            pass

    def handle_stop(signum, frame):
        stop['flag'] = True
        poke()

    def handle_hup(signum, frame):
        wake_now['flag'] = True
        poke()

    signal.signal(signal.SIGTERM, handle_stop)
    signal.signal(signal.SIGINT, handle_stop)
    if hasattr(signal, 'SIGHUP'):
        signal.signal(signal.SIGHUP, handle_hup)

    failed_passes = 0
    while not stop['flag']:
        wake_now['flag'] = False
        before_sig = limited_signature()
        summary, _, ok, errors = run_pass(
            repo=args.repo, all_repos=args.all_repos, go_state=args.go_state,
            state_dir=state_dir, interval=args.interval,
        )
        print(f'recheck: pass read {ok} ok, {len(errors)} failed', file=sys.stderr, flush=True)
        failed_passes = failed_passes + 1 if errors and not ok else 0
        if failed_passes >= MAX_FAILED_PASSES:
            last = ' '.join(errors[-1].split())
            print(f'recheck: exiting after {failed_passes} consecutive failed passes: {last}',
                  file=sys.stderr, flush=True)
            return 1
        if summary is not None:
            target = model_fallback.timestamp(summary['next_wake'])
        else:
            target = datetime.now(timezone.utc) + timedelta(seconds=args.interval)

        while not stop['flag'] and not wake_now['flag']:
            remaining = (target - datetime.now(timezone.utc)).total_seconds()
            if remaining <= 0:
                break
            if limited_signature() != before_sig:
                break
            select.select([wake_r], [], [], min(remaining, args.poll_step))
            try:
                os.read(wake_r, 4096)
            except OSError:
                pass

    return 0


if __name__ == '__main__':
    sys.exit(main())
