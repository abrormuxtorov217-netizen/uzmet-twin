import subprocess
import sys
import time
import requests

BASE_API = "http://" + "127.0.0.1" + ":" + "8000"

def ensure_api_running():
    for _ in range(15):
        try:
            if requests.get(BASE_API + "/", timeout=1).status_code == 200:
                return
        except Exception:
            pass
        time.sleep(1)

try:
    requests.get(BASE_API + "/", timeout=1)
except Exception:
    subprocess.Popen([sys.executable, "-m", "uvicorn", "api:app", "--host", "127.0.0.1", "--port", "8000"])
    ensure_api_running()


import streamlit as st
import pandas as pd
import requests
import time
import plotly.graph_objects as go

st.set_page_config(page_title="O'zmetkombinat AI | Digital Twin", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    .stApp { background-color: #0b0f19; color: #e2e8f0; }
    .header-box {
        background: linear-gradient(90deg, #111827 0%, #1e293b 100%);
        padding: 16px 24px; border-radius: 10px; border-left: 5px solid #3b82f6;
        display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px;
    }
    .card-box {
        background-color: #111827; border: 1px solid #1f2937; border-radius: 12px;
        padding: 16px; min-height: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .section-tag {
        color: #38bdf8; font-size: 12px; font-weight: 700; letter-spacing: 1.2px;
        text-transform: uppercase; margin-bottom: 12px; border-bottom: 1px solid #1f2937; padding-bottom: 6px;
    }
    .stat-box {
        background-color: #0f172a; border: 1px solid #1e293b; border-radius: 8px;
        padding: 10px 12px; margin-bottom: 10px;
    }
    .stat-label { font-size: 12px; color: #94a3b8; margin-bottom: 2px; }
    .stat-value { font-size: 22px; font-weight: 800; color: #f8fafc; font-family: monospace; }
</style>
""", unsafe_allow_html=True)

df = pd.read_csv("bearing_processed_data.csv")
API_URL = BASE_API + "/predict"

st.markdown("""
<div class="header-box">
    <div>
        <span style="color:#38bdf8; font-weight:bold; font-size:12px; letter-spacing:1px;">SANOAT XAVFSIZLIGI VA USKUNALAR ISHONCHLILIGI</span><br>
        <span style="font-size:21px; font-weight:800; color:white;">O'ZMETKOMBINAT AJ — Gaz tozalash bo'linmasi (Bekobod)</span>
    </div>
    <div style="text-align:right;">
        <span style="background:#065f46; color:#34d399; padding:4px 12px; border-radius:20px; font-size:12px; font-weight:bold;">● AI SERVER FAOL</span><br>
        <span style="color:#94a3b8; font-size:12px;">Obyekt: Asinxron Elektr Dvigatel #M-04</span>
    </div>
</div>
""", unsafe_allow_html=True)

c_mode, c_speed, c_start, c_stop = st.columns([2.5, 1.5, 1.5, 1])

with c_mode:
    scenario = st.selectbox("Dvigatel holatini tekshirish (Test rejimi):", [
        "1. Sog'lom dvigatel (Me'yoriy ish)",
        "2. Podshipnik yemirilishi (Erta ogohlantirish)",
        "3. Kritik nosozlik (Avariya xavfi)"
    ])

with c_speed:
    speed_label = st.selectbox("Kuzatuv tezligi:", [
        "Standart (0.5 sek)",
        "Tezkor tahlil (0.2 sek)"
    ])
    speed = 0.2 if "Tezkor" in speed_label else 0.5

with c_start:
    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    start_btn = st.button("▶ KUZATUVNI BOSHLASH", type="primary", use_container_width=True)

with c_stop:
    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    stop_btn = st.button("⏹ TO'XTATISH", use_container_width=True)

if "1." in scenario:
    start_idx, end_idx = 100, 150
elif "2." in scenario:
    start_idx, end_idx = 755, 815
else:
    start_idx, end_idx = 865, len(df) - 1

def render_digital_twin(alert_level, rms_val):
    if alert_level == "CRITICAL":
        color, glow, status_txt = "#ef4444", "0 0 18px rgba(239,68,68,0.5)", "KRITIK YEMIRILISH ANIQLANDI"
    elif alert_level == "WARNING":
        color, glow, status_txt = "#f59e0b", "0 0 14px rgba(245,158,11,0.4)", "OGOHLANTIRISH: TEBRANISH OSHDI"
    else:
        color, glow, status_txt = "#10b981", "0 0 10px rgba(16,185,129,0.3)", "HOLAT BARQAROR (NORMAL)"

    return f"""
    <div style="background:#0f172a; border-radius:10px; padding:12px; text-align:center; border:1px solid {color}; box-shadow:{glow};">
        <svg width="100%" height="155" viewBox="0 0 420 165">
            <rect x="135" y="4" width="150" height="22" rx="5" fill="{color}"/>
            <text x="210" y="19" font-size="11" font-weight="bold" fill="white" text-anchor="middle">DATCHIK #1: {rms_val:.4f} g</text>
            <line x1="210" y1="26" x2="295" y2="62" stroke="{color}" stroke-width="2" stroke-dasharray="4"/>
            <rect x="95" y="42" width="180" height="90" rx="8" fill="#1e293b" stroke="#64748b" stroke-width="2.5"/>
            <line x1="115" y1="58" x2="255" y2="58" stroke="#475569" stroke-width="2.5"/>
            <line x1="115" y1="76" x2="255" y2="76" stroke="#475569" stroke-width="2.5"/>
            <line x1="115" y1="94" x2="255" y2="94" stroke="#475569" stroke-width="2.5"/>
            <line x1="115" y1="112" x2="255" y2="112" stroke="#475569" stroke-width="2.5"/>
            <rect x="45" y="78" width="320" height="18" rx="3" fill="#94a3b8"/>
            <circle cx="295" cy="87" r="22" fill="{color}" fill-opacity="0.25" stroke="{color}" stroke-width="3.5"/>
            <circle cx="295" cy="87" r="7" fill="{color}"/>
            <circle cx="78" cy="87" r="16" fill="#10b981" fill-opacity="0.2" stroke="#10b981" stroke-width="2.5"/>
            <text x="210" y="154" font-size="11" fill="#94a3b8" text-anchor="middle">ASINXRON DVIGATEL VA PODSHIPNIK TUGUNI</text>
        </svg>
        <div style="color:{color}; font-weight:800; font-size:13px; margin-top:4px; letter-spacing:0.5px;">● {status_txt}</div>
    </div>
    """

dashboard_placeholder = st.empty()

def draw_frame(idx, history_rms, history_rul):
    row = df.iloc[idx]
    payload = {
        "rms": float(row["rms"]),
        "peak": float(row["peak"]),
        "kurtosis": float(row["kurtosis"]),
        "skewness": float(row["skewness"]),
        "crest_factor": float(row["crest_factor"])
    }
    try:
        res = requests.post(API_URL, json=payload).json()
    except Exception:
        st.error("API server ulanmadi. 1-terminalda uvicorn api:app --reload yoniqligini tekshiring.")
        return False

    history_rms.append(payload["rms"])
    history_rul.append(res["estimated_rul_hours"])

    with dashboard_placeholder.container():
        col1, col2, col3 = st.columns([1.25, 1, 1.25])

        with col1:
            st.markdown('<div class="card-box"><div class="section-tag">01 / DIGITAL TWIN (USKUNA SXEMASI)</div>', unsafe_allow_html=True)
            st.markdown(render_digital_twin(res["alert_level"], payload["rms"]), unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="card-box"><div class="section-tag">02 / TELEMETRY (JONLI DATCHIKLAR)</div>', unsafe_allow_html=True)
            t1, t2 = st.columns(2)
            with t1:
                st.markdown(f'<div class="stat-box"><div class="stat-label">Vibratsiya (RMS)</div><div class="stat-value">{payload["rms"]:.4f} g</div></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="stat-box"><div class="stat-label">Impuls (Kurtosis)</div><div class="stat-value">{payload["kurtosis"]:.2f}</div></div>', unsafe_allow_html=True)
            with t2:
                st.markdown(f'<div class="stat-box"><div class="stat-label">Maksimal zarba</div><div class="stat-value">{payload["peak"]:.3f} g</div></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="stat-box"><div class="stat-label">Zarba koeffitsienti</div><div class="stat-value">{payload["crest_factor"]:.2f}</div></div>', unsafe_allow_html=True)
            st.caption(f"O'lchov vaqti: {row['timestamp']}")
            st.markdown('</div>', unsafe_allow_html=True)

        with col3:
            st.markdown('<div class="card-box"><div class="section-tag">03 / AI ENGINE (SUN\'IY INTELLEKT XULOSASI)</div>', unsafe_allow_html=True)
            a1, a2 = st.columns(2)
            prob_color = "#ef4444" if res['fault_probability_percent'] > 60 else ("#f59e0b" if res['fault_probability_percent'] > 30 else "#10b981")
            with a1:
                st.markdown(f'<div class="stat-box"><div class="stat-label">Nosozlik ehtimoli</div><div class="stat-value" style="color:{prob_color};">{res["fault_probability_percent"]}%</div></div>', unsafe_allow_html=True)
            with a2:
                st.markdown(f'<div class="stat-box"><div class="stat-label">Qolgan resurs (RUL)</div><div class="stat-value">{res["estimated_rul_hours"]} soat</div></div>', unsafe_allow_html=True)

            if res["alert_level"] == "CRITICAL":
                st.error(res['recommendation'])
            elif res["alert_level"] == "WARNING":
                st.warning(res['recommendation'])
            else:
                st.success(res['recommendation'])
            st.markdown('</div>', unsafe_allow_html=True)

        st.write("")
        st.markdown('<div class="card-box" style="min-height:auto;"><div class="section-tag">04 / TREND VA RESURS PROGNOZI</div>', unsafe_allow_html=True)
        g1, g2 = st.columns(2)
        with g1:
            fig_rms = go.Figure()
            fig_rms.add_trace(go.Scatter(y=history_rms, mode='lines+markers', line=dict(color='#38bdf8', width=2)))
            fig_rms.update_layout(title="Tebranish darajasi (RMS) dinamikasi", template="plotly_dark", height=210, margin=dict(l=10, r=10, t=35, b=10))
            st.plotly_chart(fig_rms, use_container_width=True)
        with g2:
            fig_rul = go.Figure()
            fig_rul.add_trace(go.Scatter(y=history_rul, mode='lines', fill='tozeroy', line=dict(color='#10b981', width=2)))
            fig_rul.update_layout(title="Qolgan ishlash muddati (RUL - soat)", template="plotly_dark", height=210, margin=dict(l=10, r=10, t=35, b=10))
            st.plotly_chart(fig_rul, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    return True

if not start_btn:
    draw_frame(start_idx, [float(df.iloc[start_idx]["rms"])], [float(df.iloc[start_idx]["rul_hours"])])
else:
    h_rms = []
    h_rul = []
    for i in range(start_idx, end_idx):
        if stop_btn:
            break
        ok = draw_frame(i, h_rms, h_rul)
        if not ok:
            break
        time.sleep(speed)
