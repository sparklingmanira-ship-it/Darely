import streamlit as st
import pandas as pd
import numpy as np

# 1. Mobile-Optimized Configuration
st.set_page_config(
    page_title="Risk Manager & Backtester", 
    page_icon="📈", 
    layout="centered",
    initial_sidebar_state="collapsed" # Collapses into a hamburger menu on mobile
)

st.title("📈 Algo Risk Manager")
st.write("Test stop-loss logic and analyze backtest results.")

# 2. Sidebar for Inputs
st.sidebar.header("⚙️ Strategy Parameters")
asset = st.sidebar.selectbox("Asset", ["ONGC", "LT", "BTC/USD", "ETH/USD"])
stop_loss = st.sidebar.number_input("Stop Loss (%)", min_value=0.5, max_value=10.0, value=2.0, step=0.5)
take_profit = st.sidebar.number_input("Take Profit (%)", min_value=1.0, max_value=20.0, value=5.0, step=0.5)

# 3. Generate Mock Data for the Chart
# In a real app, you would fetch this via an API (like yfinance or a FastAPI backend)
np.random.seed(42)
days = 90
dates = pd.date_range(start="2026-05-01", periods=days)

# Simulate a random walk price movement
returns = np.random.normal(0.001, 0.02, days)
prices = 100 * np.exp(np.cumsum(returns))

df = pd.DataFrame({"Date": dates, "Price": prices})
df.set_index("Date", inplace=True)

# 4. Main Interface
st.subheader(f"Price Action: {asset}")
st.line_chart(df)

# 5. Metrics (These stack vertically on mobile screens)
st.subheader("📊 Backtest Results")
col1, col2 = st.columns(2)

with col1:
    st.metric(label="Win Rate", value="62.5%", delta="2.1%")
    st.metric(label="Total Trades", value="34")
    
with col2:
    st.metric(label="Max Drawdown", value="-4.2%", delta="1.5%", delta_color="inverse")
    st.metric(label="Sharpe Ratio", value="1.85")

# 6. Dynamic Feedback
st.success(f"Strategy active. Current risk-reward ratio is 1:{take_profit/stop_loss:.1f} based on your {stop_loss}% stop loss.")