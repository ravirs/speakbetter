"""SpeakBetter - Speaking Improvement & Toastmasters Companion App.

Main Streamlit application with tabs for all major features.
"""

import sys
import os
import time
import random
from datetime import datetime

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(__file__))

from config import (
    APP_TITLE, APP_ICON, IDEAL_WPM_MIN, IDEAL_WPM_MAX,
    GREEN_TIME, YELLOW_TIME, RED_TIME, FILLER_WORDS,
)
from database import (
    init_db, seed_demo_data, get_all_sessions, get_session,
    get_filler_details, get_aggregate_filler_details, create_session,
    insert_filler_details, get_pathways_progress, upsert_pathways_project,
    toggle_project_complete, save_outline, get_all_outlines, get_outline,
    delete_outline,
)
from services.transcription_service import transcribe_audio
from services.speech_analyzer import (
    analyze_speech, highlight_fillers_in_text,
    get_wpm_assessment, get_filler_rate_assessment,
)
from services.ai_coach import get_coaching_feedback
from services.pathways_data import PATHWAYS, TABLE_TOPICS, MEETING_ROLES
from utils.helpers import (
    format_duration, estimate_speaking_time, format_date,
    percentage_change, get_color_for_time, get_score_color, truncate_text,
)

# --- Page Config ---
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Initialize Database ---
init_db()
seed_demo_data()


# --- Custom CSS ---
st.markdown("""
<style>
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        font-weight: 600;
    }
    .filler-highlight {
        background-color: #ff6b6b;
        color: white;
        padding: 2px 6px;
        border-radius: 3px;
        font-weight: bold;
    }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .tip-box {
        background-color: #f0f7ff;
        border-left: 4px solid #4a90d9;
        padding: 12px;
        margin: 8px 0;
        border-radius: 0 8px 8px 0;
    }
    div[data-testid="stMetricValue"] { font-size: 1.8rem; }
</style>
""", unsafe_allow_html=True)


# --- Header ---
st.title(f"{APP_ICON} SpeakBetter")
st.caption("Speaking Improvement & Toastmasters Companion")

# --- Main Tabs ---
tab_record, tab_dashboard, tab_coaching, tab_pathways, tab_meeting, tab_prep = st.tabs([
    "Record & Analyze",
    "Dashboard",
    "AI Coach",
    "Pathways Tracker",
    "Meeting Companion",
    "Speech Prep",
])


