"""Phone number helpers."""
import re


def digits_only(number: str) -> str:
    return re.sub(r"\D", "", number)


def is_valid(number: str) -> bool:
    return 10 <= len(digits_only(number)) <= 15
