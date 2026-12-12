
import os
import sys
import tempfile
import time
from pathlib import Path

import cv2
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.video_processor import VideoProcessor
from config.settings import (
    SPEED_LIMIT,
    REAL_DISTANCE_METERS,
    REPORT_DIR
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Smart Vehicle Speed Tracking",
    page_icon="🚘",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# CSS
# =====================================================

CSS_PATH = ROOT_DIR / "assets" / "style.css"

if CSS_PATH.exists():

    css = CSS_PATH.read_text(encoding="utf-8")

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )


# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "processor": None,
    "last_frame": None,
    "last_stats": {},
    "processed": False,
    "video_name": "",
    "speed_limit": SPEED_LIMIT
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# HELPERS
# =====================================================

def get_stats():

    defaults = {
        "total_vehicles": 0,
        "average_speed": 0,
        "max_speed": 0,
        "violations": 0,
        "pedestrians": 0,
        "active_objects": 0,
        "cars": 0,
        "motorcycles": 0,
        "buses": 0,
        "trucks": 0
    }

    defaults.update(st.session_state.last_stats)

    return defaults


def panel_title(title):

    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )


def metric_card(title, value, icon, color):

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-icon">{icon}</div>
            <div class="metric-label">{title}</div>
            <div class="metric-value {color}">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def speed_graph(processor, speed_limit):

    history = processor.analytics.speed_history

    if not history:
        return None

    df = pd.DataFrame(history)

    if df.empty:
        return None

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=list(range(len(df))),
            y=df["speed"],
            mode="lines+markers",
            name="Vehicle Speed",
            line=dict(color="#20df89", width=2),
            marker=dict(size=5)
        )
    )

    fig.add_hline(
        y=speed_limit,
        line_dash="dash",
        line_color="#ff5260",
        annotation_text="Speed Limit"
    )

    fig.update_layout(
        height=260,
        margin=dict(l=35, r=15, t=20, b=35),
        paper_bgcolor="#101d2b",
        plot_bgcolor="#101d2b",
        font=dict(color="#e5edf7"),
        xaxis_title="Vehicle measurement",
        yaxis_title="Speed (km/h)",
        xaxis=dict(gridcolor="#26384c"),
        yaxis=dict(gridcolor="#26384c"),
        showlegend=False
    )

    return fig


def distribution_graph(processor):

    distribution = (
        processor.analytics.get_speed_distribution()
    )

    labels = list(distribution.keys())
    values = list(distribution.values())

    fig = go.Figure()

    if sum(values) > 0:

        fig.add_trace(
            go.Pie(
                labels=labels,
                values=values,
                hole=0.65,
                marker=dict(
                    colors=[
                        "#168cff",
                        "#20df89",
                        "#ffc83d",
                        "#ff5260"
                    ]
                ),
                textinfo="percent"
            )
        )

    else:

        fig.add_annotation(
            text="Waiting for measurements",
            x=0.5,
            y=0.5,
            showarrow=False
        )

    fig.update_layout(
        height=220,
        margin=dict(l=0, r=0, t=10, b=10),
        paper_bgcolor="#101d2b",
        font=dict(color="#e5edf7"),
        showlegend=True,
        legend=dict(
            orientation="h",
            y=-0.15
        )
    )

    return fig