# ===================================================================
# TAB 1: RECORD & ANALYZE
# ===================================================================
with tab_record:
    st.header("Speech Recording & Analysis")
    st.write("Upload an audio file to analyze your speech for filler words, pace, and vocabulary.")

    col_upload, col_info = st.columns([2, 1])

    with col_upload:
        uploaded_file = st.file_uploader(
            "Upload your speech recording",
            type=["wav", "mp3", "m4a"],
            help="Supported formats: WAV, MP3, M4A",
        )

    with col_info:
        st.info(
            "**Demo Mode**: Without an OpenAI API key, the app uses mock transcriptions "
            "to demonstrate the analysis features. Set your API key in config.py for real "
            "Whisper transcription."
        )

    if uploaded_file is not None:
        st.audio(uploaded_file)

        if st.button("Analyze Speech", type="primary", use_container_width=True):
            with st.spinner("Transcribing and analyzing your speech..."):
                # Transcribe
                audio_bytes = uploaded_file.read()
                result = transcribe_audio(audio_bytes, uploaded_file.name)

                if result["success"]:
                    transcription = result["text"]
                    duration = result["duration_seconds"]

                    # Analyze
                    analysis = analyze_speech(transcription, duration)

                    # Save to database
                    session_id = create_session(
                        date=datetime.now().strftime("%Y-%m-%d"),
                        duration_seconds=duration,
                        audio_filename=uploaded_file.name,
                        transcription=transcription,
                        filler_count=analysis["total_fillers"],
                        wpm=analysis["wpm"],
                        vocabulary_score=analysis["vocabulary_score"],
                        notes="",
                    )
                    insert_filler_details(session_id, analysis["filler_counts"])

                    st.success(f"Analysis complete! Session #{session_id} saved.")

                    # --- Results Display ---
                    st.subheader("Analysis Report Card")

                    # Score metrics
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Overall Score", f"{analysis['overall_score']}/100")
                    m2.metric("Filler Words", analysis["total_fillers"],
                              help=f"{analysis['filler_rate']}/min")
                    m3.metric("Words Per Minute", f"{analysis['wpm']}")
                    m4.metric("Vocabulary Score", f"{analysis['vocabulary_score']:.1%}")

                    st.divider()

                    # Detailed sections
                    col_left, col_right = st.columns(2)

                    with col_left:
                        st.subheader("Filler Word Breakdown")
                        if analysis["filler_counts"]:
                            filler_df = pd.DataFrame(
                                list(analysis["filler_counts"].items()),
                                columns=["Filler Word", "Count"],
                            ).sort_values("Count", ascending=True)
                            fig = px.bar(
                                filler_df, x="Count", y="Filler Word",
                                orientation="h",
                                color="Count",
                                color_continuous_scale="Reds",
                            )
                            fig.update_layout(
                                height=300, showlegend=False,
                                margin=dict(l=0, r=0, t=10, b=0),
                            )
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.success("No filler words detected! Excellent!")

                    with col_right:
                        st.subheader("Pace Assessment")
                        assessment = get_wpm_assessment(analysis["wpm"])
                        st.write(f"**{analysis['wpm']} WPM** - {assessment}")
                        st.write(f"Ideal range: {IDEAL_WPM_MIN}-{IDEAL_WPM_MAX} WPM")

                        # Gauge chart for WPM
                        fig = go.Figure(go.Indicator(
                            mode="gauge+number",
                            value=analysis["wpm"],
                            domain={"x": [0, 1], "y": [0, 1]},
                            gauge={
                                "axis": {"range": [60, 220]},
                                "bar": {"color": "#4a90d9"},
                                "steps": [
                                    {"range": [60, IDEAL_WPM_MIN], "color": "#ffe0b2"},
                                    {"range": [IDEAL_WPM_MIN, IDEAL_WPM_MAX], "color": "#c8e6c9"},
                                    {"range": [IDEAL_WPM_MAX, 220], "color": "#ffcdd2"},
                                ],
                                "threshold": {
                                    "line": {"color": "red", "width": 2},
                                    "thickness": 0.75,
                                    "value": analysis["wpm"],
                                },
                            },
                            title={"text": "Words Per Minute"},
                        ))
                        fig.update_layout(height=250, margin=dict(l=20, r=20, t=40, b=0))
                        st.plotly_chart(fig, use_container_width=True)

                    # Transcription with highlighted fillers
                    st.subheader("Transcription (Filler Words Highlighted)")
                    segments = highlight_fillers_in_text(transcription)
                    highlighted_html = ""
                    for text_seg, is_filler in segments:
                        if is_filler:
                            highlighted_html += f'<span class="filler-highlight">{text_seg}</span>'
                        else:
                            highlighted_html += text_seg
                    st.markdown(highlighted_html, unsafe_allow_html=True)

                    # Pause analysis
                    st.subheader("Pause Analysis")
                    pauses = analysis["pauses"]
                    pc1, pc2, pc3 = st.columns(3)
                    pc1.metric("Natural Pauses", pauses["estimated_natural_pauses"])
                    pc2.metric("Est. Pause Time", f"{pauses['estimated_pause_time_seconds']}s")
                    pc3.metric("Long Pauses (>3s)", pauses["estimated_long_pauses"])
                    st.caption(pauses["note"])

                else:
                    st.error("Transcription failed. Please try again.")

    # Quick analyze from text
    st.divider()
    st.subheader("Quick Analyze from Text")
    st.write("Paste your speech text directly to analyze without audio upload.")

    text_input = st.text_area(
        "Paste your speech text here",
        height=200,
        placeholder="Enter or paste your speech text...",
    )
    text_duration = st.number_input(
        "Speech duration (seconds)", min_value=30, max_value=3600, value=300,
        help="Enter how long the speech took to deliver.",
    )

    if st.button("Analyze Text", use_container_width=True):
        if text_input.strip():
            analysis = analyze_speech(text_input, text_duration)

            session_id = create_session(
                date=datetime.now().strftime("%Y-%m-%d"),
                duration_seconds=text_duration,
                audio_filename="text_input",
                transcription=text_input,
                filler_count=analysis["total_fillers"],
                wpm=analysis["wpm"],
                vocabulary_score=analysis["vocabulary_score"],
                notes="Analyzed from pasted text",
            )
            insert_filler_details(session_id, analysis["filler_counts"])

            st.success(f"Analysis saved as Session #{session_id}!")

            mc1, mc2, mc3, mc4 = st.columns(4)
            mc1.metric("Overall Score", f"{analysis['overall_score']}/100")
            mc2.metric("Filler Words", analysis["total_fillers"])
            mc3.metric("WPM", f"{analysis['wpm']}")
            mc4.metric("Vocab Score", f"{analysis['vocabulary_score']:.1%}")

            filler_assessment = get_filler_rate_assessment(analysis["filler_rate"])
            wpm_assessment = get_wpm_assessment(analysis["wpm"])
            st.write(f"**Filler Rate:** {analysis['filler_rate']}/min - {filler_assessment}")
            st.write(f"**Pace:** {analysis['wpm']} WPM - {wpm_assessment}")

            # Highlighted text
            segments = highlight_fillers_in_text(text_input)
            highlighted_html = ""
            for text_seg, is_filler in segments:
                if is_filler:
                    highlighted_html += f'<span class="filler-highlight">{text_seg}</span>'
                else:
                    highlighted_html += text_seg
            st.markdown(highlighted_html, unsafe_allow_html=True)
        else:
            st.warning("Please enter some text to analyze.")


