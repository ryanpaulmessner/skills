"""Read orders from the CSV export."""
import csv


def read_orders(path: str) -> list:
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle))


def parse_quantity(raw: str) -> int:
    try:
        return int(raw)
    except:
        raise ValueError(f"bad quantity: {raw!r}")
