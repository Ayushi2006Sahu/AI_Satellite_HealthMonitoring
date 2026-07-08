🛰️ Satellite Health Monitor — AI-Based Space Weather & Anomaly Dashboard
An intelligent, real-time dashboard for monitoring satellite and space-weather health, detecting anomalies in geomagnetic activity, and forecasting future risk using predictive analytics.

Space weather events — geomagnetic storms, solar flares, and shifts in the KP Index — can directly impact satellite operations, communication systems, and power grids. This project ingests historical and near-real-time space weather event data, classifies event severity, flags statistical anomalies, and visualizes system health trends through an interactive dashboard, giving operators an at-a-glance view of overall satellite/system health.

🚀 Key Features
- **Real-Time Event Monitoring**: Tracks and aggregates space weather events (geomagnetic storms, KP Index readings, etc.) with live counts of total events, anomalies, and normal readings.
- **System Health Gauge**: A single, glanceable gauge score summarizing overall system health against a target threshold, color-coded (red/yellow/green) for quick risk assessment.
- **Automated Anomaly Detection**: Automatically flags statistically abnormal readings (e.g., high KP Index spikes) and surfaces them separately from normal event volume.
- **Critical Alerts Feed**: Surfaces the most severe recent events (e.g., Geomagnetic Storms with KP Index ≥ 6) as ranked, timestamped critical alerts with storm classification (G0–G5 scale).
- **Event Timeline & Trend Visualization**: Interactive time-series chart plotting KP Index over time, segmented by event type, to visualize storm frequency and intensity trends.
- **Event Type & Anomaly Breakdown**: Pie chart and bar chart visualizations showing the distribution of event types and the proportion of anomalous vs. normal readings.
- **Predictive Analysis & Forecasting**: Actual vs. Predicted KP Index chart comparing historical readings against a forecasting model to anticipate upcoming space weather activity.
- **Detailed Event Log**: Sortable, color-coded (heatmap-style) table of recent events with begin time, event type, class type, and KP Index for granular inspection.

🛠️ Technology Stack
- **Language**: Python
- **Data Processing**: Pandas/NumPy for ingestion, cleaning, and KP Index anomaly scoring
- **Dashboard/Visualization**: Interactive dashboard (Streamlit) with Plotly-based charts (line, pie, bar) and gauge components
- **Forecasting**: Time-series predictive logic for Actual vs. Predicted KP Index analysis
- **Data Source**: `space_weather_unified.csv` — unified historical space weather event dataset
- **Deployment**: Hosted via ngrok tunnel for shareable live access

📂 Directory Structure
```
satellite-health-monitor/
├── app.py                       # Main dashboard application (data loading, anomaly detection,
│                                 # forecasting, and all visualizations)
├── space_weather_unified.csv    # Unified space weather event dataset
├── Screenshot 2026-02-01 080005.png   # Dashboard preview
├── Screenshot 2026-02-01 080044.png   # Dashboard preview
├── space_result.pdf              # Exported dashboard report
└── README.md                     # This file
```

⚡ Quick Start Guide
```bash
# Clone the repository
git clone https://github.com/Ayushi2006Sahu/<repo-name>.git
cd <repo-name>

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
streamlit run app.py
```
Once running, open the dashboard URL (typically `http://localhost:8501`) in your browser to view live satellite health metrics.

📊 Sample Dashboard Snapshot
As of the latest run, the dashboard tracked:
- **1,743** total space weather events ingested
- **41** flagged anomalies
- **1,702** events classified as normal
- **91.7%** of events belonging to the dominant event type (Geomagnetic Storms), with the remainder split across minor categories
- Multiple **critical alerts** for high-KP-Index Geomagnetic Storms (KP Index up to 8.00, classified G0)

📚 Reference: KP Index & Storm Classification
The KP Index is a standard scale (0–9) measuring geomagnetic activity:
- **KP 0–4**: Quiet to unsettled conditions
- **KP 5+ (G1–G5)**: Storm-level activity, with higher values indicating stronger geomagnetic disturbances and greater potential impact on satellites and communication systems

Author — Ayushi Sahu
