"""
pages/history.py
----------------
Prediction History — paginated signal log with label, date, and
confidence filters.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
from utils.api import get_predictions

# ── Header ────────────────────────────────────────────────────────
st.markdown("""
<div class="page-enter">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px;">
    <span class="live-dot"></span>
    <h1 style="margin:0;font-size:26px;letter-spacing:0.18em;color:#edf2f7;">
      PREDICTION HISTORY
    </h1>
  </div>
  <p style="color:#718096;font-size:13px;margin:0 0 24px 22px;">
    Full signal classification log with filtering and export
  </p>
</div>
""", unsafe_allow_html=True)

# ── Filters ───────────────────────────────────────────────────────
fc1, fc2, fc3 = st.columns(3)
with fc1:
    label_filter = st.selectbox("Label filter", ["All", "Normal", "Jamming", "Drone"])
with fc2:
    limit = st.slider("Records per page", 10, 500, 100)
with fc3:
    min_conf = st.slider("Min confidence (%)", 0, 100, 0) / 100.0

# ── Pagination ────────────────────────────────────────────────────
if "history_page" not in st.session_state:
    st.session_state["history_page"] = 0
page = st.session_state["history_page"]
offset = page * limit

# ── Fetch ─────────────────────────────────────────────────────────
with st.spinner("Loading prediction history…"):
    lbl = None if label_filter == "All" else label_filter
    result = get_predictions(label=lbl, limit=limit, offset=offset)

signals = result.get("signals", [])
total = result.get("total", 0)

st.markdown(f"**{total} total records** · Page {page + 1}")

# ── Apply confidence filter ────────────────────────────────────────
if signals:
    df = pd.DataFrame(signals)
    if "confidence" in df.columns:
        df["confidence"] = pd.to_numeric(df["confidence"], errors="coerce")
        df = df[df["confidence"] >= min_conf]

    # Style confidence column
    def style_conf(val):
        try:
            v = float(val)
            if v >= 0.9:
                return "color:#10b981;font-weight:700;"
            elif v >= 0.7:
                return "color:#f59e0b;font-weight:600;"
            else:
                return "color:#ef4444;"
        except Exception:
            return ""

    cols_show = [c for c in [
        "id", "timestamp", "label", "confidence", "frequency",
        "snr", "source", "inference_time_ms", "model_version"
    ] if c in df.columns]

    display_df = df[cols_show].copy() if cols_show else df.copy()
    if "confidence" in display_df.columns:
        display_df["confidence"] = display_df["confidence"].apply(
            lambda x: f"{x*100:.1f}%" if pd.notna(x) else "—"
        )
    if "frequency" in display_df.columns:
        display_df["frequency"] = display_df["frequency"].apply(
            lambda x: f"{x:.1f} MHz" if pd.notna(x) else "—"
        )

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ── Pagination controls ────────────────────────────────────────
    col_prev, col_info, col_next = st.columns([1, 2, 1])
    with col_prev:
        if st.button("◀ Previous", disabled=page == 0):
            st.session_state["history_page"] = max(0, page - 1)
            get_predictions.clear()
            st.rerun()
    with col_info:
        st.markdown(
            f"<div style='text-align:center;color:#718096;font-size:13px;'>"
            f"Showing {offset+1}–{min(offset+len(df), total)} of {total}</div>",
            unsafe_allow_html=True,
        )
    with col_next:
        has_next = offset + limit < total
        if st.button("Next ▶", disabled=not has_next):
            st.session_state["history_page"] = page + 1
            get_predictions.clear()
            st.rerun()

    # ── Export ────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    csv = df.to_csv(index=False).encode()
    st.download_button(
        "⬇️ Export current page to CSV",
        data=csv,
        file_name=f"spectrumguard_history_page{page+1}.csv",
        mime="text/csv",
    )

else:
    st.info("No predictions found for the current filters. Try adjusting the label or page.")
