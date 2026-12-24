"""Warehouse feed reader. Reads the lines written by src/export.py."""
import json


def read_quantity(line: str) -> int:
    return json.loads(line)["qty"]
