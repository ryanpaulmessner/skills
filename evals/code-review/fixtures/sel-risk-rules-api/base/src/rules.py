"""Discount rules loaded from the rules file."""
import json
from typing import List


def load_rules(path: str) -> List[dict]:
    with open(path) as handle:
        return json.load(handle)["rules"]
