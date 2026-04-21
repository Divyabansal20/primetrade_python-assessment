from bot.client import BinanceFuturesClient
from bot.logging_config import setup_logger

logger = setup_logger("trading_bot.orders")

def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    stop_price: float = None
) -> dict:
    """
    Place an order on the Binance Futures Testnet.
    """
    endpoint = "/fapi/v1/order"
    
    params = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }
    
    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = "GTC"  # Good Till Cancelled
        
    elif order_type in ["STOP", "TAKE_PROFIT"]:
        params["price"] = price
        params["stopPrice"] = stop_price
        
    elif order_type in ["STOP_MARKET", "TAKE_PROFIT_MARKET"]:
        params["stopPrice"] = stop_price

    logger.info(f"Placing {order_type} {side} order for {quantity} on {symbol}")
    
    response = client.request("POST", endpoint, params)
    
    logger.info(f"Order successfully placed. Order ID: {response.get('orderId')}")
    return response
