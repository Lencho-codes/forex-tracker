import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Page Configuration
st.set_page_config(page_title="Forex Market Tracker", layout="wide")
st.title("💱 Forex Site ")

# Sidebar - User Inputs
st.sidebar.header("Currency Settings")

base_curr = st.sidebar.selectbox("Base Currency", ["USD", "EUR", "GBP", "JPY", "AUD", "CAD"])
target_curr = st.sidebar.selectbox("Target Currency", ["EUR", "USD", "GBP", "JPY", "CHF", "AED"], index=0)

time_period = st.sidebar.selectbox("Timeframe", ["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y"])

if base_curr == target_curr:
    st.error("Please select two different currencies.")
else:
    ticker_symbol = f"{base_curr}{target_curr}=X"
    
    # Fetch Data
    with st.spinner("Fetching market data..."):
        data = yf.Ticker(ticker_symbol).history(period=time_period)
        
    if not data.empty:
        # Latest Rates & Key Metrics
        latest_price = data['Close'].iloc[-1]
        prev_price = data['Close'].iloc[-2] if len(data) > 1 else latest_price
        change = latest_price - prev_price
        pct_change = (change / prev_price) * 100

        col1, col2, col3 = st.columns(3)
        col1.metric(f"Current {base_curr}/{target_curr}", f"{latest_price:.4f}", f"{change:+.4f} ({pct_change:+.2f}%)")
        col2.metric("Period High", f"{data['High'].max():.4f}")
        col3.metric("Period Low", f"{data['Low'].min():.4f}")

        # Plot Candlestick / Line Chart
        st.subheader(f"Price Trend ({time_period})")
        
        fig = go.Figure()
        fig.add_trace(go.Candlestick(
            x=data.index,
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name="Candlestick"
        ))
        
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Exchange Rate",
            template="plotly_dark",
            xaxis_rangeslider_visible=False
        )
        
        st.plotly_chart(fig, use_container_width=True)

        # Currency Converter Utility
        st.subheader("Convert Your Currency Right Here ")
        amount = st.number_input(f"Amount in {base_curr}", min_value=1.0, value=100.0)
        converted = amount * latest_price
        st.success(f"{amount:.2f} {base_curr} = **{converted:.2f} {target_curr}**")
    else:
        st.warning("Failed to fetch data for selected pair.")