# ===================================================================
# TAB 2: DASHBOARD
# ===================================================================
with tab_dashboard:
    st.header("Analysis Dashboard")

    sessions = get_all_sessions()

    if not sessions:
        st.info("No sessions recorded yet. Upload a speech or add demo data to see your dashboard.")
    else:
        # Summary metrics
        st.subheader("Overall Summary")
        total_sessions = len(sessions)
        latest = sessions[0]
        oldest = sessions[-1]

        sm1, sm2, sm3, sm4 = st.columns(4)
        sm1.metric("Total Sessions", total_sessions)
        sm2.metric("Latest WPM", f"{latest['wpm']:.0f}",
                    delta=f"{latest['wpm'] - oldest['wpm']:.0f} vs first" if total_sessions > 1 else None)
        sm3.metric("Latest Filler Count", latest["filler_count"],
                    delta=f"{latest['filler_count'] - oldest['filler_count']} vs first" if total_sessions > 1 else None,
                    delta_color="inverse")
        sm4.metric("Latest Vocab Score", f"{latest['vocabulary_score']:.1%}",
                    delta=f"{(latest['vocabulary_score'] - oldest['vocabulary_score']) * 100:.1f}% vs first" if total_sessions > 1 else None)

        # Improvement percentage
        if total_sessions > 1:
            filler_improvement = percentage_change(
                max(oldest["filler_count"], 1), max(latest["filler_count"], 1)
            )
            st.markdown(
                f"**Overall Filler Improvement:** "
                f"{'Improved' if filler_improvement < 0 else 'Increased'} by "
                f"{abs(filler_improvement)}% since your first session."
            )

        # Personal Bests
        st.subheader("Personal Bests")
        pb1, pb2, pb3 = st.columns(3)
        all_wpm = [s["wpm"] for s in sessions if s["wpm"]]
        all_fillers = [s["filler_count"] for s in sessions]
        all_vocab = [s["vocabulary_score"] for s in sessions if s["vocabulary_score"]]

        # Best = closest to ideal WPM
        if all_wpm:
            best_wpm = min(all_wpm, key=lambda w: abs(w - (IDEAL_WPM_MIN + IDEAL_WPM_MAX) / 2))
            pb1.metric("Best WPM (closest to ideal)", f"{best_wpm:.0f}")
        if all_fillers:
            pb2.metric("Fewest Fillers", min(all_fillers))
        if all_vocab:
            pb3.metric("Best Vocab Score", f"{max(all_vocab):.1%}")

        st.divider()

        # Trend Charts
        st.subheader("Trends Over Time")
        df = pd.DataFrame(sessions)
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date")

        # Calculate filler rate
        df["filler_rate"] = df.apply(
            lambda r: round(r["filler_count"] / (r["duration_seconds"] / 60), 1)
            if r["duration_seconds"] and r["duration_seconds"] > 0 else 0,
            axis=1,
        )

        tc1, tc2 = st.columns(2)

        with tc1:
            fig_filler = px.line(
                df, x="date", y="filler_rate",
                title="Filler Rate Trend (per minute)",
                markers=True,
                labels={"filler_rate": "Fillers/min", "date": "Date"},
            )
            fig_filler.update_traces(line_color="#e74c3c", fill="tozeroy", fillcolor="rgba(231,76,60,0.1)")
            fig_filler.update_layout(height=350)
            st.plotly_chart(fig_filler, use_container_width=True)

        with tc2:
            fig_wpm = px.line(
                df, x="date", y="wpm",
                title="Words Per Minute Trend",
                markers=True,
                labels={"wpm": "WPM", "date": "Date"},
            )
            fig_wpm.add_hrect(
                y0=IDEAL_WPM_MIN, y1=IDEAL_WPM_MAX,
                fillcolor="green", opacity=0.1,
                annotation_text="Ideal Range", annotation_position="top left",
            )
            fig_wpm.update_traces(line_color="#3498db")
            fig_wpm.update_layout(height=350)
            st.plotly_chart(fig_wpm, use_container_width=True)

        # Vocabulary trend
        fig_vocab = px.line(
            df, x="date", y="vocabulary_score",
            title="Vocabulary Variety Score Trend",
            markers=True,
            labels={"vocabulary_score": "Score", "date": "Date"},
        )
        fig_vocab.update_traces(line_color="#2ecc71", fill="tozeroy", fillcolor="rgba(46,204,113,0.1)")
        fig_vocab.update_layout(height=300)
        st.plotly_chart(fig_vocab, use_container_width=True)

        # Filler Word Heatmap / Breakdown
        st.subheader("Filler Word Breakdown (All Sessions)")
        agg_fillers = get_aggregate_filler_details()
        if agg_fillers:
            filler_agg_df = pd.DataFrame(agg_fillers)
            fig_fillers = px.bar(
                filler_agg_df, x="filler_word", y="total",
                title="Most Used Filler Words (All Time)",
                color="total",
                color_continuous_scale="OrRd",
                labels={"total": "Total Count", "filler_word": "Filler Word"},
            )
            fig_fillers.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig_fillers, use_container_width=True)

        # Session History Table
        st.subheader("Session History")
        display_df = df[["date", "audio_filename", "filler_count", "wpm", "vocabulary_score", "duration_seconds"]].copy()
        display_df["date"] = display_df["date"].dt.strftime("%Y-%m-%d")
        display_df["duration"] = display_df["duration_seconds"].apply(format_duration)
        display_df["vocabulary_score"] = display_df["vocabulary_score"].apply(lambda x: f"{x:.1%}")
        display_df["wpm"] = display_df["wpm"].apply(lambda x: f"{x:.0f}")
        display_df = display_df.drop(columns=["duration_seconds"])
        display_df.columns = ["Date", "File", "Fillers", "WPM", "Vocab Score", "Duration"]
        st.dataframe(display_df, use_container_width=True, hide_index=True)


