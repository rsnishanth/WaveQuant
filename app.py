import yfinance as yf
import matplotlib.pyplot as plt
import streamlit as st
import pandas as pd

st.set_page_config(page_title="WaveQuant", page_icon="📈", layout="wide")

st.markdown("""
<style>
.main { background-color: #0e1117; }
.signal-buy {
    background: #0a3d1f; border-left: 6px solid #00ff88;
    padding: 20px; border-radius: 10px;
    font-size: 1.8em; font-weight: bold; color: #00ff88; text-align: center;
}
.signal-sell {
    background: #3d0a0a; border-left: 6px solid #ff4d4d;
    padding: 20px; border-radius: 10px;
    font-size: 1.8em; font-weight: bold; color: #ff4d4d; text-align: center;
}
.signal-hold {
    background: #1a1a2e; border-left: 6px solid #f0a500;
    padding: 20px; border-radius: 10px;
    font-size: 1.8em; font-weight: bold; color: #f0a500; text-align: center;
}
</style>
""", unsafe_allow_html=True)

# ── Branding ──────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding:20px 0;">
    <div style="font-size:3.5em; font-weight:900; color:#00d4ff; letter-spacing:4px;">WaveQuant</div>
    <div style="font-size:0.85em; color:#666; margin-top:6px; letter-spacing:1px;">
        Low-Pass Filter · Simple Moving Average · Signal Detection
    </div>
</div>
""", unsafe_allow_html=True)
st.divider()

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")
    ticker = st.text_input("🔍 Stock Symbol", value="RELIANCE.NS",
                           help="NSE: add .NS | BSE: add .BO | US: no suffix")
    st.markdown("**📅 Date Range**")
    start = st.date_input("Start Date", value=pd.to_datetime("2023-01-01"))
    end   = st.date_input("End Date",   value=pd.to_datetime("2026-03-08"))
    st.markdown("---")
    analyze = st.button("🚀 Analyze", use_container_width=True)
    st.markdown("---")
    st.markdown("**📌 Quick Symbols**")
    st.code("RELIANCE.NS\nTCS.NS\nINFY.NS\nAAPL\nTSLA\nMSFT")

# ── Main ──────────────────────────────────────────────────────
if analyze:
    with st.spinner(f"Fetching data for {ticker}..."):
        raw = yf.download(ticker, start=start, end=end)

    if raw.empty:
        st.error("No data found. Check your stock symbol or date range.")
    else:
        data = raw['Close'].squeeze().to_frame(name='Close')
        data['SMA_20'] = data['Close'].rolling(20).mean()
        data['SMA_50'] = data['Close'].rolling(50).mean()
        data['Signal'] = 'Hold'
        data.loc[data['SMA_20'] > data['SMA_50'], 'Signal'] = 'Buy'
        data.loc[data['SMA_20'] < data['SMA_50'], 'Signal'] = 'Sell'

        # Metrics
        cur, start_p = data['Close'].iloc[-1], data['Close'].iloc[0]
        change = ((cur - start_p) / start_p) * 100
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Current Price", f"₹{cur:.2f}")
        c2.metric("Start Price",   f"₹{start_p:.2f}")
        c3.metric("Total Change",  f"{change:.2f}%")
        c4.metric("Data Points",   len(data))
        st.markdown("---")

        # Graph
        fig, ax = plt.subplots(figsize=(14, 6))
        fig.patch.set_facecolor('#0e1117')
        ax.set_facecolor('#0e1117')
        ax.plot(data.index, data['Close'],    color='#888888', alpha=0.4, linewidth=1, label='Raw Price')
        ax.plot(data.index, data['SMA_20'],   color='#00d4ff', linewidth=2, label='SMA 20')
        ax.plot(data.index, data['SMA_50'],   color='#f0a500', linewidth=2, label='SMA 50')
        ax.set_title(ticker, color='white', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', color='#888')
        ax.set_ylabel('Price', color='#888')
        ax.tick_params(colors='#888')
        ax.legend(facecolor='#1a1a2e', labelcolor='white')
        ax.grid(True, color='#222', linewidth=0.5)
        for spine in ax.spines.values():
            spine.set_edgecolor('#333')
        st.pyplot(fig)
        st.markdown("---")

        # Signal
        if data['Signal'].dropna().empty:
            st.warning("Not enough data. Try a wider date range.")
        else:
            latest = data['Signal'].dropna().iloc[-1]
            st.markdown("### 📊 Current Trading Signal")
            if latest == 'Buy':
                st.markdown('<div class="signal-buy">🟢 BUY — Upward trend detected</div>', unsafe_allow_html=True)
            elif latest == 'Sell':
                st.markdown('<div class="signal-sell">🔴 SELL — Downward trend detected</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="signal-hold">🟡 HOLD — No clear trend</div>', unsafe_allow_html=True)
else:
    st.markdown("""
<div style="text-align:center; color:#444; font-size:1.1em; margin-top:80px;">
     click Analyze to begin.
</div>
""", unsafe_allow_html=True)
