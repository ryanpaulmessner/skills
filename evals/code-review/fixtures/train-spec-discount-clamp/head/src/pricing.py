"""Price helpers."""


def line_total(unit_cents: int, quantity: int) -> int:
    return unit_cents * quantity


def apply_discount(price_cents: int, percent: int) -> int:
    return price_cents * (100 - percent) // 100
