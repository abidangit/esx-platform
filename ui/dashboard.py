import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import requests
from datetime import datetime, timedelta
import os

# Configuration
API_BASE_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="ESX Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar Navigation
st.sidebar.title("🏛️ ESX Platform")
page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Market Data", "Portfolio", "Trading", "Analytics", "Alerts", "Settings"]
)

def fetch_api(endpoint):
    """Fetch data from API"""
    try:
        response = requests.get(f"{API_BASE_URL}{endpoint}")
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

# ============================================================================
# DASHBOARD PAGE
# ============================================================================
if page == "Dashboard":
    st.title("📊 Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Fetch portfolio data
    portfolio = fetch_api("/api/v1/portfolio/summary")
    
    if portfolio:
        with col1:
            st.metric(
                "Portfolio Value",
                f"₦{portfolio.get('total_value', 0):,.0f}",
                f"{portfolio.get('gain_loss_percentage', 0):+.2f}%"
            )
        
        with col2:
            st.metric(
                "Cash Balance",
                f"₦{portfolio.get('cash_balance', 0):,.0f}"
            )
        
        with col3:
            st.metric(
                "Unrealized Gain/Loss",
                f"₦{portfolio.get('total_gain_loss', 0):,.0f}"
            )
        
        with col4:
            st.metric(
                "Holdings Count",
                portfolio.get('holdings_count', 0)
            )
    
    st.divider()
    
    # Market Summary
    st.subheader("Market Summary")
    market_data = fetch_api("/api/v1/market/market-summary")
    
    if market_data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Market Index", f"{market_data.get('market_index', 0):,.2f}")
        with col2:
            st.metric("Total Volume", f"{market_data.get('total_volume', 0):,.0f}")
        with col3:
            st.metric("Advancing", market_data.get('advancing', 0))
        with col4:
            st.metric("Declining", market_data.get('declining', 0))

# ============================================================================
# MARKET DATA PAGE
# ============================================================================
elif page == "Market Data":
    st.title("📈 Market Data")
    
    # Fetch market quotes
    quotes_data = fetch_api("/api/v1/market/quotes")
    
    if quotes_data and "quotes" in quotes_data:
        st.subheader("Live Market Quotes")
        
        df = pd.DataFrame(quotes_data["quotes"])
        
        # Format display
        display_df = df[['symbol', 'name', 'last_price', 'close_price', 'change_percent', 'volume']].copy()
        display_df.columns = ['Symbol', 'Name', 'Last Price', 'Close', 'Change %', 'Volume']
        
        st.dataframe(display_df, use_container_width=True)
        
        # Price chart
        st.subheader("Price Movement")
        selected_symbol = st.selectbox("Select Symbol", df['symbol'].tolist())
        
        history = fetch_api(f"/api/v1/market/history/{selected_symbol}")
        if history and "data" in history:
            hist_df = pd.DataFrame(history["data"])
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=hist_df['timestamp'],
                y=hist_df['close'],
                mode='lines+markers',
                name='Close Price'
            ))
            fig.update_layout(title=f"{selected_symbol} Price Trend", hovermode='x unified')
            st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# PORTFOLIO PAGE
