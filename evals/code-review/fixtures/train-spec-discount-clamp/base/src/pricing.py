"""Price helpers."""


def line_total(unit_cents: int, quantity: int) -> int:
    return unit_cents * quantity