# ===================================================================
# TAB 3: AI COACHING
# ===================================================================
with tab_coaching:
    st.header("AI Speaking Coach")
    st.write("Get personalized coaching feedback based on your speech analysis.")

    sessions = get_all_sessions()

    if not sessions:
        st.info("Record a speech first to receive coaching feedback.")
    else:
        # Select a session
        session_options = {
            f"Session #{s['id']} - {format_date(s['date'])} ({s['audio_filename']})": s["id"]
            for s in sessions
        }
        selected_label = st.selectbox("Select a session for coaching", list(session_options.keys()))
        selected_id = session_options[selected_label]
        session_data = get_session(selected_id)

        if session_data and st.button("Get Coaching Feedback", type="primary", use_container_width=True):
            with st.spinner("Generating coaching feedback..."):
                # Build analysis dict from session data
                filler_details = get_filler_details(selected_id)
                filler_counts = {d["filler_word"]: d["count"] for d in filler_details}
                duration_min = session_data["duration_seconds"] / 60 if session_data["duration_seconds"] else 1
                filler_rate = round(session_data["filler_count"] / duration_min, 1)

                analysis = {
                    "filler_counts": filler_counts,
                    "total_fillers": session_data["filler_count"],
                    "filler_rate": filler_rate,
                    "wpm": session_data["wpm"],
                    "vocabulary_score": session_data["vocabulary_score"],
                    "overall_score": 0,
                }
                # Recompute overall score
                from services.speech_analyzer import compute_overall_score
                analysis["overall_score"] = compute_overall_score(
                    filler_rate, session_data["wpm"], session_data["vocabulary_score"]
                )

                feedback = get_coaching_feedback(analysis)

            # Display feedback
            st.subheader("Coaching Summary")
            st.markdown(f"**{feedback['summary']}**")

            fc1, fc2 = st.columns([1, 2])
            with fc1:
                st.metric("Overall Score", f"{feedback['overall_score']}/100")
                st.write("**Focus Areas:**")
                for area in feedback["focus_areas"]:
                    st.write(f"- {area}")
                st.caption(f"Coaching method: {feedback['method']}")

            with fc2:
                st.subheader("Coaching Tips")
                for i, tip in enumerate(feedback["tips"], 1):
                    st.markdown(
                        f'<div class="tip-box"><strong>Tip {i}:</strong> {tip}</div>',
                        unsafe_allow_html=True,
                    )

        # Quick coaching based on latest session
        if len(sessions) > 0:
            st.divider()
            st.subheader("Quick Insights (Latest Session)")
            latest = sessions[0]
            duration_min = latest["duration_seconds"] / 60 if latest["duration_seconds"] else 1
            latest_filler_rate = round(latest["filler_count"] / duration_min, 1)

            qi1, qi2, qi3 = st.columns(3)
            qi1.metric("Filler Rate", f"{latest_filler_rate}/min",
                       help=get_filler_rate_assessment(latest_filler_rate))
            qi2.metric("Pace", f"{latest['wpm']:.0f} WPM",
                       help=get_wpm_assessment(latest["wpm"]))
            qi3.metric("Vocabulary", f"{latest['vocabulary_score']:.1%}")

            st.write(f"**Filler Assessment:** {get_filler_rate_assessment(latest_filler_rate)}")
            st.write(f"**Pace Assessment:** {get_wpm_assessment(latest['wpm'])}")


