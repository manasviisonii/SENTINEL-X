# FILE: src/dashboard_app.py
import os
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from PIL import Image

st.set_page_config(
    page_title="Sentinel X | Surveillance Analytics",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
:root{
  --bg:#0d0b0d; --panel:#171317; --panel2:#21191d; --wine:#6f2335;
  --wine2:#8b3149; --copper:#c68a52; --cream:#f3e8dc; --muted:#a89ba0;
  --line:rgba(198,138,82,.17); --amber:#d8a044; --purple:#a879bd; --red:#d85f61;
}
html,body,[class*="css"]{font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
.stApp{
  color:var(--cream);
  background:
    radial-gradient(circle at 12% 3%,rgba(111,35,53,.23),transparent 26%),
    radial-gradient(circle at 90% 7%,rgba(198,138,82,.10),transparent 24%),
    linear-gradient(180deg,#0c0a0c 0%,#100d10 55%,#0c0b0d 100%);
}
/* Preserve Streamlit sidebar toggle while keeping the header unobtrusive. */
header[data-testid="stHeader"] {
  height: 3.25rem !important;
  min-height: 3.25rem !important;
  visibility: visible !important;
  background: transparent !important;
  border: 0 !important;
  pointer-events: none;
}
header[data-testid="stHeader"] button,
header[data-testid="stHeader"] [data-testid="stSidebarCollapsedControl"] {
  visibility: visible !important;
  pointer-events: auto !important;
}
[data-testid="stSidebarCollapsedControl"] {
  display: flex !important;
  visibility: visible !important;
  position: relative;
  z-index: 100000;
}
[data-testid="stSidebarCollapseButton"] {
  visibility: visible !important;
}
[data-testid="stDecoration"] { display:none !important; }

/* Keep both the main dashboard and sidebar fully scrollable */
[data-testid="stAppViewContainer"]{overflow-y:auto!important;}
[data-testid="stAppViewContainer"]>.main{overflow-y:auto!important;}
section[data-testid="stSidebar"]>div{overflow-y:auto!important;max-height:100vh!important;}

.block-container{max-width:1500px;padding-top:1.2rem!important;padding-bottom:4rem!important}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#171217,#0f0d10);border-right:1px solid var(--line)}
section[data-testid="stSidebar"] *{color:#eee3dc}
.stTextInput input,.stSelectbox [data-baseweb="select"]>div,.stMultiSelect [data-baseweb="select"]>div{
  background:#151115!important;color:#f3e8dc!important;border-color:rgba(198,138,82,.22)!important;border-radius:11px!important
}
.stButton>button,.stDownloadButton>button{
  width:100%;min-height:2.7rem;border-radius:11px;border:1px solid rgba(198,138,82,.26);
  background:linear-gradient(135deg,#6f2335,#4e1c29);color:#fff6ee;font-weight:760
}
.stButton>button:hover,.stDownloadButton>button:hover{background:linear-gradient(135deg,#873149,#632235);border-color:rgba(224,173,120,.45)}
div[data-testid="stMetric"]{
  background:linear-gradient(180deg,rgba(34,27,31,.96),rgba(21,17,21,.96));
  border:1px solid var(--line);border-radius:18px;padding:1.1rem 1.15rem;box-shadow:0 12px 28px rgba(0,0,0,.17)
}
div[data-testid="stMetric"] label{color:var(--muted)!important}
div[data-testid="stMetricValue"]{color:#f7ede4}
div[data-testid="stPlotlyChart"],div[data-testid="stDataFrame"]{
  border:1px solid var(--line);border-radius:18px;overflow:hidden;box-shadow:0 10px 28px rgba(0,0,0,.18)
}
[data-testid="stImage"] img{border-radius:16px;border:1px solid var(--line);box-shadow:0 10px 26px rgba(0,0,0,.23)}
.stAlert{border-radius:13px;border:1px solid rgba(198,138,82,.12)}
footer{visibility:hidden}
.intro-shell{
  min-height:74vh;display:flex;align-items:center;padding:4.2rem;position:relative;overflow:hidden;
  background:linear-gradient(145deg,rgba(35,27,31,.93),rgba(18,15,18,.95));border:1px solid var(--line);
  border-radius:26px;box-shadow:0 24px 60px rgba(0,0,0,.30)
}
.intro-shell:before{
  content:"";position:absolute;right:-80px;top:-130px;width:430px;height:430px;border-radius:50%;
  border:1px solid rgba(198,138,82,.2);box-shadow:0 0 0 46px rgba(198,138,82,.024),0 0 0 92px rgba(111,35,53,.035)
}
.micro{color:#dfab77;text-transform:uppercase;letter-spacing:.18em;font-size:.72rem;font-weight:800}
.intro-title{font-size:clamp(3rem,7vw,6.5rem);line-height:.92;letter-spacing:-.055em;font-weight:860;margin:.8rem 0 1.35rem;color:#f6eee6;position:relative;z-index:1}
.intro-title span{color:#dfa96f}
.intro-copy{max-width:790px;color:#b5a7ab;font-size:1.08rem;line-height:1.75;position:relative;z-index:1}
.pills{display:flex;flex-wrap:wrap;gap:.6rem;margin-top:1.7rem;position:relative;z-index:1}
.pill{padding:.5rem .8rem;border-radius:999px;border:1px solid rgba(198,138,82,.21);background:rgba(198,138,82,.055);color:#d7c8bc;font-size:.8rem;font-weight:650}
.auth-card{
  max-width:570px;margin:4.5rem auto 2rem;padding:2.25rem;background:linear-gradient(145deg,rgba(34,27,31,.96),rgba(18,15,18,.96));
  border:1px solid var(--line);border-radius:24px;box-shadow:0 24px 55px rgba(0,0,0,.30)
}
.auth-mark{width:48px;height:48px;display:grid;place-items:center;border-radius:14px;background:linear-gradient(145deg,#6f2335,#421621);border:1px solid rgba(224,173,120,.22);color:#dfaa73;font-size:1.3rem;margin-bottom:1.3rem}
.auth-title{font-size:2rem;font-weight:830;letter-spacing:-.035em;color:#f7eee6;margin:.45rem 0 .35rem}
.auth-sub{color:var(--muted);margin-bottom:.5rem}
.hero{
  position:relative;overflow:hidden;background:linear-gradient(135deg,rgba(41,30,35,.97),rgba(19,16,19,.98));
  border:1px solid var(--line);border-radius:24px;padding:31px 34px;margin-bottom:22px;box-shadow:0 20px 46px rgba(0,0,0,.24)
}
.hero:after{content:"";position:absolute;width:360px;height:360px;right:-135px;top:-175px;border-radius:50%;background:radial-gradient(circle,rgba(111,35,53,.48),transparent 67%)}
.hero h1{position:relative;z-index:1;color:#f5ece4;font-size:clamp(2.1rem,4vw,3.3rem);font-weight:850;letter-spacing:-.045em;margin:.45rem 0}
.hero p{position:relative;z-index:1;color:#aa9ca0;max-width:760px;line-height:1.65}
.control{background:linear-gradient(135deg,rgba(111,35,53,.34),rgba(33,27,31,.88));border:1px solid var(--line);padding:.95rem 1rem;border-radius:15px;margin-bottom:.8rem}
.timeline-container{background:linear-gradient(180deg,rgba(31,25,29,.91),rgba(20,17,20,.91));border:1px solid var(--line);border-radius:18px;padding:1.15rem 1.25rem;margin:1.2rem 0 1rem}
.section-title{color:#f0e5db!important;font-size:1.08rem;font-weight:800;margin:0}
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "intro"
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "forgot_mode" not in st.session_state:
    st.session_state.forgot_mode = False

DEMO_EMAIL = os.getenv("SURVEILLANCE_EMAIL", "admin@sentinelx.local")
DEMO_PASSWORD = os.getenv("SURVEILLANCE_PASSWORD", "admin123")

def goto(page):
    st.session_state.page = page
    st.rerun()

def load_events_data(file_path):
    try:
        df = pd.read_csv(file_path)
        if "type" in df.columns and "event_type" not in df.columns:
            df["event_type"] = df["type"]
        if "time_sec" in df.columns and "timestamp" not in df.columns:
            df["timestamp"] = pd.to_datetime(df["time_sec"], unit="s")
        elif "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"])
        if "score" in df.columns and "confidence" not in df.columns:
            df["confidence"] = df["score"]
        st.sidebar.success(f"Loaded {len(df)} events from {os.path.basename(file_path)}")
        return df
    except Exception as e:
        st.sidebar.error(f"Error loading file: {e}")
        return pd.DataFrame()

def pct_series(series):
    s = pd.to_numeric(series, errors="coerce")
    if not s.dropna().empty and s.dropna().median() <= 1:
        s = s * 100
    return s

def pct_value(value):
    try:
        v = float(value)
        return v * 100 if v <= 1 else v
    except Exception:
        return 0.0

def plot_timeline(df):
    if df.empty:
        st.markdown('<div class="timeline-container"><h3 class="section-title">Event Timeline</h3><p style="color:#a89ba0;">No data available for timeline visualization</p></div>', unsafe_allow_html=True)
        return

    timestamp_col = "timestamp" if "timestamp" in df.columns else None
    event_type_col = "event_type" if "event_type" in df.columns else "type"
    confidence_col = "confidence" if "confidence" in df.columns else "score"
    df_sorted = df.sort_values(timestamp_col if timestamp_col else "time_sec").copy()

    if timestamp_col:
        start_time = df_sorted[timestamp_col].min()
        df_sorted["seconds_from_start"] = (df_sorted[timestamp_col] - start_time).dt.total_seconds()
    else:
        start_time = df_sorted["time_sec"].min()
        df_sorted["seconds_from_start"] = df_sorted["time_sec"] - start_time

    colors = {"abandonment":"#d85f61","loitering":"#d8a044","unusual":"#a879bd"}
    symbols = {"abandonment":"diamond","loitering":"circle","unusual":"triangle-up"}
    fig = go.Figure()

    for event_type in df_sorted[event_type_col].unique():
        type_data = df_sorted[df_sorted[event_type_col] == event_type].copy()
        time_display = type_data[timestamp_col].dt.strftime("%H:%M:%S") if timestamp_col else type_data["time_sec"].astype(str) + "s"
        video_id = type_data.get("video_id", type_data.get("track_id", "N/A"))
        conf = pct_series(type_data[confidence_col])
        fig.add_trace(go.Scatter(
            x=type_data["seconds_from_start"],
            y=[event_type]*len(type_data),
            mode="markers",
            marker=dict(size=12,color=colors.get(event_type,"#c68a52"),symbol=symbols.get(event_type,"circle"),line=dict(width=1,color="#f3e8dc")),
            name=f"{event_type.title()} ({len(type_data)})",
            hovertemplate=f"<b>{event_type.title()} Event</b><br>Time: %{{customdata[0]}}<br>Confidence: %{{customdata[1]:.1f}}%<br>ID: %{{customdata[2]}}<extra></extra>",
            customdata=list(zip(time_display, conf, video_id))
        ))

    fig.update_layout(
        title={"text":"Security Event Timeline","x":0.5,"xanchor":"center","font":{"size":20,"color":"#f3e8dc"}},
        xaxis_title="Time (seconds from start)", yaxis_title="Event Type",
        plot_bgcolor="#181317", paper_bgcolor="#181317", font=dict(color="#ded2c5"),
        hovermode="closest", height=410, margin=dict(l=20,r=20,t=60,b=20),
        legend=dict(orientation="h",yanchor="bottom",y=1.02,xanchor="right",x=1,bgcolor="rgba(19,16,19,.90)",bordercolor="rgba(198,138,82,.18)",borderwidth=1)
    )
    fig.update_xaxes(gridcolor="rgba(198,138,82,.10)",zeroline=False,tickformat=".0f")
    fig.update_yaxes(gridcolor="rgba(198,138,82,.10)",zeroline=False)

    st.markdown('<div class="timeline-container"><h3 class="section-title">Event Timeline Analysis</h3></div>', unsafe_allow_html=True)
    st.plotly_chart(fig, width="stretch")

    c1,c2,c3 = st.columns(3)
    with c1:
        st.metric("Total Duration", f"{df_sorted['seconds_from_start'].max():.0f}s")
    with c2:
        st.metric("Event Density", f"{len(df)/max(1,df_sorted['seconds_from_start'].max()/60):.1f}/min")
    with c3:
        st.metric("Most Common", df[event_type_col].mode().iloc[0].title())

def display_alert_summary(df):
    st.subheader("📊 Event Summary")
    c1,c2,c3,c4 = st.columns(4)
    with c1:
        st.metric("Total Alerts", len(df))
    with c2:
        col = "event_type" if "event_type" in df.columns else "type"
        st.metric("Event Types", df[col].nunique())
    with c3:
        col = "confidence" if "confidence" in df.columns else "score"
        st.metric("Avg Confidence", f"{pct_series(df[col]).mean():.1f}%")
    with c4:
        duration = (df["timestamp"].max()-df["timestamp"].min()).total_seconds() if "timestamp" in df.columns else df["time_sec"].max()-df["time_sec"].min()
        st.metric("Duration", f"{duration:.0f}s")

def apply_filters(df, filters):
    filtered_df = df.copy()
    event_type_col = "event_type" if "event_type" in df.columns else "type"
    if filters.get("event_types") and event_type_col in df.columns:
        filtered_df = filtered_df[filtered_df[event_type_col].isin(filters["event_types"])]

    score_col = "confidence" if "confidence" in df.columns else "score"
    if score_col in df.columns and filters.get("score_range"):
        filtered_df = filtered_df[(filtered_df[score_col] >= filters["score_range"][0]) & (filtered_df[score_col] <= filters["score_range"][1])]

    time_col = "timestamp" if "timestamp" in df.columns else "time_sec"
    if time_col in df.columns and filters.get("time_range"):
        if time_col == "timestamp":
            start_ts = df[time_col].min() + pd.Timedelta(seconds=filters["time_range"][0])
            end_ts = df[time_col].min() + pd.Timedelta(seconds=filters["time_range"][1])
            filtered_df = filtered_df[(filtered_df[time_col] >= start_ts) & (filtered_df[time_col] <= end_ts)]
        else:
            filtered_df = filtered_df[(filtered_df[time_col] >= filters["time_range"][0]) & (filtered_df[time_col] <= filters["time_range"][1])]

    st.write(f"📊 Showing {len(filtered_df)} of {len(df)} events")

    if not filtered_df.empty:
        display_cols = []
        for col in ["timestamp","time_sec","event_type","type","confidence","score","frame_idx","track_id","image_path"]:
            if col in filtered_df.columns and col not in display_cols:
                if col in ("timestamp","time_sec") and any(c in display_cols for c in ("timestamp","time_sec")): continue
                if col in ("event_type","type") and any(c in display_cols for c in ("event_type","type")): continue
                if col in ("confidence","score") and any(c in display_cols for c in ("confidence","score")): continue
                display_cols.append(col)
        st.dataframe(filtered_df[display_cols], width="stretch", hide_index=True)
        if event_type_col in filtered_df.columns:
            st.subheader("Event Type Distribution")
            st.bar_chart(filtered_df[event_type_col].value_counts(), width="stretch")
    else:
        st.info("No events match your current filters. Try adjusting the filter criteria.")
    return filtered_df

def display_alert_images(df, image_dir):
    if df.empty or "image_path" not in df.columns:
        return
    st.subheader("📸 Alert Images")
    df_with_images = df[df["image_path"].notna() & (df["image_path"] != "")]
    if df_with_images.empty:
        st.info("No alert images available")
        return
    st.write(f"Found {len(df_with_images)} alert images")
    for start in range(0, len(df_with_images), 3):
        cols = st.columns(3)
        for col, (_, alert) in zip(cols, df_with_images.iloc[start:start+3].iterrows()):
            with col:
                image_path = alert["image_path"]
                full_path = image_path if os.path.isabs(image_path) else (image_path if os.path.exists(image_path) else os.path.join(os.getcwd(), image_path))
                if os.path.exists(full_path):
                    try:
                        image = Image.open(full_path)
                        event_type = alert.get("event_type", alert.get("type","unknown"))
                        confidence = pct_value(alert.get("confidence", alert.get("score",0)))
                        frame_info = alert.get("frame_idx", alert.get("time_sec","N/A"))
                        icon = {"abandonment":"🔴","loitering":"🟡","unusual":"🟣"}.get(event_type,"⚪")
                        st.image(image, caption=f"{icon} Frame {frame_info}: {str(event_type).upper()} (Confidence: {confidence:.1f}%)", width="stretch")
                    except Exception as e:
                        st.error(f"Failed to load image: {e}")
                else:
                    st.error(f"Image not found: {full_path}")

def render_intro():
    st.markdown("""
    <div class="intro-shell">
      <div>
        <div class="micro">AI-Powered Surveillance System</div>
        <div class="intro-title">See risk <span>before</span><br>it becomes an incident.</div>
        <div class="intro-copy">
          Sentinel X transforms surveillance events into a clear operational view — combining
          detection, tracking, anomaly analysis, alert evidence and event intelligence in one focused workspace.
        </div>
        <div class="pills">
          <span class="pill">Loitering detection</span><span class="pill">Unusual activity</span>
          <span class="pill">Abandonment alerts</span><span class="pill">Evidence frames</span>
          <span class="pill">Interactive analytics</span>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    c1,c2,c3 = st.columns([1.2,1,1])
    with c1:
        if st.button("Enter Surveillance Console  →", type="primary", width="stretch"):
            goto("login")
    with c2:
        st.caption("Secure analytical workspace")
    with c3:
        st.caption("YOLO · Tracking · Event Intelligence")

def render_login():
    st.markdown("""
    <div class="auth-card">
      <div class="auth-mark">◈</div>
      <div class="micro">Sentinel X Secure Access</div>
      <div class="auth-title">Welcome back.</div>
      <div class="auth-sub">Sign in to open the Surveillance Analytics workspace.</div>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.forgot_mode:
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="admin@sentinelx.local")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Sign in", use_container_width=True)
        c1,c2 = st.columns(2)
        with c1:
            if st.button("← Back", width="stretch"):
                goto("intro")
        with c2:
            if st.button("Forgot password?", width="stretch"):
                st.session_state.forgot_mode = True
                st.rerun()
        if submitted:
            if email.strip().lower() == DEMO_EMAIL.lower() and password == DEMO_PASSWORD:
                st.session_state.authenticated = True
                st.session_state.page = "dashboard"
                st.rerun()
            else:
                st.error("Incorrect email or password.")
        with st.expander("Demo login", expanded=False):
            st.code(f"Email: {DEMO_EMAIL}\nPassword: {DEMO_PASSWORD}")
    else:
        st.markdown("### Reset access")
        st.caption("This local project demonstrates the reset flow; it does not send real email.")
        reset_email = st.text_input("Account email", placeholder="admin@sentinelx.local")
        c1,c2 = st.columns(2)
        with c1:
            if st.button("Generate reset instruction", width="stretch"):
                if reset_email.strip():
                    st.success("Reset request accepted. For this local demo, use the demo credentials or update the environment variables.")
                else:
                    st.warning("Enter your email first.")
        with c2:
            if st.button("Back to sign in", width="stretch"):
                st.session_state.forgot_mode = False
                st.rerun()

def render_dashboard():
    st.markdown("""
    <div class="hero">
      <div class="micro">Operational Intelligence / Live Review</div>
      <h1>Surveillance Analytics Dashboard</h1>
      <p>Security monitoring and event analysis system</p>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown('<div class="control"><strong>◈ CONTROL PANEL</strong><br><span style="color:#a89ba0;font-size:.8rem;">Data source · filters · export</span></div>', unsafe_allow_html=True)
    if st.sidebar.button("Logout", width="stretch"):
        st.session_state.authenticated = False
        st.session_state.page = "intro"
        st.rerun()
    st.sidebar.markdown("---")

    data_source = st.sidebar.radio("Data Source", ["Auto-load Demo","Upload CSV","File Path"])
    df = pd.DataFrame()

    if data_source == "Auto-load Demo":
        demo_files = []
        if os.path.exists("data/output"):
            demo_files = [os.path.join("data/output", f) for f in os.listdir("data/output") if f.endswith(".csv")]
            demo_files.sort(key=lambda p: os.path.getmtime(p), reverse=True)
        if demo_files:
            selected_file = st.sidebar.selectbox("Select Demo File:", demo_files, format_func=lambda p: os.path.basename(p))
            if selected_file:
                df = load_events_data(selected_file)
        else:
            st.sidebar.warning("No CSV files found in data/output/")
    elif data_source == "Upload CSV":
        st.sidebar.info("💡 Tip: If file upload doesn't work, try 'Auto-load Demo' or 'File Path' options")
        uploaded_file = st.sidebar.file_uploader("Choose events CSV file", type="csv")
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                if "type" in df.columns and "event_type" not in df.columns: df["event_type"] = df["type"]
                if "time_sec" in df.columns and "timestamp" not in df.columns: df["timestamp"] = pd.to_datetime(df["time_sec"], unit="s")
                elif "timestamp" in df.columns: df["timestamp"] = pd.to_datetime(df["timestamp"])
                if "score" in df.columns and "confidence" not in df.columns: df["confidence"] = df["score"]
                st.sidebar.success("File uploaded successfully!")
            except Exception as e:
                st.sidebar.error(f"Error reading file: {e}")
    else:
        csv_path = st.sidebar.text_input("CSV File Path", "data/output/events_demo_abandonment_20250824_033500.csv")
        if csv_path and os.path.exists(csv_path):
            df = load_events_data(csv_path)
            st.sidebar.success("File loaded successfully!")
        elif csv_path:
            st.sidebar.error("File not found")

    if df.empty:
        st.info("Please select a data source to begin")
        st.write("### 🚀 Quick Start:")
        st.write("1. Use **Auto-load Demo** to select from processed files")
        st.write("2. Use **File Path** and enter: `data/output/events_demo_abandonment_20250824_033500.csv`")
        st.write("3. Or try **Upload CSV** if your browser supports file upload")
        return

    st.sidebar.header("Filters")
    filters = {}
    event_col = "type" if "type" in df.columns else "event_type"
    event_types = df[event_col].dropna().unique().tolist() if event_col in df.columns else []
    filters["event_types"] = st.sidebar.multiselect("Event Types", event_types, default=event_types)

    score_col = "score" if "score" in df.columns else "confidence"
    if score_col in df.columns and not df[score_col].dropna().empty:
        min_score, max_score = float(df[score_col].min()), float(df[score_col].max())
        if min_score == max_score: max_score = min_score + .001
        filters["score_range"] = st.sidebar.slider("Score Range", min_score, max_score, (min_score,max_score))
    else:
        filters["score_range"] = (0,100)

    if "time_sec" in df.columns and not df["time_sec"].dropna().empty:
        min_time, max_time = float(df["time_sec"].min()), float(df["time_sec"].max())
        if min_time == max_time: max_time = min_time + .001
        filters["time_range"] = st.sidebar.slider("Time Range (seconds)", min_time, max_time, (min_time,max_time))
    else:
        filters["time_range"] = (0,1000)

    display_alert_summary(df)
    plot_timeline(df)
    filtered_df = apply_filters(df, filters)

    if "image_path" in filtered_df.columns:
        display_alert_images(filtered_df, "")

    st.sidebar.markdown("---")
    if st.sidebar.button("Export Filtered Data", width="stretch"):
        if filtered_df is not None and not filtered_df.empty:
            csv = filtered_df.to_csv(index=False)
            st.sidebar.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"filtered_alerts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                width="stretch",
            )

def main():
    if st.session_state.authenticated:
        st.session_state.page = "dashboard"

    if st.session_state.page == "intro":
        render_intro()
    elif st.session_state.page == "login":
        render_login()
    elif st.session_state.page == "dashboard":
        if not st.session_state.authenticated:
            goto("login")
        render_dashboard()
    else:
        goto("intro")

if __name__ == "__main__":
    main()
