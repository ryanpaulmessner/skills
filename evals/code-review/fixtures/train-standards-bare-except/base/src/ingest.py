"""Read orders from the CSV export."""
import csv


def read_orders(path: str) -> list:
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle))
