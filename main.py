import os
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from dotenv import load_dotenv

from bot.client import BinanceFuturesClient
from bot.orders import place_order
from bot.validators import (
    validate_symbol, validate_side, validate_order_type,
    validate_quantity, validate_price
)
from bot.logging_config import setup_logger
from bot.exceptions import TradingBotError

app = typer.Typer(help="Binance Futures Testnet Trading Bot CLI")
console = Console()

def load_credentials():
    load_dotenv()
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        console.print("[bold red]Error:[/bold red] API credentials not found.")
        console.print("Please set [cyan]BINANCE_API_KEY[/cyan] and [cyan]BINANCE_API_SECRET[/cyan] in a .env file or environment variables.")
        raise typer.Exit(code=1)
    
    return api_key, api_secret

@app.command()
def trade(
    symbol: str = typer.Option(..., prompt="Trading Symbol (e.g., BTCUSDT)", help="The trading pair symbol"),
    side: str = typer.Option(..., prompt="Order Side (BUY/SELL)", help="The side of the order"),
    order_type: str = typer.Option(..., prompt="Order Type (MARKET/LIMIT/STOP_MARKET)", help="The type of the order"),
    quantity: float = typer.Option(..., prompt="Quantity", help="The quantity to trade"),
    price: float = typer.Option(None, help="The price for LIMIT and STOP orders"),
    stop_price: float = typer.Option(None, help="The stop price for STOP/STOP_MARKET orders")
):
    """
    Place a new order on the Binance Futures Testnet.
    """
    logger = setup_logger("trade")
    
    try:
        # Validate Inputs
        symbol_v = validate_symbol(symbol)
        side_v = validate_side(side)
        order_type_v = validate_order_type(order_type)
        quantity_v = validate_quantity(quantity)
        
        # We need price for LIMIT, STOP, TAKE_PROFIT
        if order_type_v in ["LIMIT", "STOP", "TAKE_PROFIT"] and price is None:
            price = typer.prompt("Price", type=float)
            
        price_v = validate_price(price, order_type_v) if price is not None else None
            
        # We need stop price for STOP, STOP_MARKET, TAKE_PROFIT, TAKE_PROFIT_MARKET
        if order_type_v in ["STOP", "STOP_MARKET", "TAKE_PROFIT", "TAKE_PROFIT_MARKET"] and stop_price is None:
            stop_price = typer.prompt("Stop Price", type=float)

        console.print("\n[bold cyan]Order Request Summary[/bold cyan]")
        summary_table = Table(show_header=False)
        summary_table.add_row("Symbol", symbol_v)
        summary_table.add_row("Side", side_v)
        summary_table.add_row("Type", order_type_v)
        summary_table.add_row("Quantity", str(quantity_v))
        if price_v:
            summary_table.add_row("Price", str(price_v))
        if stop_price:
            summary_table.add_row("Stop Price", str(stop_price))
            
        console.print(Panel(summary_table, border_style="blue"))
        
        confirm = typer.confirm("Do you want to proceed with this order?")
        if not confirm:
            console.print("[yellow]Order cancelled by user.[/yellow]")
            logger.info("Order placement cancelled by user.")
            raise typer.Exit()

        # Execute Order
        api_key, api_secret = load_credentials()
        client = BinanceFuturesClient(api_key, api_secret)
        
        with console.status("[bold green]Placing order..."):
            response = place_order(
                client=client,
                symbol=symbol_v,
                side=side_v,
                order_type=order_type_v,
                quantity=quantity_v,
                price=price_v,
                stop_price=stop_price
            )
        
        console.print("\n[bold green]✅ Order Placed Successfully![/bold green]")
        
        result_table = Table(title="Order Response Details")
        result_table.add_column("Field", style="cyan")
        result_table.add_column("Value", style="magenta")
        
        fields_to_show = ["orderId", "status", "symbol", "side", "type", "origQty", "executedQty", "avgPrice", "price", "stopPrice"]
        for field in fields_to_show:
            if field in response:
                result_table.add_row(field, str(response[field]))
        
        console.print(result_table)

    except TradingBotError as e:
        console.print(f"\n[bold red]❌ Application Error:[/bold red] {str(e)}")
        logger.error(f"Application Error: {str(e)}")
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"\n[bold red]❌ Unexpected Error:[/bold red] {str(e)}")
        logger.error(f"Unexpected Error: {str(e)}", exc_info=True)
        raise typer.Exit(code=1)

@app.command()
def ping():
    """Test connection to the Binance Testnet."""
    logger = setup_logger("ping")
    from bot.client import BinanceFuturesClient
    
    console.print("Pinging Binance Futures Testnet...")
    api_key, api_secret = load_credentials()
    client = BinanceFuturesClient(api_key, api_secret)
    try:
        res = client.ping()
        console.print("[bold green]✅ Successfully connected to Testnet API.[/bold green]")
        logger.info("Ping successful.")
    except Exception as e:
        console.print(f"[bold red]❌ Failed to connect: {e}[/bold red]")
        logger.error("Ping failed.", exc_info=True)

if __name__ == "__main__":
    app()
