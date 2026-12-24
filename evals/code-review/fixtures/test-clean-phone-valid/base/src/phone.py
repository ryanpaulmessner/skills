"""Phone number helpers."""
import re


def digits_only(number: str) -> str:
    return re.sub(r"\D", "", number)
