"""Validation checks run on every Gemini response."""
from config import ALLOWED_CATEGORIES, REQUIRED_FIELDS


def _to_number(val):
    """Coerce string-numbers (Gemini returns '200' instead of 200) to int/float."""
    if isinstance(val, bool):
        return None  # bool is a subclass of int in Python; reject explicitly
    if isinstance(val, (int, float)):
        return val
    if isinstance(val, str):
        try:
            f = float(val)
            return int(f) if f.is_integer() else f
        except ValueError:
            return None
    return None


def validate(data) -> tuple:
    """Returns (passed: bool, error: str)."""
    if not isinstance(data, dict):
        return False, "Response was not a JSON object"

    missing = [f for f in REQUIRED_FIELDS if f not in data]
    if missing:
        return False, f"Missing required fields: {missing}"

    if not isinstance(data["category"], str) or data["category"] not in ALLOWED_CATEGORIES:
        return False, f"category {data['category']!r} not in allowed list"

    q = _to_number(data["quantity"])
    if q is None or not isinstance(q, int) or q <= 0:
        return False, f"quantity must be a positive integer, got {data['quantity']!r}"
    data["quantity"] = q

    p = _to_number(data["unit_price"])
    if p is None or not isinstance(p, (int, float)) or p <= 0:
        return False, f"unit_price must be a positive number, got {data['unit_price']!r}"
    data["unit_price"] = float(p)

    return True, "OK"