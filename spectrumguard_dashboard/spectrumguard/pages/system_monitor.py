"""
pages/system_monitor.py
-----------------------
System Monitor — CPU, RAM, disk, API health, and model status.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import time
import streamlit as st
from utils.api import health_check, get_statistics, set_api_base

# ── Header ────────────────────────────────────────────────────────
st.markdown("""
<div class="page-enter">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px;">
    <span class="live-dot"></span>
    <h1 style="margin:0;font-size:26px;letter-spacing:0.18em;color:#edf2f7;">
      SYSTEM MONITOR
    </h1>
  </div>
  <p style="color:#718096;font-size:13px;margin:0 0 24px 22px;">
    Backend API health, resource utilisation, and model metadata
  </p>
</div>
""", unsafe_allow_html=True)

# ── Auto-refresh toggle ───────────────────────────────────────────
auto_refresh = st.toggle("🔄 Auto-refresh (10s)", value=False)
if auto_refresh:
    st.markdown('<meta http-equiv="refresh" content="10">', unsafe_allow_html=True)

# ── API Health ────────────────────────────────────────────────────
st.markdown("### 🌐 API Status")
with st.spinner("Pinging API…"):
    t0 = time.perf_counter()
    health = health_check()
    ping_ms = int((time.perf_counter() - t0) * 1000)

status = health.get("status", "offline")
api_ts = health.get("timestamp", "—")

is_online = status == "ok"
dot_class = "system-status-online" if is_online else "system-status-offline"
label_txt = "ONLINE" if is_online else "OFFLINE"
status_color = "var(--safe-green)" if is_online else "var(--critical-red)"

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(f"""
    <div class="status-card {'glow-safe' if is_online else 'glow-critical'}">
      <div class="label">API Status</div>
      <div class="{dot_class}" style="font-size:14px;font-weight:700;margin-top:4px;">
        {label_txt}
      </div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="status-card">
      <div class="label">Round-Trip Latency</div>
      <div class="data-reading--md" style="color:var(--accent-cyan);">{ping_ms} ms</div>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""
    <div class="status-card">
      <div class="label">Last Checked</div>
      <div class="text-mono-bold" style="font-size:13px;">{api_ts[:19].replace('T',' ') if api_ts != '—' else '—'}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Local System Resources ────────────────────────────────────────
st.markdown("### 💻 Host Resources")

try:
    import psutil

    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    r1, r2, r3 = st.columns(3)
    with r1:
        cpu_color = "var(--critical-red)" if cpu > 80 else "var(--warning-yellow)" if cpu > 60 else "var(--safe-green)"
        st.markdown(f"""
        <div class="status-card">
          <div class="label">CPU Usage</div>
          <div class="data-reading--md" style="color:{cpu_color};">{cpu:.1f}%</div>
          <div style="background:#1a2540;border-radius:4px;height:6px;margin-top:8px;">
            <div style="background:{cpu_color};width:{cpu:.1f}%;height:6px;border-radius:4px;"></div>
          </div>
        </div>""", unsafe_allow_html=True)
    with r2:
        ram_pct = ram.percent
        ram_color = "var(--critical-red)" if ram_pct > 85 else "var(--warning-yellow)" if ram_pct > 70 else "var(--safe-green)"
        ram_used = ram.used / 1024**3
        ram_total = ram.total / 1024**3
        st.markdown(f"""
        <div class="status-card">
          <div class="label">RAM Usage</div>
          <div class="data-reading--md" style="color:{ram_color};">{ram_pct:.1f}%</div>
          <div class="text-muted text-small">{ram_used:.1f} / {ram_total:.1f} GB</div>
          <div style="background:#1a2540;border-radius:4px;height:6px;margin-top:8px;">
            <div style="background:{ram_color};width:{ram_pct:.1f}%;height:6px;border-radius:4px;"></div>
          </div>
        </div>""", unsafe_allow_html=True)
    with r3:
        disk_pct = disk.percent
        disk_color = "var(--critical-red)" if disk_pct > 90 else "var(--warning-yellow)" if disk_pct > 75 else "var(--safe-green)"
        disk_used = disk.used / 1024**3
        disk_total = disk.total / 1024**3
        st.markdown(f"""
        <div class="status-card">
          <div class="label">Disk Usage</div>
          <div class="data-reading--md" style="color:{disk_color};">{disk_pct:.1f}%</div>
          <div class="text-muted text-small">{disk_used:.1f} / {disk_total:.1f} GB</div>
          <div style="background:#1a2540;border-radius:4px;height:6px;margin-top:8px;">
            <div style="background:{disk_color};width:{disk_pct:.1f}%;height:6px;border-radius:4px;"></div>
          </div>
        </div>""", unsafe_allow_html=True)

    # CPU per-core
    with st.expander("📊 Per-Core CPU"):
        per_core = psutil.cpu_percent(percpu=True)
        cols = st.columns(min(len(per_core), 8))
        for i, pct in enumerate(per_core[:8]):
            with cols[i % len(cols)]:
                st.metric(f"Core {i}", f"{pct:.0f}%")

except ImportError:
    st.info("Install `psutil` for system resource monitoring: `pip install psutil`")

st.markdown("<br>", unsafe_allow_html=True)

# ── Database Stats ────────────────────────────────────────────────
st.markdown("### 🗄️ Database Statistics")
with st.spinner("Loading stats…"):
    stats = get_statistics()

s1, s2, s3, s4 = st.columns(4)
with s1:
    st.markdown(f'<div class="status-card"><div class="label">Total Signals</div>'
                f'<div class="data-reading--md">{stats.get("total_signals",0):,}</div></div>',
                unsafe_allow_html=True)
with s2:
    st.markdown(f'<div class="status-card"><div class="label">Total Alerts</div>'
                f'<div class="data-reading--md" style="color:var(--critical-red);">{stats.get("alert_count",0):,}</div></div>',
                unsafe_allow_html=True)
with s3:
    st.markdown(f'<div class="status-card"><div class="label">AI Reports</div>'
                f'<div class="data-reading--md" style="color:var(--accent-cyan);">{stats.get("report_count",0):,}</div></div>',
                unsafe_allow_html=True)
with s4:
    thresh = stats.get("alert_threshold", 0.75)
    st.markdown(f'<div class="status-card"><div class="label">Alert Threshold</div>'
                f'<div class="data-reading--md" style="color:var(--accent-lime);">{thresh:.0%}</div></div>',
                unsafe_allow_html=True)

# ── Model info ────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("### 🧠 AI Model Info")

model_info = {
    "Architecture": "EfficientNetB0 + ViT Ensemble",
    "Dataset": "RadioML 2018.01A",
    "Training Samples": "2.5 million I/Q samples",
    "Input Size": "224 × 224 × 3 (spectrogram)",
    "Output Classes": "Normal · Jamming · Drone",
    "Accuracy": "89–94% on test set",
    "Inference Latency": "< 1 second (no GPU required)",
    "Framework": "TensorFlow / Keras",
    "Model File": "best_model.keras",
}

import pandas as pd
df_model = pd.DataFrame(list(model_info.items()), columns=["Property", "Value"])
st.dataframe(df_model, use_container_width=True, hide_index=True)

# ── API Configuration ─────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("### ⚙️ API Configuration")

current_url = st.session_state.get("api_base_url", "http://localhost:8000")
new_url = st.text_input("API Base URL", value=current_url)
if st.button("💾 Update API URL"):
    set_api_base(new_url)
    health_check.clear()
    st.success(f"API URL updated to: {new_url}")
    st.rerun()
