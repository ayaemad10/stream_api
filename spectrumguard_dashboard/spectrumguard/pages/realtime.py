"""
pages/realtime.py
-----------------
Real-Time Prediction — upload a spectrogram image or paste IQ data,
call /predict, and show the classification result with confidence.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import json
import streamlit as st
from utils.api import predict

# ── Header ────────────────────────────────────────────────────────
st.markdown("""
<div class="page-enter">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px;">
    <span class="live-dot"></span>
    <h1 style="margin:0;font-size:26px;letter-spacing:0.18em;color:#edf2f7;">
      REAL-TIME PREDICTION
    </h1>
  </div>
  <p style="color:#718096;font-size:13px;margin:0 0 24px 22px;">
    Upload a spectrogram image or provide raw I/Q samples for instant AI classification
  </p>
</div>
""", unsafe_allow_html=True)

# ── Input Mode ────────────────────────────────────────────────────
mode = st.radio(
    "Input mode",
    ["📷 Spectrogram Image", "📻 IQ Samples (JSON)"],
    horizontal=True,
)

col_input, col_params = st.columns([2, 1])

with col_params:
    st.markdown("#### ⚙️ Parameters")
    frequency = st.number_input("Frequency (MHz)", value=433.0, step=0.1, format="%.1f")
    snr = st.number_input("SNR (dB)", value=10.0, step=0.5, format="%.1f")
    source = st.text_input("Source / Sensor ID", value="RTL-SDR")
    alert_type = st.selectbox("Alert Channel", ["email", "whatsapp", "sound"])
    location = st.text_input("Location", value="Cairo, Egypt")

with col_input:
    file_bytes = None
    iq_samples = None

    if mode == "📷 Spectrogram Image":
        st.markdown("#### 🖼️ Upload Spectrogram")
        uploaded = st.file_uploader(
            "Drop PNG/JPEG spectrogram here",
            type=["png", "jpg", "jpeg"],
            label_visibility="collapsed",
        )
        if uploaded:
            file_bytes = uploaded.read()
            st.image(file_bytes, caption="Uploaded spectrogram", use_container_width=True)

    else:
        st.markdown("#### 📡 IQ Samples (interleaved I/Q floats)")
        sample_json = st.text_area(
            "Paste JSON array",
            value="[0.12, -0.34, 0.56, 0.78, -0.91, 0.23, 0.45, -0.67]",
            height=140,
            label_visibility="collapsed",
        )
        try:
            iq_samples = json.loads(sample_json)
            st.success(f"✅ {len(iq_samples)} values loaded")
        except json.JSONDecodeError:
            st.error("⚠️ Invalid JSON array")
            iq_samples = None

# ── Run Prediction ────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
run = st.button("🚀 Run Classification", type="primary", use_container_width=True)

if run:
    if file_bytes is None and iq_samples is None:
        st.error("Please provide a spectrogram image or IQ samples first.")
    else:
        with st.spinner("Running AI inference…"):
            result = predict(
                file_bytes=file_bytes,
                filename=getattr(uploaded, "name", "spectrogram.png") if file_bytes else "signal.png",
                iq_samples=iq_samples,
                frequency=frequency,
                snr=snr,
                source=source,
                alert_type=alert_type,
                location=location,
            )

        if result:
            label = result.get("label", "Unknown")
            confidence = result.get("confidence", 0.0)
            inference_ms = result.get("inference_time_ms", 0)
            alert_triggered = result.get("alert_triggered", False)
            report = result.get("report")
            analysis = result.get("analysis", "")

            # Colour by label
            label_colors = {
                "Normal": ("var(--safe-green)", "status-card--safe", "glow-safe"),
                "Jamming": ("var(--critical-red)", "status-card--critical", "glow-critical"),
                "Drone": ("var(--accent-violet)", "status-card--warning", "pulse-warning"),
            }
            color, card_class, anim_class = label_colors.get(
                label, ("var(--accent-cyan)", "", "pulse-live")
            )

            st.markdown("---")
            st.markdown("### 🎯 Classification Result")

            r1, r2, r3 = st.columns(3)
            with r1:
                st.markdown(f"""
                <div class="status-card {card_class} {anim_class}" style="text-align:center;">
                  <div class="label">Detected Class</div>
                  <div style="font-size:48px;margin:8px 0;">
                    {"⚠️" if label=="Jamming" else "🛸" if label=="Drone" else "✅"}
                  </div>
                  <div class="data-reading--md" style="color:{color};font-size:28px;">{label}</div>
                </div>""", unsafe_allow_html=True)

            with r2:
                pct = int(confidence * 100)
                st.markdown(f"""
                <div class="status-card" style="text-align:center;">
                  <div class="label">Confidence</div>
                  <div class="data-reading--lg" style="color:{color};">{pct}%</div>
                  <div class="text-muted text-small">Signal #{result.get('signal_id','—')}</div>
                </div>""", unsafe_allow_html=True)

            with r3:
                st.markdown(f"""
                <div class="status-card" style="text-align:center;">
                  <div class="label">Inference Time</div>
                  <div class="data-reading--lg" style="color:var(--accent-cyan);">{inference_ms}ms</div>
                  <div class="text-muted text-small">{'🚨 Alert triggered' if alert_triggered else '✅ No alert'}</div>
                </div>""", unsafe_allow_html=True)

            # Confidence bar
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f"**Confidence: {pct}%**")
            st.progress(confidence)

            # Alert banner
            if alert_triggered:
                st.markdown(f"""
                <div class="alert-box alert-box--critical glow-critical" style="margin-top:12px;">
                  <span class="alert-label alert-label--critical animate-blink">🚨 ALERT TRIGGERED</span>
                  <p style="margin:4px 0 0;color:#a0aec0;font-size:13px;">
                    Alert ID #{result.get('alert_id','—')} · Channel: {alert_type} · Location: {location}
                  </p>
                </div>""", unsafe_allow_html=True)

            # Analysis
            if analysis:
                st.markdown("#### 🤖 AI Analysis")
                st.info(analysis)

            # Report
            if report:
                with st.expander("📝 Full AI Report", expanded=False):
                    st.markdown(report)

            # Raw JSON
            with st.expander("🔍 Raw API Response", expanded=False):
                st.json(result)
