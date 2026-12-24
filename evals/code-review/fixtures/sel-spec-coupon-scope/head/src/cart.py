"""Cart lines are (sku, unit_cents, quantity) tuples."""
from typing import List, Tuple

Line = Tuple[str, int, int]


def subtotal(lines: List[Line]) -> int:
    return sum(unit * qty for _, unit, qty in lines)


def remove_item(lines: List[Line], sku: str) -> List[Line]:
    for index, line in enumerate(lines):
        if line[0] == sku:
            return lines[:index] + lines[index + 1:]
    return list(lines)


def apply_coupon(lines: List[Line], code: str) -> List[Line]:
    if code == "WELCOME10":
        return [(sku, unit * 9 // 10, qty) for sku, unit, qty in lines]
    return list(lines)
