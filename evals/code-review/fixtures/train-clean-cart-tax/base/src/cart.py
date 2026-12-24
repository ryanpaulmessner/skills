"""Cart lines are (sku, unit_cents, quantity) tuples."""
from typing import List, Tuple

Line = Tuple[str, int, int]


def subtotal(lines: List[Line]) -> int:
    return sum(unit * qty for _, unit, qty in lines)
