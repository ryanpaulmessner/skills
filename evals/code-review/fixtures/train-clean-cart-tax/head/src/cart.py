"""Cart lines are (sku, unit_cents, quantity) tuples."""
from typing import List, Tuple

Line = Tuple[str, int, int]


def subtotal(lines: List[Line]) -> int:
    return sum(unit * qty for _, unit, qty in lines)


def total_with_tax(lines: List[Line], tax_basis_points: int) -> int:
    base = subtotal(lines)
    return base + base * tax_basis_points // 10000