def render_alerts(processor):

    violations = processor.analytics.violations

    if not violations:

        st.success("No overspeed violations recorded.")

        return

    for event in reversed(violations[-5:]):

        st.markdown(
            f"""
            <div class="alert-card">
                <b>⚠ {event['vehicle']} | ID {event['id']}</b>
                <span>{event['speed']} km/h</span>
                <small>{event['time']} | Limit {event['limit']} km/h</small>
            </div>
            """,
            unsafe_allow_html=True
        )


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("# 🚦 TRAFFIC CONTROL")

    st.caption("HIGHWAY SURVEILLANCE SYSTEM")

    st.divider()

    page = st.radio(
        "SYSTEM NAVIGATION",
        [
            "Live Monitoring",
            "Traffic Analytics",
            "Violation Reports",
            "System Settings"
        ]
    )

    st.divider()

    st.markdown("### 📹 VIDEO SOURCE")

    source_type = st.selectbox(
        "Select input",
        [
            "Upload Highway Video",
            "Live Webcam"
        ]
    )

    uploaded_file = None

    if source_type == "Upload Highway Video":

        uploaded_file = st.file_uploader(
            "Upload traffic video",
            type=["mp4", "avi", "mov", "mkv"]
        )

    st.divider()

    st.markdown("### ⚙️ SPEED CONFIGURATION")

    speed_limit = st.slider(
        "Speed limit (km/h)",
        20,
        160,
        SPEED_LIMIT,
        5
    )

    distance = st.number_input(
        "Distance between lines (metres)",
        min_value=1.0,
        max_value=100.0,
        value=float(REAL_DISTANCE_METERS)
    )

    webcam_duration = st.slider(
        "Webcam processing duration",
        10,
        300,
        60
    )

    st.divider()

    st.markdown("### 🧠 AI ENGINE")

    st.markdown(
        """
        - YOLOv8 Detection
        - ByteTrack Tracking
        - OpenCV Processing
        - Deep Learning
        - Plotly Analytics
        """
    )


# =====================================================
# HEADER
# =====================================================

