# Binance Futures Testnet Trading Bot

A simplified, robust Python CLI application to place orders on the Binance Futures Testnet (USDT-M) using direct REST API calls.

## Features

- **Direct REST calls:** Implementation of HMAC SHA256 signature and API interactions without a heavy wrapper library.
- **Robust CLI:** Built with `Typer` and `Rich` for menus, prompts, input validations, and colored console output.
- **Logs:** Centralized file and beautifully formatted console logging configuration.
- **Supported Order Types:** MARKET, LIMIT, STOP, STOP_MARKET, TAKE_PROFIT, TAKE_PROFIT_MARKET.

## Directory Structure
```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance REST client wrapper
    exceptions.py      # Custom exceptions 
    logging_config.py  # Logger configuration handling file and console
    orders.py          # Order logic 
    validators.py      # User input validators
  main.py              # CLI entry point
  app.py               # Streamlit web UI entry point
  README.md
  requirements.txt
  .env.example         # Template for environment variables
```

## Setup Steps

1. **Clone or Download the Repository**

2. **Create a Virtual Environment (Optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add Credentials:**
   * Rename `.env.example` to `.env`
   * Register on [Binance Futures Testnet](https://testnet.binancefuture.com)
   * Create an API Key and Secret
   * Add them to the `.env` file:
     ```env
     BINANCE_API_KEY=your_api_key_here
     BINANCE_API_SECRET=your_api_secret_here
     ```

## How to Run Examples

You can use the built-in `--help` flag anytime:
```bash
python main.py --help
python main.py trade --help
```

### Ping the Testnet
Verify that your API keys and the connection to the Testnet are working:
```bash
python main.py ping
```

### Place a MARKET Order
```bash
python main.py trade --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.005
```

### Place a LIMIT Order
```bash
python main.py trade --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.01 --price 65000
```

### Interactive Prompts
If you don't provide the arguments, the rich CLI will prompt you:
```bash
python main.py trade
```

### Streamlit Web UI (Bonus UI)
You can also run the web dashboard to instantly interact with the API visually:
```bash
streamlit run app.py
```

## Extra Order Types Implemented (Bonus)
The following order types have been added as part of the bonus task:
* `STOP`
* `STOP_MARKET` 
* `TAKE_PROFIT`
* `TAKE_PROFIT_MARKET`

Example of evaluating a Stop Market order, which asks for a `stop-price`:
```bash
python main.py trade --symbol ETHUSDT --side BUY --order-type STOP_MARKET --quantity 0.1 --stop-price 3100
```

## Output Logging
The tool automatically generates logs detailing the exact API request and API response.
* Check the output in your terminal.
* Check the `/logs` directory for raw API error dumps and execution flow.

## Assumptions
- Uses USDS-M Futures Testnet: `https://testnet.binancefuture.com`
- User acts on behalf of one single user (single API Key & Secret execution model).
- Symbol names should follow standard format like `BTCUSDT`.
