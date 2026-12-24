"""Persist the job state file that the reader process polls."""
import json


def save_state(path: str, state: dict) -> None:
    with open(path, "w") as handle:
        json.dump(state, handle)