# ===================================================================
# TAB 4: PATHWAYS TRACKER
# ===================================================================
with tab_pathways:
    st.header("Toastmasters Pathways Tracker")
    st.write("Track your progress through any of the 11 Toastmasters Pathways.")

    # Path selection
    path_names = list(PATHWAYS.keys())
    selected_path = st.selectbox("Select Your Path", path_names)
    path_data = PATHWAYS[selected_path]

    st.caption(path_data["description"])

    # Initialize pathways in database if not present
    existing = get_pathways_progress(selected_path)
    if not existing:
        for proj in path_data["projects"]:
            upsert_pathways_project(
                selected_path, proj["number"], proj["name"],
                completed=False, completed_date=None,
            )
        existing = get_pathways_progress(selected_path)

    # Progress bar
    completed_count = sum(1 for p in existing if p["completed"])
    total_projects = len(existing)
    progress_pct = completed_count / total_projects if total_projects else 0

    st.progress(progress_pct)
    st.write(f"**{completed_count}/{total_projects} projects completed** ({progress_pct:.0%})")

    # Level grouping
    projects_by_level = {}
    project_db_map = {p["project_number"]: p for p in existing}

    for proj in path_data["projects"]:
        level = proj["level"]
        if level not in projects_by_level:
            projects_by_level[level] = []
        db_entry = project_db_map.get(proj["number"], {})
        projects_by_level[level].append({
            **proj,
            "completed": bool(db_entry.get("completed", False)),
            "completed_date": db_entry.get("completed_date"),
        })

    for level in sorted(projects_by_level.keys()):
        st.subheader(f"Level {level}")
        for proj in projects_by_level[level]:
            col_check, col_info = st.columns([1, 4])
            with col_check:
                new_val = st.checkbox(
                    f"Project {proj['number']}",
                    value=proj["completed"],
                    key=f"path_{selected_path}_{proj['number']}",
                )
                if new_val != proj["completed"]:
                    toggle_project_complete(selected_path, proj["number"], new_val)
                    st.rerun()
            with col_info:
                status = " (Completed)" if proj["completed"] else ""
                st.write(f"**{proj['name']}**{status}")
                st.caption(proj["objective"])


