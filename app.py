import streamlit as st
import yfinance as yf
import pandas as pd

# إعدادات الواجهة
st.set_page_config(page_title="SMC Ultimate Analyzer", layout="wide")
st.title("🏹 نظام الأموال الذكية المتكامل (SMC Ultimate)")
st.write("تحليل آلي: سيولة، مناطق طلب وعرض، دمج فريمات")

# خانة البحث
symbol = st.text_input("أدخل الرمز (مثلاً BTC-USD أو GC=F للذهب):", "BTC-USD")

def analyze_smc(ticker):
    # جلب فريمات (اليومي للاتجاه، والساعة للتنفيذ)
    df_d = yf.download(ticker, period="150d", interval="1d", progress=False)
    df_h = yf.download(ticker, period="15d", interval="1h", progress=False)
    
    if df_d.empty or df_h.empty:
        return None

    # 1. تحليل الاتجاه المؤسسي (HTF Trend)
    ema_fast = df_d['Close'].ewm(span=20).mean().iloc[-1]
    ema_slow = df_d['Close'].ewm(span=50).mean().iloc[-1]
    is_bullish = ema_fast > ema_slow

    # 2. كشف مناطق السيولة (Liquidity Detection)
    recent_lows = df_h['Low'].tail(24)
    recent_highs = df_h['High'].tail(24)
    liquidity_grab_buy = df_h['Low'].iloc[-1] < recent_lows.min() * 1.001
    liquidity_grab_sell = df_h['High'].iloc[-1] > recent_highs.max() * 0.999

    # 3. كشف المناطق السعرية
    current_price = df_h['Close'].iloc[-1].item()
    demand_zone = df_h['Low'].tail(50).min().item()
    supply_zone = df_h['High'].tail(50).max().item()

    # 4. اتخاذ القرار
    decision = "انتظار ⏳"
    reason = "السوق في منطقة عشوائية، انتظر ضرب السيولة."
    color = "warning"

    if is_bullish and liquidity_grab_buy and current_price <= demand_zone * 1.02:
        decision = "شراء (BUY) 🚀"
        reason = "تم سحب السيولة السفلية والسعر في منطقة طلب مؤسسية."
        color = "success"
    elif not is_bullish and liquidity_grab_sell and current_price >= supply_zone * 0.98:
        decision = "بيع (SELL) 📉"
        reason = "تم سحب السيولة العلوية والسعر في منطقة عرض مؤسسية."
        color = "error"

    return {"decision": decision, "reason": reason, "color": color, "trend": "صاعد" if is_bullish else "هابط"}

if st.button("تحليل الاستراتيجية الشاملة"):
    result = analyze_smc(symbol)
    if result:
        st.divider()
        if result['color'] == "success":
            st.success(f"القرار النهائي: {result['decision']}")
        elif result['color'] == "error":
            st.error(f"القرار النهائي: {result['decision']}")
        else:
            st.warning(f"القرار النهائي: {result['decision']}")
        st.info(f"**التفاصيل:** {result['reason']}")
    else:
        st.error("فشل في جلب البيانات، تأكد من الرمز.")
