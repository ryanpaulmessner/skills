"""Apply the loaded rules to an order."""
from src.rules import load_rules


def applicable(path: str, order_total: int) -> list:
    return [rule for rule in load_rules(path) if rule["min_total"] <= order_total]