# ===================================================================
# TAB 5: MEETING COMPANION
# ===================================================================
with tab_meeting:
    st.header("Meeting Companion")

    mtab_timer, mtab_topics, mtab_ah, mtab_roles = st.tabs([
        "Speech Timer", "Table Topics", "Ah Counter", "Meeting Roles",
    ])

    # --- Meeting Timer ---
    with mtab_timer:
        st.subheader("Speech Timer")
        st.write("Track speech time with Green/Yellow/Red indicators.")

        tc1, tc2, tc3 = st.columns(3)
        green_min = tc1.number_input("Green (min)", min_value=1, max_value=30, value=5)
        yellow_min = tc2.number_input("Yellow (min)", min_value=1, max_value=30, value=6)
        red_min = tc3.number_input("Red (min)", min_value=1, max_value=30, value=7)

        green_sec = green_min * 60
        yellow_sec = yellow_min * 60
        red_sec = red_min * 60

        # Timer state management
        if "timer_running" not in st.session_state:
            st.session_state.timer_running = False
            st.session_state.timer_start = None
            st.session_state.timer_elapsed = 0

        btn1, btn2, btn3 = st.columns(3)
        with btn1:
            if st.button("Start Timer", use_container_width=True, type="primary"):
                st.session_state.timer_running = True
                st.session_state.timer_start = time.time()
                st.session_state.timer_elapsed = 0
        with btn2:
            if st.button("Stop Timer", use_container_width=True):
                if st.session_state.timer_running and st.session_state.timer_start:
                    st.session_state.timer_elapsed = time.time() - st.session_state.timer_start
                st.session_state.timer_running = False
        with btn3:
            if st.button("Reset Timer", use_container_width=True):
                st.session_state.timer_running = False
                st.session_state.timer_start = None
                st.session_state.timer_elapsed = 0

        # Display
        if st.session_state.timer_running and st.session_state.timer_start:
            elapsed = time.time() - st.session_state.timer_start
        else:
            elapsed = st.session_state.timer_elapsed

        color = get_color_for_time(elapsed, green_sec, yellow_sec, red_sec)
        time_str = format_duration(elapsed)

        # Color display
        color_map = {
            "white": "#f0f0f0",
            "green": "#27ae60",
            "orange": "#f39c12",
            "red": "#e74c3c",
        }
        text_color = "black" if color == "white" else "white"
        bg = color_map.get(color, "#f0f0f0")

        st.markdown(
            f'<div style="background-color:{bg};color:{text_color};'
            f'text-align:center;padding:40px;border-radius:15px;'
            f'font-size:4rem;font-weight:bold;margin:20px 0;">'
            f'{time_str}</div>',
            unsafe_allow_html=True,
        )

        legend_cols = st.columns(3)
        legend_cols[0].markdown(
            f'<div style="background:#27ae60;color:white;text-align:center;'
            f'padding:8px;border-radius:5px;">Green: {green_min} min</div>',
            unsafe_allow_html=True,
        )
        legend_cols[1].markdown(
            f'<div style="background:#f39c12;color:white;text-align:center;'
            f'padding:8px;border-radius:5px;">Yellow: {yellow_min} min</div>',
            unsafe_allow_html=True,
        )
        legend_cols[2].markdown(
            f'<div style="background:#e74c3c;color:white;text-align:center;'
            f'padding:8px;border-radius:5px;">Red: {red_min} min</div>',
            unsafe_allow_html=True,
        )

        if st.session_state.timer_running:
            time.sleep(1)
            st.rerun()

    # --- Table Topics ---
    with mtab_topics:
        st.subheader("Table Topics Generator")
        st.write("Get a random impromptu speaking topic.")

        if st.button("Generate Random Topic", type="primary", use_container_width=True):
            topic = random.choice(TABLE_TOPICS)
            st.session_state.current_topic = topic

        if "current_topic" in st.session_state:
            st.markdown(
                f'<div style="background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);'
                f'color:white;text-align:center;padding:30px;border-radius:15px;'
                f'font-size:1.4rem;margin:20px 0;">'
                f'{st.session_state.current_topic}</div>',
                unsafe_allow_html=True,
            )

        st.divider()
        with st.expander("View All Topics"):
            for i, topic in enumerate(TABLE_TOPICS, 1):
                st.write(f"{i}. {topic}")

    # --- Ah Counter ---
    with mtab_ah:
        st.subheader("Ah Counter")
        st.write("Tap to count filler words for speakers during meetings.")

        if "ah_counts" not in st.session_state:
            st.session_state.ah_counts = {}

        # Add speaker
        new_speaker = st.text_input("Add Speaker Name")
        if st.button("Add Speaker") and new_speaker.strip():
            if new_speaker not in st.session_state.ah_counts:
                st.session_state.ah_counts[new_speaker] = 0
                st.rerun()

        # Display counters
        if st.session_state.ah_counts:
            for speaker in list(st.session_state.ah_counts.keys()):
                sc1, sc2, sc3 = st.columns([3, 1, 1])
                with sc1:
                    st.write(f"**{speaker}**: {st.session_state.ah_counts[speaker]} filler words")
                with sc2:
                    if st.button("+1", key=f"ah_plus_{speaker}"):
                        st.session_state.ah_counts[speaker] += 1
                        st.rerun()
                with sc3:
                    if st.button("Reset", key=f"ah_reset_{speaker}"):
                        st.session_state.ah_counts[speaker] = 0
                        st.rerun()

            st.divider()
            if st.button("Clear All Speakers"):
                st.session_state.ah_counts = {}
                st.rerun()

            # Summary
            if any(c > 0 for c in st.session_state.ah_counts.values()):
                st.subheader("Summary")
                summary_df = pd.DataFrame(
                    list(st.session_state.ah_counts.items()),
                    columns=["Speaker", "Filler Count"],
                ).sort_values("Filler Count", ascending=False)
                st.dataframe(summary_df, use_container_width=True, hide_index=True)
        else:
            st.caption("Add speakers to start counting.")

    # --- Meeting Roles ---
    with mtab_roles:
        st.subheader("Meeting Roles Checklist")
        st.write("Track role assignments for your meeting.")

        if "role_assignments" not in st.session_state:
            st.session_state.role_assignments = {}

        for role_info in MEETING_ROLES:
            role = role_info["role"]
            rc1, rc2, rc3 = st.columns([2, 2, 1])
            with rc1:
                st.write(f"**{role}**")
                st.caption(role_info["description"])
            with rc2:
                assigned = st.text_input(
                    "Assigned to",
                    value=st.session_state.role_assignments.get(role, ""),
                    key=f"role_{role}",
                    label_visibility="collapsed",
                    placeholder="Enter member name",
                )
                st.session_state.role_assignments[role] = assigned
            with rc3:
                if assigned:
                    st.write("Assigned")
                else:
                    st.write("Open")