# ============================================================================
elif page == "Portfolio":
    st.title("💼 Portfolio")
    
    holdings_data = fetch_api("/api/v1/portfolio/holdings")
    
    if holdings_data and "holdings" in holdings_data:
        st.subheader("Your Holdings")
        
        df = pd.DataFrame(holdings_data["holdings"])
        st.dataframe(df, use_container_width=True)
        
        # Asset Allocation
        st.subheader("Asset Allocation")
        allocation = fetch_api("/api/v1/portfolio/allocation")
        
        if allocation and "allocation" in allocation:
            alloc_df = pd.DataFrame(allocation["allocation"])
            
            fig = px.pie(
                alloc_df,
                values='percentage',
                names='sector',
                title='Portfolio Allocation by Sector'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Performance
        st.subheader("Performance")
        perf = fetch_api("/api/v1/portfolio/performance?period=1M")
        
        if perf:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Return", f"{perf.get('total_return', 0):.2f}%")
            with col2:
                st.metric("Volatility", f"{perf.get('volatility', 0):.2f}%")
            with col3:
                st.metric("Win Rate", f"{perf.get('win_rate', 0):.1f}%")
            with col4:
                st.metric("Sharpe Ratio", f"{perf.get('sharpe_ratio', 0):.2f}")

# ============================================================================
# TRADING PAGE
# ============================================================================
elif page == "Trading":
    st.title("🔄 Trading")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Create Order")
        
        symbol = st.selectbox("Symbol", ["DASHEN", "AWASH", "MIDROC", "ETHIO", "ADDIS"])
        order_type = st.radio("Order Type", ["Buy", "Sell"])
        quantity = st.number_input("Quantity", min_value=1, value=100)
        price = st.number_input("Price", min_value=0.01, value=50000.0)
        
        if st.button("Place Order"):
            st.success(f"Order placed: {order_type} {quantity} {symbol} @ ₦{price:,.2f}")
    
    with col2:
        st.subheader("Recent Orders")
        orders = fetch_api("/api/v1/trading/orders")
        
        if orders and "orders" in orders:
            for order in orders["orders"][:5]:
                with st.container(border=True):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**{order['symbol']}** - {order['order_type'].upper()}")
                    with col2:
                        status_color = "🟢" if order['status'] == "filled" else "🟡"
                        st.write(f"{status_color} {order['status'].upper()}")

# ============================================================================
# ANALYTICS PAGE
# ============================================================================
elif page == "Analytics":
    st.title("📊 Technical Analysis")
    
    symbol = st.selectbox("Select Symbol", ["DASHEN", "AWASH", "MIDROC", "ETHIO", "ADDIS"])
    
    indicators = fetch_api(f"/api/v1/indicators/indicators/{symbol}")
    
    if indicators:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("Moving Averages")
            ma = indicators.get("moving_averages", {})
            st.write(f"SMA 20: ₦{ma.get('sma_20', 0):,.0f}")
            st.write(f"SMA 50: ₦{ma.get('sma_50', 0):,.0f}")
            st.write(f"SMA 200: ₦{ma.get('sma_200', 0):,.0f}")
        
        with col2:
            st.subheader("Momentum")
            mom = indicators.get("momentum", {})
            st.write(f"RSI(14): {mom.get('rsi_14', 0):.1f}")
            st.write(f"MACD: {mom.get('macd', 0):.2f}")
            st.write(f"Signal: {mom.get('macd_signal', 0):.2f}")
        
        with col3:
            st.subheader("Signal")
            signal = indicators.get("signal", {})
            signal_type = signal.get("type", "hold").upper()
            strength = signal.get("strength", 0)
            
            if signal_type == "BUY":
                st.success(f"🟢 {signal_type} ({strength:.1f}%)")
            elif signal_type == "SELL":
                st.error(f"🔴 {signal_type} ({strength:.1f}%)")
            else:
                st.warning(f"🟡 {signal_type} ({strength:.1f}%)")
    
    # Trading Signals
    st.subheader("Market Signals")
    signals = fetch_api("/api/v1/indicators/signals")
    
    if signals and "signals" in signals:
        for sig in signals["signals"]:
            with st.container(border=True):
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.write(f"**{sig['symbol']}** - {sig['signal'].upper()}")
                    st.write(f"*{sig['reason']}*")
                with col2:
                    strength = sig['strength']
                    if sig['signal'].startswith('strong'):
                        st.metric("Strength", f"{strength:.0f}%")

# ============================================================================
# ALERTS PAGE
# ============================================================================
elif page == "Alerts":
    st.title("🔔 Alerts & Notifications")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Create Alert")
        alert_symbol = st.selectbox("Alert for Symbol", ["DASHEN", "AWASH", "MIDROC", "ETHIO", "ADDIS"])
        alert_type = st.radio("Alert Type", ["Price Above", "Price Below", "MA Crossover"])
        threshold = st.number_input("Threshold Price", value=50000.0)
        
        if st.button("Set Alert"):
            st.success(f"Alert set for {alert_symbol}")
    
    with col2:
        st.subheader("Notification Preferences")
        st.checkbox("Email Notifications", value=True)
        st.checkbox("SMS Notifications", value=False)
        st.checkbox("Push Notifications", value=True)

# ============================================================================
# SETTINGS PAGE
# ============================================================================
elif page == "Settings":
    st.title("⚙️ Settings")
    
    tab1, tab2, tab3 = st.tabs(["Account", "Trading", "API"])
    
    with tab1:
        st.subheader("Account Settings")
        st.text_input("Email", value="user@example.com", disabled=True)
        st.text_input("Full Name", value="John Doe")
        st.text_input("Phone", value="+251912345678")
        st.selectbox("Country", ["Ethiopia"])
        st.button("Save Changes")
    
    with tab2:
        st.subheader("Trading Settings")
        st.slider("Default Commission (%)", 0.0, 1.0, 0.1)
        st.slider("Max Order Value (ETB)", 100000, 10000000, 1000000)
        st.button("Save Settings")
    
    with tab3:
        st.subheader("API Keys")
        st.text_input("API Key", value="sk_live_xxxxx", disabled=True)
        st.text_input("API Secret", value="secret_xxxxx", type="password", disabled=True)
        st.button("Regenerate Keys")

st.sidebar.divider()
st.sidebar.caption("© 2026 ESX Platform - v1.0.0")
