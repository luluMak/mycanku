import streamlit as st
import ccxt
import pandas as pd
import plotly.graph_objects as go

# --- 1. 页面基本设置 ---
st.set_page_config(page_title="本地行情终端", layout="wide")
st.title("📈 极简本地看盘面板")

# --- 2. 侧边栏控制面板 ---
st.sidebar.header("参数设置")
# 加载支持的交易所（以支持小币种和代币化股票较多的交易所为主）
exchange_name = st.sidebar.selectbox("选择交易所", ["mexc", "gateio", "binance", "okx", "htx"], index=0)
symbol = st.sidebar.text_input("交易对名称", value="SNDK/USDT")
timeframe = st.sidebar.selectbox("K线级别", ["1m", "5m", "15m", "1h", "4h", "1d"], index=1)
limit = st.sidebar.slider("获取K线数量", min_value=50, max_value=500, value=150)

# --- 3. 获取数据函数 ---
@st.cache_data(ttl=10)  # 缓存10秒，防止频繁刷新被交易所封IP
def get_data(exchange_id, symbol, timeframe, limit):
    try:
        # 动态实例化交易所
        exchange_class = getattr(ccxt, exchange_id)
        exchange = exchange_class()
        
        # 拉取 K 线数据 (OHLCV)
        bars = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        df = pd.DataFrame(bars, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        # 将时间戳转换为北京时间
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms') + pd.Timedelta(hours=8)
        return df
    except Exception as e:
        st.error(f"⚠️ 数据获取失败: {e} \n请检查交易所是否支持该交易对，或者交易对名称是否带有斜杠(如 SNDK/USDT)")
        return pd.DataFrame()

# --- 4. 渲染图表 ---
df = get_data(exchange_name, symbol, timeframe, limit)

if not df.empty:
    # 使用 Plotly 绘制高级交互式 K 线图
    fig = go.Figure(data=[go.Candlestick(
        x=df['timestamp'],
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close'],
        increasing_line_color='green',  # 绿涨
        decreasing_line_color='red',    # 红跌
        name='K线'
    )])
    
    # 调整图表样式
    fig.update_layout(
        height=600,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis_rangeslider_visible=False, # 隐藏底部多余的滑动条
        template="plotly_dark"           # 黑色极客主题
    )
    
    # 显示图表
    st.plotly_chart(fig, use_container_width=True)
    
    # 底部显示最新的原始数据
    with st.expander("查看最新行情数据表格"):
        st.dataframe(df.tail(5))
