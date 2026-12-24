"""Poll the job state file written by src/state.py."""
import json


def read_state(path: str) -> dict:
    with open(path) as handle:
        return json.load(handle)
