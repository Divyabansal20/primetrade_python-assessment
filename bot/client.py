import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
from bot.exceptions import APIError
from bot.logging_config import setup_logger

logger = setup_logger("trading_bot.client")

class BinanceFuturesClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })

    def _generate_signature(self, query_string: str) -> str:
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def request(self, method: str, endpoint: str, params: dict = None) -> dict:
        if params is None:
            params = {}

        # Remove None values
        params = {k: v for k, v in params.items() if v is not None}

        # Add timestamp
        params["timestamp"] = int(time.time() * 1000)
        
        # Prepare URL encoded string
        query_string = urlencode(params)
        signature = self._generate_signature(query_string)
        
        # Final payload
        payload = f"{query_string}&signature={signature}"
        url = f"{self.BASE_URL}{endpoint}"

        logger.debug(f"API Request: {method} {url} | Payload: {payload}")

        try:
            if method == "GET":
                response = self.session.get(f"{url}?{payload}")
            elif method == "POST":
                response = self.session.post(url, data=payload)
            elif method == "DELETE":
                response = self.session.delete(url, data=payload)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error during request: {str(e)}")
            raise APIError(f"Network error: {str(e)}")

        logger.debug(f"API Response [{response.status_code}]: {response.text}")

        try:
            data = response.json()
        except ValueError:
            logger.error(f"Failed to parse JSON response: {response.text}")
            raise APIError("Invalid response from API", status_code=response.status_code)

        if response.status_code >= 400:
            msg = data.get("msg", "Unknown error")
            code = data.get("code", "Unknown code")
            logger.error(f"API Error ({code}): {msg}")
            raise APIError(f"API Error ({code}): {msg}", status_code=response.status_code, response=data)

        return data
        
    def ping(self):
        """Test connectivity."""
        url = f"{self.BASE_URL}/fapi/v1/ping"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
