"""
pages/alerts_log.py
-------------------
Alerts Log — searchable, filterable table of all system alerts.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
from utils.api import get_alerts

# ── Header ────────────────────────────────────────────────────────
st.markdown("""
<div class="page-enter">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px;">
    <span class="live-dot--critical live-dot"></span>
    <h1 style="margin:0;font-size:26px;letter-spacing:0.18em;color:#edf2f7;">
      ALERTS LOG
    </h1>
  </div>
  <p style="color:#718096;font-size:13px;margin:0 0 24px 22px;">
    All recorded threat alerts — filterable and sortable
  </p>
</div>
""", unsafe_allow_html=True)

# ── Fetch ─────────────────────────────────────────────────────────
with st.spinner("Fetching alerts…"):
    alerts = get_alerts()

if not alerts:
    st.markdown("""
    <div class="alert-box alert-box--safe">
      <span class="alert-label alert-label--safe">✅ ALL CLEAR</span>
      <p style="margin:4px 0 0;color:#a0aec0;font-size:13px;">
        No alerts have been recorded. System is operating normally.
      </p>
    </div>""", unsafe_allow_html=True)
    st.stop()

df = pd.DataFrame(alerts)

# ── Summary cards ─────────────────────────────────────────────────
total = len(df)
jamming = len(df[df["label"] == "Jamming"]) if "label" in df.columns else 0
drone = len(df[df["label"] == "Drone"]) if "label" in df.columns else 0

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f'<div class="status-card"><div class="label">Total Alerts</div>'
                f'<div class="data-reading--md">{total}</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="status-card status-card--critical"><div class="label">Jamming</div>'
                f'<div class="data-reading--md" style="color:var(--critical-red);">{jamming}</div></div>',
                unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="status-card"><div class="label">Drone</div>'
                f'<div class="data-reading--md" style="color:var(--accent-violet);">{drone}</div></div>',
                unsafe_allow_html=True)
with c4:
    other = total - jamming - drone
    st.markdown(f'<div class="status-card"><div class="label">Other</div>'
                f'<div class="data-reading--md">{other}</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Filters ───────────────────────────────────────────────────────
fc1, fc2, fc3 = st.columns(3)
with fc1:
    labels_avail = ["All"] + sorted(df["label"].dropna().unique().tolist()) if "label" in df.columns else ["All"]
    label_filter = st.selectbox("Label", labels_avail)
with fc2:
    types_avail = ["All"] + sorted(df["alert_type"].dropna().unique().tolist()) if "alert_type" in df.columns else ["All"]
    type_filter = st.selectbox("Alert Type", types_avail)
with fc3:
    search = st.text_input("🔍 Search location", placeholder="e.g. Cairo")

# Apply filters
filtered = df.copy()
if label_filter != "All" and "label" in filtered.columns:
    filtered = filtered[filtered["label"] == label_filter]
if type_filter != "All" and "alert_type" in filtered.columns:
    filtered = filtered[filtered["alert_type"] == type_filter]
if search and "location" in filtered.columns:
    filtered = filtered[filtered["location"].str.contains(search, case=False, na=False)]

st.markdown(f"**Showing {len(filtered)} of {total} alerts**")

# ── Styled table ──────────────────────────────────────────────────
def style_label(val):
    colors = {
        "Jamming": "color: #ef4444; font-weight:700;",
        "Drone": "color: #8b5cf6; font-weight:700;",
        "Normal": "color: #10b981; font-weight:600;",
    }
    return colors.get(val, "")

cols_show = [c for c in [
    "id", "timestamp", "label", "confidence", "location",
    "alert_type", "signal_id"
] if c in filtered.columns]

if cols_show:
    display_df = filtered[cols_show].copy()
    if "confidence" in display_df.columns:
        display_df["confidence"] = display_df["confidence"].apply(
            lambda x: f"{float(x)*100:.1f}%" if x is not None else "—"
        )
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "label": st.column_config.TextColumn("Label", width="small"),
            "confidence": st.column_config.TextColumn("Confidence", width="small"),
            "timestamp": st.column_config.TextColumn("Timestamp"),
        },
    )
else:
    st.dataframe(filtered, use_container_width=True, hide_index=True)

# ── Export ────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
csv = filtered.to_csv(index=False).encode()
st.download_button(
    "⬇️ Export to CSV",
    data=csv,
    file_name="spectrumguard_alerts.csv",
    mime="text/csv",
)
