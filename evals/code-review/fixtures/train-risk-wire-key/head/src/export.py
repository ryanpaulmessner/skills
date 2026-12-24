"""Serialise an order line for the warehouse feed."""
import json


def encode_line(sku: str, qty: int) -> str:
    return json.dumps({"sku": sku, "quantity": qty})
