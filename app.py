import streamlit as st
import os
from dotenv import load_dotenv

from bot.client import BinanceFuturesClient
from bot.orders import place_order
from bot.validators import (
    validate_symbol, validate_side, validate_order_type,
    validate_quantity
)
from bot.exceptions import TradingBotError, ValidationError

st.set_page_config(page_title="Binance Futures Bot", layout="wide")

# Load Env
load_dotenv()
API_KEY = os.getenv("BINANCE_API_KEY", "")
API_SECRET = os.getenv("BINANCE_API_SECRET", "")

st.title("📈 Binance Futures Testnet UI")
st.markdown("A lightweight Streamlit dashboard to place orders directly on the testnet.")

st.sidebar.header("Configuration")
api_key_input = st.sidebar.text_input("API Key", value=API_KEY, type="password")
api_secret_input = st.sidebar.text_input("API Secret", value=API_SECRET, type="password")

if not api_key_input or not api_secret_input:
    st.warning("Please provide your Binance Testnet API Key and Secret to proceed.")
    st.stop()

# Initialize Client
client = BinanceFuturesClient(api_key_input, api_secret_input)

st.sidebar.markdown("---")
if st.sidebar.button("Test Connection (Ping)"):
    try:
        client.ping()
        st.sidebar.success("✅ Successfully connected to Testnet API!")
    except Exception as e:
        st.sidebar.error(f"❌ Connection failed: {str(e)}")

st.header("Place New Order")

with st.form("order_form"):
    col1, col2 = st.columns(2)
    with col1:
        symbol = st.text_input("Symbol (e.g. BTCUSDT)", value="BTCUSDT")
        side = st.selectbox("Side", ["BUY", "SELL"])
        quantity = st.number_input("Quantity", min_value=0.001, step=0.001, format="%.4f")
        
    with col2:
        order_type = st.selectbox(
            "Order Type", 
            ["MARKET", "LIMIT", "STOP_MARKET", "STOP", "TAKE_PROFIT", "TAKE_PROFIT_MARKET"]
        )
        price = st.number_input("Price (For LIMIT/STOP types)", min_value=0.0, step=0.1, format="%.2f")
        stop_price = st.number_input("Stop Price (If required)", min_value=0.0, step=0.1, format="%.2f")
        
    submitted = st.form_submit_button("Submit Order")
    
    if submitted:
        try:
            symbol_v = validate_symbol(symbol)
            side_v = validate_side(side)
            type_v = validate_order_type(order_type)
            qty_v = validate_quantity(quantity)
            
            p_val = price if price > 0 else None
            # Basic validation check for prices
            if type_v in ["LIMIT", "STOP", "TAKE_PROFIT"] and not p_val:
                st.error(f"Price is required for {type_v} orders.")
                st.stop()
                
            sp_val = stop_price if stop_price > 0 else None
            if type_v in ["STOP", "STOP_MARKET", "TAKE_PROFIT", "TAKE_PROFIT_MARKET"] and not sp_val:
                st.error(f"Stop Price is required for {type_v} orders.")
                st.stop()
                
            # Execute Order
            with st.spinner("Placing order on Testnet..."):
                response = place_order(
                    client=client,
                    symbol=symbol_v,
                    side=side_v,
                    order_type=type_v,
                    quantity=qty_v,
                    price=p_val,
                    stop_price=sp_val
                )
                
            st.success(f"✅ Order Placed Successfully! (ID: {response.get('orderId')})")
            
            st.markdown("### Order Response Details")
            st.json(response)
            
        except ValidationError as e:
            st.error(f"Validation Error: {str(e)}")
        except TradingBotError as e:
            st.error(f"API Error: {str(e)}")
        except Exception as e:
            st.error(f"Unexpected Error: {str(e)}")
