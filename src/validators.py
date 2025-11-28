
from typing import Any, Dict, Tuple, Optional


class ValidationError(Exception):
    """Custom exception used for validation errors."""

    def __init__(self, message: str, field: Optional[str] = None) -> None:
        super().__init__(message)
        self.message = message
        self.field = field


def validate_item_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate incoming JSON for an item.

    Expected schema:
    {
      "name": str, non-empty
      "quantity": int, >= 1
      "price": float, >= 0.0
    }
    """
    if not isinstance(payload, dict):
        raise ValidationError("Invalid JSON object.")

    # name
    name = payload.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValidationError("'name' must be a non-empty string.", field="name")

    # quantity
    quantity = payload.get("quantity")
    if not isinstance(quantity, int) or quantity < 1:
        raise ValidationError("'quantity' must be an integer >= 1.", field="quantity")

    # price
    price = payload.get("price")
    if not isinstance(price, (int, float)) or float(price) < 0.0:
        raise ValidationError("'price' must be a number >= 0.", field="price")

    return {
        "name": name.strip(),
        "quantity": int(quantity),
        "price": float(price),
    }
