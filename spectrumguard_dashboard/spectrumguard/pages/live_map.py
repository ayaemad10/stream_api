"""
pages/live_map.py
-----------------
Live Map — plots alert locations on an interactive Folium/PyDeck map.
Falls back to a simple scatter table if mapping libraries are absent.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import random
import streamlit as st
from utils.api import get_alerts

# ── Header ────────────────────────────────────────────────────────
st.markdown("""
<div class="page-enter">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px;">
    <span class="live-dot"></span>
    <h1 style="margin:0;font-size:26px;letter-spacing:0.18em;color:#edf2f7;">
      LIVE THREAT MAP
    </h1>
  </div>
  <p style="color:#718096;font-size:13px;margin:0 0 24px 22px;">
    Geographic distribution of detected anomalies
  </p>
</div>
""", unsafe_allow_html=True)

# ── Fetch ─────────────────────────────────────────────────────────
with st.spinner("Loading alerts…"):
    alerts = get_alerts()

if not alerts:
    st.markdown("""
    <div class="alert-box alert-box--info">
      <span class="alert-label alert-label--info">NO ALERTS</span>
      <p style="margin:4px 0 0;color:#a0aec0;font-size:13px;">
        No alerts in the database yet. Run predictions first.
      </p>
    </div>""", unsafe_allow_html=True)
    st.stop()

# ── Enrich with mock coordinates if missing ──────────────────────
# (In production, real coordinates come from the SDR + GPS integration)
EGYPT_CITIES = [
    ("Cairo", 30.0444, 31.2357),
    ("Alexandria", 31.2001, 29.9187),
    ("Giza", 30.0131, 31.2089),
    ("Luxor", 25.6872, 32.6396),
    ("Aswan", 24.0889, 32.8998),
    ("Port Said", 31.2653, 32.3019),
    ("Mansoura", 31.0364, 31.3807),
    ("Tanta", 30.7865, 31.0004),
]

import pandas as pd

def enrich_alert(a: dict, idx: int) -> dict:
    loc = a.get("location", "Unknown")
    # Check if already has coords
    if a.get("lat") and a.get("lon"):
        return a
    # Deterministic city selection based on index
    city_name, lat, lon = EGYPT_CITIES[idx % len(EGYPT_CITIES)]
    # Small random jitter so dots don't pile up
    rng = random.Random(idx)
    return {
        **a,
        "lat": lat + rng.uniform(-0.15, 0.15),
        "lon": lon + rng.uniform(-0.15, 0.15),
        "city": city_name if loc == "Unknown" else loc,
    }

enriched = [enrich_alert(a, i) for i, a in enumerate(alerts)]
df = pd.DataFrame(enriched)

# ── Filters ───────────────────────────────────────────────────────
col_f1, col_f2 = st.columns(2)
with col_f1:
    labels_avail = ["All"] + sorted(df["label"].dropna().unique().tolist()) if "label" in df.columns else ["All"]
    label_filter = st.selectbox("Filter by label", labels_avail)
with col_f2:
    max_show = st.slider("Max markers", 10, len(enriched), min(50, len(enriched)))

if label_filter != "All" and "label" in df.columns:
    df = df[df["label"] == label_filter]
df = df.head(max_show)

# ── Stats strip ───────────────────────────────────────────────────
c1, c2, c3 = st.columns(3)
total_show = len(df)
jamming_count = len(df[df["label"] == "Jamming"]) if "label" in df.columns else 0
drone_count = len(df[df["label"] == "Drone"]) if "label" in df.columns else 0

with c1:
    st.markdown(f'<div class="status-card"><div class="label">Showing</div>'
                f'<div class="data-reading--md">{total_show}</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="status-card status-card--critical"><div class="label">Jamming</div>'
                f'<div class="data-reading--md" style="color:var(--critical-red);">{jamming_count}</div></div>',
                unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="status-card"><div class="label">Drone</div>'
                f'<div class="data-reading--md" style="color:var(--accent-violet);">{drone_count}</div></div>',
                unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Map rendering ─────────────────────────────────────────────────
try:
    import pydeck as pdk

    # Colour by label
    def label_to_rgb(label):
        return (
            [239, 68, 68, 200] if label == "Jamming" else
            [139, 92, 246, 200] if label == "Drone" else
            [16, 185, 129, 200]
        )

    df["color"] = df["label"].apply(label_to_rgb) if "label" in df.columns else [[0, 229, 255, 200]] * len(df)

    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df,
        get_position=["lon", "lat"],
        get_color="color",
        get_radius=8000,
        pickable=True,
        opacity=0.85,
        stroked=True,
        filled=True,
        radius_scale=1,
        radius_min_pixels=6,
        radius_max_pixels=40,
    )

    view_state = pdk.ViewState(
        latitude=df["lat"].mean(),
        longitude=df["lon"].mean(),
        zoom=5.5,
        pitch=0,
    )

    tooltip = {
        "html": "<b>🚨 {label}</b><br>Confidence: {confidence}<br>Location: {city}<br>{timestamp}",
        "style": {
            "backgroundColor": "#0c1628",
            "color": "#edf2f7",
            "border": "1px solid #2a2f3a",
            "fontSize": "13px",
        },
    }

    st.pydeck_chart(
        pdk.Deck(
            layers=[layer],
            initial_view_state=view_state,
            tooltip=tooltip,
            map_style="mapbox://styles/mapbox/dark-v10",
        )
    )

except ImportError:
    # Fallback: st.map (basic)
    st.info("PyDeck not installed — showing basic map. Run `pip install pydeck` for full map.")
    map_df = df[["lat", "lon"]].rename(columns={"lat": "latitude", "lon": "longitude"})
    st.map(map_df)

# ── Alert details table ────────────────────────────────────────────
st.markdown("### 📋 Alert Details")
cols_show = [c for c in ["timestamp", "label", "confidence", "city", "location", "alert_type"] if c in df.columns]
st.dataframe(df[cols_show] if cols_show else df, use_container_width=True, hide_index=True)
