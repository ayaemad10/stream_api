# SpectrumGuard — Streamlit Dashboard
**AI-Powered Spectrum Anomaly Detection | ITC-Egypt 2026**

## Structure
```
spectrumguard/
├── app.py                   # Main entry point & navigation shell
├── requirements.txt
├── assets/
│   └── css/                 # All SpectrumGuard CSS files
│       ├── theme.css
│       ├── typography.css
│       ├── style.css
│       ├── components.css
│       ├── animations.css
│       └── responsive.css
├── utils/
│   ├── api.py               # FastAPI client functions
│   └── style_loader.py      # CSS injection helper
└── pages/
    ├── home.py              # Dashboard overview & KPIs
    ├── realtime.py          # Live prediction (image / IQ upload)
    ├── live_map.py          # Geographic alert map
    ├── alerts_log.py        # Filterable alerts table
    ├── analytics.py         # Charts & statistics
    ├── history.py           # Paginated prediction history
    ├── reports.py           # AI-generated threat reports
    ├── agentchat.py         # LLM chat interface
    └── system_monitor.py    # CPU, RAM, API health
```

## Setup

```bash
# 1. Start the FastAPI backend first
cd spectrum_backend
pip install -r requirements.txt
python main.py          # runs on http://localhost:8000

# 2. Install dashboard dependencies
cd spectrumguard
pip install -r requirements.txt

# 3. Run the dashboard
streamlit run app.py
```

## Configuration
- **API URL**: Set in the sidebar (default: `http://localhost:8000`)
- The dashboard detects API health automatically and shows status in the sidebar.

## Pages
| Page | Description |
|------|-------------|
| 🏠 Home | KPI overview, recent alerts, signal distribution |
| 📡 Real-Time | Upload spectrogram / paste IQ samples → instant classification |
| 🗺️ Live Map | PyDeck geographic alert map |
| 🚨 Alerts Log | Searchable, filterable full alert table |
| 📊 Analytics | Bar/line charts, SNR distribution, trends |
| 🕒 History | Paginated prediction log with export |
| 📝 Reports | AI-generated per-signal threat reports |
| 🤖 AI Chat | Multi-turn natural-language agent (Ollama/LLM) |
| ⚙️ Monitor | CPU, RAM, disk, API latency, model metadata |

## Team
**Team Leader**: Goda Emad — ITC-Egypt 2026  
GitHub: [ITC-Egypt-2026-Spectrum-Anomaly-Detection](https://github.com/Goda-Emad/ITC-Egypt-2026-Spectrum-Anomaly-Detection)
