"""Discount rules loaded from the rules file."""
import json
from typing import Dict


def load_rules(path: str) -> Dict[str, dict]:
    with open(path) as handle:
        return {rule["id"]: rule for rule in json.load(handle)["rules"]}
