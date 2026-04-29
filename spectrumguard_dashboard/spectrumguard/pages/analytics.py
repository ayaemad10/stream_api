"""
pages/analytics.py
------------------
Analytics — bar charts, line charts, and statistics breakdowns.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
from utils.api import get_statistics, get_predictions, get_alerts

# ── Header ────────────────────────────────────────────────────────
st.markdown("""
<div class="page-enter">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px;">
    <span class="live-dot"></span>
    <h1 style="margin:0;font-size:26px;letter-spacing:0.18em;color:#edf2f7;">
      ANALYTICS
    </h1>
  </div>
  <p style="color:#718096;font-size:13px;margin:0 0 24px 22px;">
    Signal distribution, confidence trends, and alert analytics
  </p>
</div>
""", unsafe_allow_html=True)

# ── Fetch ─────────────────────────────────────────────────────────
with st.spinner("Fetching analytics data…"):
    stats = get_statistics()
    preds = get_predictions(limit=500)
    alerts = get_alerts()

signals = preds.get("signals", [])
label_counts = stats.get("label_counts", {})

# ── Row 1: Label Distribution ─────────────────────────────────────
st.markdown("### 📊 Signal Label Distribution")
col_bar, col_pie = st.columns(2)

with col_bar:
    if label_counts:
        df_labels = pd.DataFrame(
            {"Label": list(label_counts.keys()), "Count": list(label_counts.values())}
        )
        st.bar_chart(df_labels.set_index("Label"), color="#00e5ff")
    else:
        st.info("No data available yet.")

with col_pie:
    if label_counts and signals:
        # Metric cards instead of a pie (no extra libs needed)
        total = sum(label_counts.values()) or 1
        for lbl, cnt in label_counts.items():
            pct = cnt / total * 100
            color = (
                "var(--safe-green)" if lbl == "Normal" else
                "var(--critical-red)" if lbl == "Jamming" else
                "var(--accent-violet)"
            )
            st.markdown(
                f'<div class="status-card" style="margin-bottom:8px;">'
                f'<span class="label">{lbl}</span>&nbsp;&nbsp;'
                f'<span class="data-reading--sm" style="color:{color};">{cnt} &nbsp;({pct:.1f}%)</span>'
                f'<div style="background:#1a2540;border-radius:4px;height:6px;margin-top:6px;">'
                f'<div style="background:{color};width:{pct:.1f}%;height:6px;border-radius:4px;"></div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )

# ── Row 2: Confidence over time ────────────────────────────────────
st.markdown("### 📈 Confidence Trend (last 200 signals)")
if signals:
    df_sig = pd.DataFrame(signals)
    if "confidence" in df_sig.columns and "timestamp" in df_sig.columns:
        df_sig["timestamp"] = pd.to_datetime(df_sig["timestamp"], errors="coerce")
        df_sig = df_sig.sort_values("timestamp").tail(200)
        df_sig["confidence"] = pd.to_numeric(df_sig["confidence"], errors="coerce")
        st.line_chart(df_sig.set_index("timestamp")["confidence"], color="#00e5ff")
    else:
        st.info("Timestamp or confidence data unavailable.")
else:
    st.info("No signals recorded yet.")

# ── Row 3: Alerts over time ────────────────────────────────────────
st.markdown("### 🚨 Alerts Over Time")
if alerts:
    df_a = pd.DataFrame(alerts)
    if "timestamp" in df_a.columns:
        df_a["timestamp"] = pd.to_datetime(df_a["timestamp"], errors="coerce")
        df_a = df_a.dropna(subset=["timestamp"])
        df_a["date"] = df_a["timestamp"].dt.date
        daily = df_a.groupby("date").size().reset_index(name="alerts")
        st.bar_chart(daily.set_index("date"), color="#ef4444")
    else:
        st.info("No timestamp data in alerts.")
else:
    st.info("No alert data available.")

# ── Row 4: SNR Distribution ────────────────────────────────────────
st.markdown("### 📻 SNR Distribution")
if signals:
    df_snr = pd.DataFrame(signals)
    if "snr" in df_snr.columns:
        df_snr["snr"] = pd.to_numeric(df_snr["snr"], errors="coerce")
        df_snr = df_snr.dropna(subset=["snr"])
        if not df_snr.empty:
            bins = pd.cut(df_snr["snr"], bins=10)
            snr_hist = df_snr.groupby(bins, observed=False).size().reset_index(name="count")
            snr_hist["snr_range"] = snr_hist["snr"].astype(str)
            st.bar_chart(snr_hist.set_index("snr_range")["count"], color="#b0ff57")
        else:
            st.info("No SNR data available.")
    else:
        st.info("SNR field not present in signals.")
else:
    st.info("No signal data available.")

# ── Summary stats table ────────────────────────────────────────────
st.markdown("### 📋 Summary Statistics")
summary = {
    "Total Signals": stats.get("total_signals", 0),
    "Total Alerts": stats.get("alert_count", 0),
    "Total Reports": stats.get("report_count", 0),
    "Alert Threshold": f"{stats.get('alert_threshold', 0.75):.0%}",
    "Normal Signals": label_counts.get("Normal", 0),
    "Jamming Detections": label_counts.get("Jamming", 0),
    "Drone Detections": label_counts.get("Drone", 0),
}
df_summary = pd.DataFrame(list(summary.items()), columns=["Metric", "Value"])
st.dataframe(df_summary, use_container_width=True, hide_index=True)
