"""Money rounding helpers."""


def round_to_dollars(cents: int) -> int:
    return round(cents / 100)