st.markdown(
    """
    <div class="main-banner">
        <div class="banner-title">
            🚘 SMART VEHICLE SPEED TRACKING SYSTEM
        </div>
        <div class="banner-subtitle">
            WITH PYTHON & COMPUTER VISION
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================================
# LIVE MONITORING
# =====================================================

if page == "Live Monitoring":

    st.markdown("## 📡 HIGHWAY SURVEILLANCE MONITOR")

    button1, button2, button3 = st.columns([1, 1, 3])

    with button1:
        start = st.button(
            "▶ START SYSTEM",
            use_container_width=True
        )

    with button2:
        reset = st.button(
            "↻ RESET",
            use_container_width=True
        )

    with button3:
        st.markdown(
            '<div class="live-indicator">🔴 LIVE MONITORING</div>',
            unsafe_allow_html=True
        )

    if reset:

        st.session_state.processor = None
        st.session_state.last_frame = None
        st.session_state.last_stats = {}
        st.session_state.processed = False
        st.session_state.video_name = ""

        st.rerun()

    # -------------------------------------------------
    # DASHBOARD COLUMNS
    # -------------------------------------------------

    left, center, right = st.columns(
        [1.05, 3.2, 1.1],
        gap="small"
    )

    with left:

        panel_title("SYSTEM OVERVIEW")

        stats = get_stats()

        metric_card(
            "Total Vehicles",
            stats["total_vehicles"],
            "🚘",
            "blue"
        )

        metric_card(
            "Average Speed",
            f'{stats["average_speed"]} km/h',
            "◉",
            "green"
        )

        metric_card(
            "Speed Limit",
            f"{speed_limit} km/h",
            "⚡",
            "yellow"
        )

        metric_card(
            "Violations",
            stats["violations"],
            "⚠",
            "red"
        )

        metric_card(
            "Pedestrians",
            stats["pedestrians"],
            "🚶",
            "purple"
        )

        st.divider()

        panel_title("SPEED DISTRIBUTION")

        if st.session_state.processor:

            st.plotly_chart(
                distribution_graph(
                    st.session_state.processor
                ),
                use_container_width=True,
                config={"displayModeBar": False}
            )

        else:

            st.info("Awaiting video.")

    with center:

        panel_title("🎥 HIGHWAY LIVE CAMERA")

        camera_placeholder = st.empty()

        if st.session_state.last_frame is not None:

            camera_placeholder.image(
                cv2.cvtColor(
                    st.session_state.last_frame,
                    cv2.COLOR_BGR2RGB
                ),
                channels="RGB",
                use_container_width=True
            )

        else:

            camera_placeholder.info(
                "Upload a highway video and press START SYSTEM."
            )

        progress_placeholder = st.empty()

        st.caption(
            "GREEN = NORMAL | RED = OVERSPEED | "
            "PURPLE = PEDESTRIAN"
        )

    with right:

        panel_title("OBJECT TRACKING")

        metric_card(
            "Active Objects",
            stats["active_objects"],
            "🎯",
            "blue"
        )

        metric_card(
            "Cars",
            stats["cars"],
            "🚗",
            "green"
        )

        metric_card(
            "Motorcycles",
            stats["motorcycles"],
            "🏍️",
            "yellow"
        )

        metric_card(
            "Buses",
            stats["buses"],
            "🚌",
            "blue"
        )

        metric_card(
            "Trucks",
            stats["trucks"],
            "🚚",
            "purple"
        )

        st.divider()

        panel_title("SPEED ANALYSIS")

        metric_card(
            "Maximum Speed",
            f'{stats["max_speed"]} km/h',
            "🏁",
            "red"
        )

    # -------------------------------------------------
    # BOTTOM DASHBOARD
    # -------------------------------------------------

    st.divider()

    bottom1, bottom2, bottom3 = st.columns(
        [1.2, 2.2, 1.3],
        gap="small"
    )

    processor = st.session_state.processor

    with bottom1:

        panel_title("🚨 VIOLATION ALERTS")

        if processor:

            render_alerts(processor)

        else:

            st.info("No alerts.")

    with bottom2:

        panel_title("📈 REAL-TIME SPEED GRAPH")

        if processor:

            fig = speed_graph(
                processor,
                speed_limit
            )

            if fig is not None:

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )

            else:

                st.info(
                    "Speed graph will appear after vehicles cross both lines."
                )

        else:

            st.info("Waiting for speed measurements.")

    with bottom3:

        panel_title("🏆 TOP SPEED VIOLATIONS")

        if processor:

            top = processor.analytics.get_top_violations(5)

            if top:

                for index, event in enumerate(top, 1):

                    st.markdown(
                        f"**{index}. {event['vehicle']}** "
                        f"— 🔴 {event['speed']} km/h"
                    )

            else:

                st.info("No violations recorded.")

        else:

            st.info("No records.")

        st.divider()

        panel_title("📥 EXPORT LOGS")

        if processor:

            vehicle_df = (
                processor.analytics.get_vehicle_dataframe()
            )

            violation_df = (
                processor.analytics.get_violation_dataframe()
            )

            st.download_button(
                "📊 EXPORT VEHICLES CSV",
                vehicle_df.to_csv(index=False).encode("utf-8"),
                "traffic_report.csv",
                "text/csv",
                use_container_width=True
            )

            st.download_button(
                "🚨 EXPORT VIOLATIONS CSV",
                violation_df.to_csv(index=False).encode("utf-8"),
                "violation_report.csv",
                "text/csv",
                use_container_width=True
            )

        else:

            st.caption("Reports available after processing.")

    # =================================================
    # VIDEO PROCESSING
    # =================================================

    if start:

        if (
            source_type == "Upload Highway Video"
            and uploaded_file is None
        ):

            st.error("Please upload a highway video.")

        else:

            cap = None
            temp_path = None

            try:

                if source_type == "Upload Highway Video":

                    suffix = Path(
                        uploaded_file.name
                    ).suffix or ".mp4"

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=suffix
                    ) as temp:

                        temp.write(
                            uploaded_file.getbuffer()
                        )

                        temp_path = temp.name

                    cap = cv2.VideoCapture(temp_path)

                else:

                    cap = cv2.VideoCapture(0)

                if not cap.isOpened():

                    st.error("Unable to open video source.")

                    st.stop()

                fps = cap.get(cv2.CAP_PROP_FPS)

                if not fps or fps <= 0:
                    fps = 30.0

                total_frames = int(
                    cap.get(cv2.CAP_PROP_FRAME_COUNT)
                )

                processor = VideoProcessor(
                    speed_limit=speed_limit,
                    distance=distance
                )

                st.session_state.processor = processor

                st.session_state.speed_limit = speed_limit

                start_time = time.monotonic()

                frame_number = 0

                last_frame = None
                last_stats = {}

                while True:

                    if (
                        source_type == "Live Webcam"
                        and time.monotonic() - start_time
                        >= webcam_duration
                    ):
                        break

                    success, frame = cap.read()

                    if not success:
                        break

                    frame_number += 1

                    if source_type == "Upload Highway Video":

                        timestamp = frame_number / fps

                    else:

                        timestamp = time.monotonic()

                    processed_frame, last_stats = (
                        processor.process_frame(
                            frame,
                            timestamp=timestamp
                        )
                    )

                    last_frame = processed_frame.copy()

                    # Update camera every frame
                    camera_placeholder.image(
                        cv2.cvtColor(
                            processed_frame,
                            cv2.COLOR_BGR2RGB
                        ),
                        channels="RGB",
                        use_container_width=True
                    )

                    # Update progress
                    if total_frames > 0:

                        progress_placeholder.progress(
                            min(
                                frame_number / total_frames,
                                1.0
                            ),
                            text=(
                                f"Processing frame "
                                f"{frame_number}/{total_frames}"
                            )
                        )

                    # Refresh analytics every 10 frames
                    if frame_number % 10 == 0:

                        st.session_state.last_stats = last_stats

                        stats = last_stats

                        # Keep processing UI responsive
                        time.sleep(0.001)

                cap.release()
                cap = None

                st.session_state.processor = processor
                st.session_state.last_frame = last_frame
                st.session_state.last_stats = last_stats
                st.session_state.processed = True

                processor.analytics.export_csv()

                st.success(
                    "Video processing completed successfully!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Video processing error: {error}"
                )

            finally:

                if cap is not None:
                    cap.release()

                if (
                    temp_path
                    and os.path.exists(temp_path)
                ):
                    os.remove(temp_path)


# =====================================================
# TRAFFIC ANALYTICS
# =====================================================

elif page == "Traffic Analytics":

    st.markdown("## 📊 TRAFFIC ANALYTICS")

    processor = st.session_state.processor

    if processor is None:

        st.info("Please process a video first.")

    else:

        stats = get_stats()

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Vehicles",
            stats["total_vehicles"]
        )

        c2.metric(
            "Average Speed",
            f'{stats["average_speed"]} km/h'
        )

        c3.metric(
            "Maximum Speed",
            f'{stats["max_speed"]} km/h'
        )

        c4.metric(
            "Violations",
            stats["violations"]
        )

        st.divider()

        st.markdown("### SPEED DISTRIBUTION")

        st.plotly_chart(
            distribution_graph(processor),
            use_container_width=True
        )

        st.markdown("### SPEED GRAPH")

        fig = speed_graph(
            processor,
            st.session_state.speed_limit
        )

        if fig is not None:

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("No speed measurements yet.")

        st.markdown("### VEHICLE RECORDS")

        st.dataframe(
            processor.analytics.get_vehicle_dataframe(),
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# VIOLATION REPORTS
# =====================================================

elif page == "Violation Reports":

    st.markdown("## 🚨 SPEED VIOLATION REPORTS")

    processor = st.session_state.processor

    if processor is None:

        st.info("Process a video to generate reports.")

    else:

        report = (
            processor.analytics.get_violation_dataframe()
        )

        if report.empty:

            st.success("No speed violations recorded.")

        else:

            st.dataframe(
                report,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "DOWNLOAD VIOLATION REPORT",
                report.to_csv(index=False).encode("utf-8"),
                "violation_report.csv",
                "text/csv"
            )


# =====================================================
# SYSTEM SETTINGS
# =====================================================

elif page == "System Settings":

    st.markdown("## ⚙️ SYSTEM SETTINGS")

    st.markdown("### AI CONFIGURATION")

    st.write("Detection Model: YOLOv8 Nano")

    st.write("Tracking Algorithm: ByteTrack")

    st.write("Computer Vision: OpenCV")

    st.write("Analytics: Plotly")

    st.write("Dashboard: Streamlit")

    st.write("Speed Limit:", speed_limit, "km/h")

    st.write("Measurement Distance:", distance, "metres")

    st.warning(
        "Speed accuracy depends on camera calibration, "
        "road-plane distance, frame timestamps and camera geometry."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "SMART VEHICLE SPEED TRACKING SYSTEM | "
    "YOLOv8 • BYTETRACK • OPENCV • PYTHON"
)
