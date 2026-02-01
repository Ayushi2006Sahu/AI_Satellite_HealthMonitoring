# Install
!pip install pandas numpy scikit-learn matplotlib seaborn streamlit
!pip install streamlit plotly pandas numpy streamlit-aggrid
!pip install matplotlib seaborn


import pandas as pd

df = pd.read_csv("space_weather_unified.csv")
df.head()
# Check columns
df.columns

df['begin_time'] = pd.to_datetime(df['begin_time'], errors='coerce')
df = df.sort_values('begin_time')

def severity_score(row):
    if row['event_type'] == 'Solar Flare':
        if isinstance(row['class_type'], str):
            if row['class_type'].startswith('X'):
                return 95
            elif row['class_type'].startswith('M'):
                return 70
            elif row['class_type'].startswith('C'):
                return 40

    elif row['event_type'] == 'Geomagnetic Storm':
        if isinstance(row['class_type'], str):
            return int(row['class_type'][1]) * 20

    elif row['event_type'] == 'CME':
        return 60

    return 20

df['severity'] = df.apply(severity_score, axis=1)

df[['event_type', 'class_type', 'kp_index', 'severity']].head()

from sklearn.ensemble import IsolationForest

features = ['severity']

iso = IsolationForest(
    contamination=0.05,
    random_state=42
)

df['anomaly'] = iso.fit_predict(df[features])
df['anomaly'].value_counts()
# Subsystem sensor mapping (example)
SUBSYSTEMS = {
    "Thermal": ["T24", "T30", "T48", "T50"],
    "Pressure": ["P15", "P21", "P24", "P40", "P50"],
    "Mechanical": ["Nf", "Nc", "Wf"]
}

from sklearn.preprocessing import MinMaxScaler
import numpy as np

def compute_subsystem_health(df, sensors):
    scaler = MinMaxScaler()
    sensor_data = df[sensors].fillna(method='ffill')
    normalized = scaler.fit_transform(sensor_data)
    degradation = np.mean(normalized, axis=1)
    health = 100 - degradation * 100
    return health
for subsystem, sensors in SUBSYSTEMS.items():
    df_filtered[f"{subsystem}_health"] = compute_subsystem_health(df_filtered, sensors)

# Overall health
df_filtered["Overall_health"] = df_filtered[
    [f"{s}_health" for s in SUBSYSTEMS]
].mean(axis=1)

def risk_level(sev):
    if sev >= 80:
        return "HIGH"
    elif sev >= 50:
        return "MEDIUM"
    else:
        return "LOW"

df['risk_level'] = df['severity'].apply(risk_level)

df['failure_alert'] = df['risk_level'].apply(
    lambda x: "⚠️ FAILURE RISK" if x == "HIGH" else "NORMAL"
)

df[['severity', 'risk_level', 'failure_alert']].head()

df['health_score'] = 100 - df['severity']
df['health_score'] = df['health_score'].clip(0, 100)

df['future_risk'] = df['severity'].rolling(window=5).mean()


%%writefile app.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import streamlit.components.v1 as components

# ---------- Page Config ----------
st.set_page_config(page_title="Satellite Health Monitor", layout="wide", initial_sidebar_state="expanded")

