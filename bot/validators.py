VALID_SIDES = ("BUY", "SELL")


class ValidationError(ValueError):
    pass


def validate_symbol(symbol):
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol must not be empty (e.g. BTCUSDT).")
    cleaned = symbol.strip().upper()
    if not cleaned.isalnum():
        raise ValidationError(f"Symbol '{symbol}' is invalid; expected something like BTCUSDT.")
    return cleaned


def validate_side(side):
    if not side:
        raise ValidationError("Side is required (BUY or SELL).")
    cleaned = side.strip().upper()
    if cleaned not in VALID_SIDES:
        raise ValidationError(f"Side must be one of {VALID_SIDES}, got '{side}'.")
    return cleaned


def validate_quantity(quantity):
    try:
        value = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity '{quantity}' is not a number.")
    if value <= 0:
        raise ValidationError(f"Quantity must be greater than 0, got {value}.")
    return value


def validate_price(price, field="price"):
    if price is None:
        raise ValidationError(f"A {field} is required for this order type.")
    try:
        value = float(price)
    except (TypeError, ValueError):
        raise ValidationError(f"{field.capitalize()} '{price}' is not a number.")
    if value <= 0:
        raise ValidationError(f"{field.capitalize()} must be greater than 0, got {value}.")
    return value
