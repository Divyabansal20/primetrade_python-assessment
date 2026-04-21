class TradingBotError(Exception):
    """Base exception for all trading bot errors."""
    pass

class ConfigurationError(TradingBotError):
    """Error raised when configuration is missing or invalid."""
    pass

class APIError(TradingBotError):
    """Error raised when the Binance API returns an error."""
    def __init__(self, message: str, status_code: int = None, response: dict = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response

class ValidationError(TradingBotError):
    """Error raised when user input validation fails."""
    pass
