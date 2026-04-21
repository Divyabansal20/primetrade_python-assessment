from bot.exceptions import ValidationError

def validate_symbol(symbol: str) -> str:
    """Validate and format the trading symbol."""
    if not symbol or len(symbol) < 3:
        raise ValidationError("Invalid symbol format. Example: BTCUSDT")
    return symbol.upper()

def validate_side(side: str) -> str:
    """Validate trading side."""
    side = side.upper()
    if side not in ["BUY", "SELL"]:
        raise ValidationError("Side must be BUY or SELL")
    return side

def validate_order_type(order_type: str) -> str:
    """Validate order type."""
    order_type = order_type.upper()
    valid_types = ["MARKET", "LIMIT", "STOP", "STOP_MARKET", "TAKE_PROFIT", "TAKE_PROFIT_MARKET"]
    if order_type not in valid_types:
        raise ValidationError(f"Order type must be one of: {', '.join(valid_types)}")
    return order_type

def validate_quantity(quantity: float) -> float:
    """Validate quantity."""
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than 0")
    return quantity

def validate_price(price: float, order_type: str) -> float:
    """Validate price if required."""
    if order_type in ["LIMIT", "STOP", "TAKE_PROFIT"]:
        if price is None or price <= 0:
            raise ValidationError(f"A valid positive price is required for {order_type} orders")
    return price