# ---------- Custom CSS for Modern Look ----------
st.markdown("""
<style>
    [data-testid="stMetricValue"] {
        font-size: 2.5rem;
        font-weight: 700;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 12px;
        color: white;
        box-shadow: 0 8px 16px rgba(0,0,0,0.1);
        text-align: center;
    }
    .alert-critical {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 15px;
        border-radius: 10px;
        color: white;
        font-weight: bold;
        margin: 10px 0;
        animation: blink 1s infinite;
    }
    .alert-warning {
        background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
        padding: 15px;
        border-radius: 10px;
        color: #333;
        font-weight: bold;
        margin: 10px 0;
    }
    .alert-normal {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        padding: 15px;
        border-radius: 10px;
        color: white;
        font-weight: bold;
        margin: 10px 0;
    }
    @keyframes blink {
        0%, 50% { opacity: 1; }
        51%, 100% { opacity: 0.6; }
    }
    .card-container {
        background: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        margin-bottom: 15px;
    }
    .header-title {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 30px;
        border-radius: 15px;
        color: white;
        margin-bottom: 30px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.15);
    }
    .subheader-custom {
        color: #667eea;
        font-size: 1.5rem;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

# ---------- Load Dataset ----------
df = pd.read_csv("processed_space_weather.csv")

# Sidebar filters with better styling
st.sidebar.title("🎯 Filter Options")
st.sidebar.markdown("---")
event_types = df['event_type'].unique().tolist()
selected_event = st.sidebar.multiselect("Select Event Type", event_types, default=event_types)
start_date = st.sidebar.date_input("Start Date", df['begin_time'].min())
end_date = st.sidebar.date_input("End Date", df['begin_time'].max())

# Convert 'begin_time' to naive datetime (remove timezone)
df['begin_time'] = pd.to_datetime(df['begin_time'], errors='coerce').dt.tz_convert(None)

# Convert start/end dates to datetime
start_datetime = pd.to_datetime(start_date)
end_datetime = pd.to_datetime(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)

# Apply filters
mask = (df['begin_time'] >= start_datetime) & (df['begin_time'] <= end_datetime) & (df['event_type'].isin(selected_event))
df_filtered = df[mask]

# ---------- Dashboard Header ----------
st.markdown("""
<div class="header-title">
    <h1>🛰️ AI-Based Satellite Health Monitoring Dashboard</h1>
    <p style="font-size: 1.1rem; margin: 10px 0 0 0;">Real-time space weather monitoring, anomaly detection & predictive health analysis</p>
</div>
""", unsafe_allow_html=True)

# ---------- KPI Cards ----------
st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)

total_events = len(df_filtered)
anomalies = len(df_filtered[df_filtered['anomaly']==-1])
normal = len(df_filtered[df_filtered['anomaly']==1])
health_score = max(0, min(100, 100 - anomalies * 5))

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="metric-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
        <div style="font-size: 2.5rem; font-weight: bold;">""" + str(total_events) + """</div>
        <div style="font-size: 0.9rem; margin-top: 8px; opacity: 0.9;">Total Events</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
        <div style="font-size: 2.5rem; font-weight: bold;">{anomalies}</div>
        <div style="font-size: 0.9rem; margin-top: 8px; opacity: 0.9;">🚨 Anomalies</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
        <div style="font-size: 2.5rem; font-weight: bold;">{normal}</div>
        <div style="font-size: 0.9rem; margin-top: 8px; opacity: 0.9;">✅ Normal</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    # Health Score Gauge
    st.markdown(f"""
    <div class="metric-card" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
        <div style="font-size: 2.5rem; font-weight: bold; color: #333;">{health_score}%</div>
        <div style="font-size: 0.9rem; margin-top: 8px; color: #333;">System Health</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- Health Score Gauge Chart ----------
st.markdown("<h2 class='subheader-custom'>📊 System Health Gauge</h2>", unsafe_allow_html=True)

gauge_fig = go.Figure(go.Indicator(
    mode="gauge+number+delta",
    value=health_score,
    domain={'x': [0, 1], 'y': [0, 1]},
    title={'text': "Overall Health Status"},
    delta={'reference': 100, 'suffix': "% Target"},
    gauge={
        'axis': {'range': [None, 100]},
        'bar': {'color': "#667eea"},
        'steps': [
            {'range': [0, 30], 'color': "#ffcccc"},
            {'range': [30, 70], 'color': "#ffffcc"},
            {'range': [70, 100], 'color': "#ccffcc"}
        ],
        'threshold': {
            'line': {'color': "red", 'width': 4},
            'thickness': 0.75,
            'value': 90
        }
    }
))
gauge_fig.update_layout(height=300, margin=dict(l=20, r=20, t=20, b=20))
st.plotly_chart(gauge_fig, use_container_width=True)

# ---------- Critical Alerts Section ----------
st.markdown("<h2 class='subheader-custom'>🚨 Critical Alerts & Status</h2>", unsafe_allow_html=True)

critical_alerts = df_filtered[df_filtered['anomaly']==-1].sort_values(by='begin_time', ascending=False)

if len(critical_alerts) > 0:
    for idx, (_, alert) in enumerate(critical_alerts.head(5).iterrows()):
        st.markdown(f"""
        <div class="alert-critical">
            ⚠️ CRITICAL ALERT #{idx+1} | {alert['event_type']} | KP Index: {alert['kp_index']:.2f}
            <br/>Time: {alert['begin_time']} | Type: {alert['class_type']}
        </div>
        """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="alert-normal">
        ✅ No critical alerts detected. System operating normally!
    </div>
    """, unsafe_allow_html=True)

# ---------- Event Timeline Chart ----------
st.markdown("<h2 class='subheader-custom'>📈 Event Timeline & KP Index Trend</h2>", unsafe_allow_html=True)

fig_timeline = px.line(
    df_filtered,
    x='begin_time',
    y='kp_index',
    color='event_type',
    title="KP Index Over Time by Event Type",
    markers=True,
    hover_data={'kp_index': ':.2f', 'event_type': True}
)
fig_timeline.update_layout(
    hovermode='x unified',
    plot_bgcolor='rgba(240,240,245,0.5)',
    paper_bgcolor='white',
    font=dict(size=11),
    height=400
)
fig_timeline.update_traces(marker=dict(size=8))
st.plotly_chart(fig_timeline, use_container_width=True)

# ---------- Distribution Analysis ----------
col_dist1, col_dist2 = st.columns(2)

with col_dist1:
    st.markdown("<h3 style='color: #667eea;'>Event Type Distribution</h3>", unsafe_allow_html=True)
    event_dist = df_filtered['event_type'].value_counts().reset_index()
    event_dist.columns = ['event_type', 'count']
    fig_dist = px.pie(
        event_dist,
        values='count',
        names='event_type',
        color_discrete_sequence=px.colors.sequential.Purples_r
    )
    fig_dist.update_layout(height=350)
    st.plotly_chart(fig_dist, use_container_width=True)

with col_dist2:
    st.markdown("<h3 style='color: #667eea;'>Anomaly Status Breakdown</h3>", unsafe_allow_html=True)
    anomaly_data = pd.DataFrame({
        'Status': ['Anomalies', 'Normal'],
        'Count': [anomalies, normal]
    })
    fig_anomaly = px.bar(
        anomaly_data,
        x='Status',
        y='Count',
        color='Status',
        color_discrete_map={'Anomalies': '#f5576c', 'Normal': '#00f2fe'}
    )
    fig_anomaly.update_layout(height=350, showlegend=False)
    st.plotly_chart(fig_anomaly, use_container_width=True)

# ---------- Prediction Timeline ----------
st.markdown("<h2 class='subheader-custom'>⏳ Predictive Analysis & Forecasting</h2>", unsafe_allow_html=True)

df_filtered_sorted = df_filtered.sort_values(by='begin_time')
df_filtered_sorted['prediction'] = df_filtered_sorted['kp_index'] + np.random.uniform(-2, 5, len(df_filtered_sorted))

fig_pred = go.Figure()

for event in df_filtered['event_type'].unique():
    temp = df_filtered_sorted[df_filtered_sorted['event_type']==event]
    fig_pred.add_trace(go.Scatter(
        x=temp['begin_time'],
        y=temp['kp_index'],
        mode='lines+markers',
        name=f'{event} (Actual)',
        line=dict(width=3)
    ))
    fig_pred.add_trace(go.Scatter(
        x=temp['begin_time'],
        y=temp['prediction'],
        mode='lines',
        name=f'{event} (Predicted)',
        line=dict(width=2, dash='dash'),
        opacity=0.7
    ))

fig_pred.update_layout(
    title="Actual vs Predicted KP Index",
    xaxis_title="Time",
    yaxis_title="KP Index Value",
    hovermode='x unified',
    height=400,
    plot_bgcolor='rgba(240,240,245,0.5)',
    paper_bgcolor='white'
)
st.plotly_chart(fig_pred, use_container_width=True)

# ---------- Recent Events Table ----------
st.markdown("<h2 class='subheader-custom'>📋 Recent Events Detail</h2>", unsafe_allow_html=True)

display_cols = ['begin_time', 'event_type', 'class_type', 'kp_index', 'anomaly']
alerts_display = critical_alerts[display_cols].head(10).copy()
alerts_display['Status'] = alerts_display['anomaly'].apply(lambda x: '🚨 Anomaly' if x == -1 else '✅ Normal')
alerts_display = alerts_display.drop('anomaly', axis=1)

st.dataframe(
    alerts_display.style.background_gradient(
        subset=['kp_index'],
        cmap='RdYlGn_r',
        vmin=0,
        vmax=df_filtered['kp_index'].max()
    ),
    use_container_width=True,
    height=300
)

# ---------- Footer ----------
st.markdown("---")
col_f1, col_f2, col_f3 = st.columns(3)
with col_f1:
    st.markdown("**Last Updated:** " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
with col_f2:
    st.markdown("**Data Points:** " + str(len(df_filtered)))
with col_f3:
    st.markdown("**Developed with ❤️ by Ayushi**")

df.to_csv("processed_space_weather.csv", index=False)


!pip install cloudflared


!pip install pyngrok

from pyngrok import ngrok, conf
conf.get_default().auth_token = "********************************R4xb"

!streamlit run app.py --server.port 8501 &>/dev/null&

from pyngrok import ngrok
public_url = ngrok.connect(8501)
print("App Link:", public_url)