# ===================================================================
# TAB 6: SPEECH PREPARATION
# ===================================================================
with tab_prep:
    st.header("Speech Preparation Tools")

    ptab_outline, ptab_timer, ptab_wordcount = st.tabs([
        "Speech Outline Builder", "Practice Timer", "Word Count",
    ])

    # --- Outline Builder ---
    with ptab_outline:
        st.subheader("Speech Outline Builder")
        st.write("Structure your speech with this template.")

        with st.form("outline_form"):
            title = st.text_input("Speech Title", placeholder="Enter your speech title")
            opening = st.text_area("Opening Hook",
                                   placeholder="Start with a question, quote, story, or startling fact...",
                                   height=80)
            point1 = st.text_area("Point 1", placeholder="First main point...", height=80)
            point2 = st.text_area("Point 2", placeholder="Second main point...", height=80)
            point3 = st.text_area("Point 3", placeholder="Third main point...", height=80)
            conclusion = st.text_area("Conclusion", placeholder="Summarize your key points...", height=80)
            cta = st.text_area("Call to Action", placeholder="What do you want the audience to do?", height=60)

            submitted = st.form_submit_button("Save Outline", type="primary", use_container_width=True)
            if submitted and title.strip():
                outline_id = save_outline(title, opening, point1, point2, point3, conclusion, cta)
                st.success(f"Outline '{title}' saved!")

        # Saved outlines
        st.divider()
        st.subheader("Saved Outlines")
        outlines = get_all_outlines()
        if outlines:
            for outline in outlines:
                with st.expander(f"{outline['title']} - {format_date(outline['created_at'][:10] if outline['created_at'] else '')}"):
                    if outline["opening"]:
                        st.write(f"**Opening:** {outline['opening']}")
                    if outline["point1"]:
                        st.write(f"**Point 1:** {outline['point1']}")
                    if outline["point2"]:
                        st.write(f"**Point 2:** {outline['point2']}")
                    if outline["point3"]:
                        st.write(f"**Point 3:** {outline['point3']}")
                    if outline["conclusion"]:
                        st.write(f"**Conclusion:** {outline['conclusion']}")
                    if outline["cta"]:
                        st.write(f"**Call to Action:** {outline['cta']}")

                    # Word count for this outline
                    all_text = " ".join(filter(None, [
                        outline["opening"], outline["point1"], outline["point2"],
                        outline["point3"], outline["conclusion"], outline["cta"],
                    ]))
                    wc = len(all_text.split()) if all_text.strip() else 0
                    est = estimate_speaking_time(wc)
                    st.caption(f"Word count: {wc} | Estimated time: {est['formatted']}")

                    if st.button("Delete", key=f"del_outline_{outline['id']}"):
                        delete_outline(outline["id"])
                        st.rerun()
        else:
            st.caption("No outlines saved yet.")

    # --- Practice Timer ---
    with ptab_timer:
        st.subheader("Practice Countdown Timer")
        st.write("Set a countdown timer for your practice sessions.")

        countdown_min = st.number_input("Timer duration (minutes)", min_value=1, max_value=60, value=7)

        if "countdown_running" not in st.session_state:
            st.session_state.countdown_running = False
            st.session_state.countdown_end = None
            st.session_state.countdown_total = 0

        cb1, cb2 = st.columns(2)
        with cb1:
            if st.button("Start Countdown", type="primary", use_container_width=True):
                st.session_state.countdown_running = True
                st.session_state.countdown_total = countdown_min * 60
                st.session_state.countdown_end = time.time() + st.session_state.countdown_total
        with cb2:
            if st.button("Stop Countdown", use_container_width=True):
                st.session_state.countdown_running = False

        if st.session_state.countdown_running and st.session_state.countdown_end:
            remaining = max(0, st.session_state.countdown_end - time.time())
            if remaining <= 0:
                st.session_state.countdown_running = False
                st.markdown(
                    '<div style="background:#e74c3c;color:white;text-align:center;'
                    'padding:40px;border-radius:15px;font-size:3rem;font-weight:bold;">'
                    'TIME IS UP!</div>',
                    unsafe_allow_html=True,
                )
            else:
                pct = remaining / st.session_state.countdown_total if st.session_state.countdown_total else 0
                time_str = format_duration(remaining)
                bg_color = "#27ae60" if pct > 0.3 else ("#f39c12" if pct > 0.1 else "#e74c3c")
                st.markdown(
                    f'<div style="background:{bg_color};color:white;text-align:center;'
                    f'padding:40px;border-radius:15px;font-size:4rem;font-weight:bold;">'
                    f'{time_str}</div>',
                    unsafe_allow_html=True,
                )
                st.progress(pct)
                time.sleep(1)
                st.rerun()
        elif not st.session_state.countdown_running:
            st.markdown(
                f'<div style="background:#f0f0f0;color:#333;text-align:center;'
                f'padding:40px;border-radius:15px;font-size:4rem;font-weight:bold;">'
                f'{format_duration(countdown_min * 60)}</div>',
                unsafe_allow_html=True,
            )

    # --- Word Count ---
    with ptab_wordcount:
        st.subheader("Word Count & Speaking Time Estimator")
        st.write("Paste your speech text to get word count and estimated speaking time.")

        speech_text = st.text_area("Your Speech Text", height=300,
                                   placeholder="Paste or type your speech here...")

        wpm_estimate = st.slider("Your speaking pace (WPM)", 100, 200, 140)

        if speech_text.strip():
            words = speech_text.split()
            word_count = len(words)
            char_count = len(speech_text)
            sentence_count = len([s for s in speech_text.split('.') if s.strip()])
            est = estimate_speaking_time(word_count, wpm_estimate)

            wc1, wc2, wc3, wc4 = st.columns(4)
            wc1.metric("Words", word_count)
            wc2.metric("Characters", char_count)
            wc3.metric("Sentences", sentence_count)
            wc4.metric("Est. Speaking Time", est["formatted"])

            # Reading level indicator
            avg_words_per_sentence = word_count / max(sentence_count, 1)
            st.write(f"**Average words per sentence:** {avg_words_per_sentence:.1f}")
            if avg_words_per_sentence > 25:
                st.warning("Your sentences are quite long. Consider breaking them up for clarity.")
            elif avg_words_per_sentence < 10:
                st.info("Your sentences are very short. Consider varying sentence length for better flow.")
            else:
                st.success("Good sentence length for spoken delivery.")


# --- Sidebar ---
with st.sidebar:
    st.header("About")
    st.write(
        "**SpeakBetter** helps you improve your public speaking skills with "
        "speech analysis, AI coaching, and Toastmasters tools."
    )
    st.divider()
    st.subheader("Quick Stats")
    sessions = get_all_sessions()
    st.metric("Total Sessions", len(sessions))
    if sessions:
        latest = sessions[0]
        st.metric("Latest Score", f"{latest['wpm']:.0f} WPM")
        st.metric("Latest Fillers", latest["filler_count"])

    st.divider()
    st.subheader("Settings")
    st.caption(f"Ideal WPM Range: {IDEAL_WPM_MIN}-{IDEAL_WPM_MAX}")
    st.caption(f"Tracked Filler Words: {len(FILLER_WORDS)}")
    st.caption("Demo mode active (no API keys configured)")
