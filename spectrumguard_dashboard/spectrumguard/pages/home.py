"""
pages/home.py
-------------
Dashboard Home — live KPI cards, label distribution, recent alerts.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from utils.api import get_statistics, get_alerts, get_predictions

# ── Header ────────────────────────────────────────────────────────
st.markdown("""
<div class="page-enter">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px;">
    <span class="live-dot"></span>
    <h1 style="margin:0;font-size:26px;letter-spacing:0.18em;color:#edf2f7;">
      SPECTRUM MONITOR
    </h1>
  </div>
  <p style="color:#718096;font-size:13px;margin:0 0 24px 22px;">
    AI-Powered RF Anomaly Detection · ITC-Egypt 2026
  </p>
</div>
""", unsafe_allow_html=True)

# ── Fetch data ────────────────────────────────────────────────────
with st.spinner("Loading dashboard data…"):
    stats = get_statistics()
    alerts = get_alerts()
    preds = get_predictions(limit=10)

label_counts = stats.get("label_counts", {})
total = stats.get("total_signals", 0)
alert_count = stats.get("alert_count", 0)
report_count = stats.get("report_count", 0)
threshold = stats.get("alert_threshold", 0.75)

normal = label_counts.get("Normal", 0)
jamming = label_counts.get("Jamming", 0)
drone = label_counts.get("Drone", 0)

# ── KPI Row 1 ─────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="status-card scan-line">
      <div class="status-card-title label">Total Signals</div>
      <div class="status-card-value data-reading--lg">{total:,}</div>
      <div class="text-muted text-small">All-time detections</div>
    </div>""", unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="status-card status-card--critical glow-critical">
      <div class="status-card-title label">🚨 Total Alerts</div>
      <div class="status-card-value data-reading--lg" style="color:var(--critical-red);">{alert_count:,}</div>
      <div class="text-muted text-small">Threshold: {threshold:.0%}</div>
    </div>""", unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="status-card status-card--warning pulse-warning">
      <div class="status-card-title label">📡 Jamming Events</div>
      <div class="status-card-value data-reading--lg" style="color:var(--warning-yellow);">{jamming:,}</div>
      <div class="text-muted text-small">{jamming/total*100:.1f}% of total</div>
    </div>""", unsafe_allow_html=True) if total else st.metric("Jamming Events", jamming)

with c4:
    st.markdown(f"""
    <div class="status-card status-card--safe glow-safe">
      <div class="status-card-title label">✅ Normal Signals</div>
      <div class="status-card-value data-reading--lg" style="color:var(--safe-green);">{normal:,}</div>
      <div class="text-muted text-small">{normal/total*100:.1f}% of total</div>
    </div>""", unsafe_allow_html=True) if total else st.metric("Normal Signals", normal)

st.markdown("<br>", unsafe_allow_html=True)

# ── KPI Row 2 ─────────────────────────────────────────────────────
c5, c6, c7, c8 = st.columns(4)

with c5:
    st.markdown(f"""
    <div class="status-card">
      <div class="status-card-title label">🛸 Drone Events</div>
      <div class="status-card-value data-reading--md" style="color:var(--accent-violet);">{drone:,}</div>
    </div>""", unsafe_allow_html=True)

with c6:
    st.markdown(f"""
    <div class="status-card">
      <div class="status-card-title label">📝 AI Reports</div>
      <div class="status-card-value data-reading--md" style="color:var(--accent-cyan);">{report_count:,}</div>
    </div>""", unsafe_allow_html=True)

with c7:
    accuracy_display = "89–94%"
    st.markdown(f"""
    <div class="status-card">
      <div class="status-card-title label">🎯 Model Accuracy</div>
      <div class="status-card-value data-reading--md" style="color:var(--accent-lime);">{accuracy_display}</div>
    </div>""", unsafe_allow_html=True)

with c8:
    latency = "<1s"
    st.markdown(f"""
    <div class="status-card">
      <div class="status-card-title label">⚡ Inference Latency</div>
      <div class="status-card-value data-reading--md" style="color:var(--accent-cyan);">{latency}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts Row ────────────────────────────────────────────────────
col_chart, col_alerts = st.columns([1, 1])

with col_chart:
    st.markdown("### 📊 Signal Distribution")
    if label_counts:
        import pandas as pd
        df = pd.DataFrame(
            {"Label": list(label_counts.keys()), "Count": list(label_counts.values())}
        )
        st.bar_chart(df.set_index("Label"), color="#00e5ff")
    else:
        st.info("No signal data yet.")

with col_alerts:
    st.markdown("### 🚨 Recent Alerts")
    if alerts:
        import pandas as pd
        df_a = pd.DataFrame(alerts[:8])
        cols_show = [c for c in ["timestamp", "label", "confidence", "location", "alert_type"] if c in df_a.columns]
        st.dataframe(
            df_a[cols_show] if cols_show else df_a,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.markdown("""
        <div class="alert-box alert-box--info">
          <span class="alert-label alert-label--info">NO ALERTS</span>
          <p style="margin:4px 0 0;color:#a0aec0;font-size:13px;">System operating normally.</p>
        </div>""", unsafe_allow_html=True)

# ── Recent predictions table ──────────────────────────────────────
st.markdown("### 🕒 Recent Predictions")
signals = preds.get("signals", [])
if signals:
    import pandas as pd
    df_s = pd.DataFrame(signals)
    cols_show = [c for c in ["timestamp", "label", "confidence", "frequency", "snr", "source"] if c in df_s.columns]
    st.dataframe(df_s[cols_show] if cols_show else df_s, use_container_width=True, hide_index=True)
else:
    st.info("No predictions recorded yet. Use Real-Time Predict to run your first inference.")

# ── Footer refresh hint ────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;margin-top:32px;">
  <span class="text-muted caption">Dashboard auto-refreshes on navigation · 
  Click <b>R</b> to force reload</span>
</div>""", unsafe_allow_html=True)
