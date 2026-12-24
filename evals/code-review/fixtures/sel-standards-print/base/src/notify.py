"""Send order notifications."""
import logging

log = logging.getLogger(__name__)


def format_message(order_id: str, status: str) -> str:
    return f"Order {order_id} is {status}"
