import streamlit as st
import tempfile
import os
import sys
from datetime import datetime
from pathlib import Path

# ── Import backend without triggering CLI entry point ──────────────────────────
from dotenv import load_dotenv
load_dotenv()

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from main import run_pipeline
from core.rag_engine import ask_question

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI-video_assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* Reset & base */
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background-color: #0B1020; color: #E2E8F0; }

/* Hide default Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2rem 2rem 2rem; max-width: 1200px; }

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #111827 !important;
    border-right: 1px solid #1E293B;
}
[data-testid="stSidebar"] .block-container { padding: 1rem; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #6366F1, #4F46E5);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.5rem 1.2rem;
    font-weight: 500;
    font-size: 0.9rem;
    transition: all 0.2s ease;
    width: 100%;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #4F46E5, #4338CA);
    transform: translateY(-1px);
    box-shadow: 0 4px 15px rgba(99,102,241,0.4);
}
.stButton > button:active { transform: translateY(0); }

/* Inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    background-color: #1E293B !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
    color: #E2E8F0 !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #6366F1 !important;
    box-shadow: 0 0 0 2px rgba(99,102,241,0.2) !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background-color: #111827;
    border-radius: 10px;
    padding: 4px;
    gap: 4px;
    border: 1px solid #1E293B;
}
.stTabs [data-baseweb="tab"] {
    background-color: transparent;
    border-radius: 8px;
    color: #94A3B8;
    font-weight: 500;
    padding: 0.5rem 1rem;
}
.stTabs [aria-selected="true"] {
    background-color: #6366F1 !important;
    color: white !important;
}

/* Cards */
.card {
    background: #111827;
    border: 1px solid #1E293B;
    border-radius: 12px;
    padding: 1.25rem;
    margin-bottom: 0.75rem;
    transition: border-color 0.2s;
}
.card:hover { border-color: #6366F1; }

.metric-card {
    background: linear-gradient(135deg, #111827, #1E293B);
    border: 1px solid #1E293B;
    border-radius: 12px;
    padding: 1.25rem;
    text-align: center;
}

.feature-card {
    background: #111827;
    border: 1px solid #1E293B;
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
    transition: all 0.2s;
    height: 100%;
}
.feature-card:hover {
    border-color: #6366F1;
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(99,102,241,0.15);
}

/* Chat bubbles */
.chat-user {
    background: linear-gradient(135deg, #6366F1, #4F46E5);
    border-radius: 18px 18px 4px 18px;
    padding: 0.75rem 1rem;
    margin: 0.5rem 0;
    margin-left: 20%;
    color: white;
    font-size: 0.9rem;
}
.chat-ai {
    background: #1E293B;
    border: 1px solid #334155;
    border-radius: 18px 18px 18px 4px;
    padding: 0.75rem 1rem;
    margin: 0.5rem 0;
    margin-right: 20%;
    color: #E2E8F0;
    font-size: 0.9rem;
}
.chat-label-user { text-align: right; font-size: 0.75rem; color: #94A3B8; margin-bottom: 2px; }
.chat-label-ai { font-size: 0.75rem; color: #94A3B8; margin-bottom: 2px; }

/* Nav buttons */
.nav-btn {
    display: block;
    width: 100%;
    padding: 0.6rem 1rem;
    border-radius: 8px;
    border: none;
    background: transparent;
    color: #94A3B8;
    text-align: left;
    cursor: pointer;
    font-size: 0.9rem;
    margin-bottom: 2px;
    transition: all 0.15s;
}
.nav-btn:hover { background: #1E293B; color: #E2E8F0; }
.nav-btn.active { background: #1E293B; color: #6366F1; font-weight: 600; }

/* Badges */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
}
.badge-blue { background: rgba(99,102,241,0.15); color: #6366F1; border: 1px solid rgba(99,102,241,0.3); }
.badge-cyan { background: rgba(34,211,238,0.1); color: #22D3EE; border: 1px solid rgba(34,211,238,0.3); }
.badge-green { background: rgba(34,197,94,0.1); color: #22C55E; border: 1px solid rgba(34,197,94,0.3); }

/* Divider */
.divider { border: none; border-top: 1px solid #1E293B; margin: 1rem 0; }

/* Scrollable transcript */
.transcript-box {
    background: #0B1020;
    border: 1px solid #1E293B;
    border-radius: 8px;
    padding: 1rem;
    max-height: 400px;
    overflow-y: auto;
    font-size: 0.875rem;
    line-height: 1.7;
    color: #CBD5E1;
    white-space: pre-wrap;
}

/* Upload area */
[data-testid="stFileUploader"] {
    background: #111827;
    border: 2px dashed #334155;
    border-radius: 12px;
    padding: 1rem;
}
[data-testid="stFileUploader"]:hover { border-color: #6366F1; }

/* Radio */
.stRadio > div { gap: 0.5rem; }
.stRadio label { color: #94A3B8 !important; }

/* Spinner */
.stSpinner > div { border-top-color: #6366F1 !important; }

/* Success/error */
.stSuccess { background: rgba(34,197,94,0.1) !important; border: 1px solid rgba(34,197,94,0.3) !important; border-radius: 8px !important; }
.stError { background: rgba(239,68,68,0.1) !important; border: 1px solid rgba(239,68,68,0.3) !important; border-radius: 8px !important; }
.stWarning { background: rgba(234,179,8,0.1) !important; border: 1px solid rgba(234,179,8,0.3) !important; border-radius: 8px !important; }

/* Download button */
[data-testid="stDownloadButton"] > button {
    background: #1E293B !important;
    border: 1px solid #334155 !important;
    color: #E2E8F0 !important;
    font-size: 0.8rem !important;
    padding: 0.35rem 0.8rem !important;
}
[data-testid="stDownloadButton"] > button:hover {
    border-color: #6366F1 !important;
    background: #1E293B !important;
    transform: none !important;
    box-shadow: none !important;
}
</style>
""", unsafe_allow_html=True)


# ── Session state initialization ───────────────────────────────────────────────
def init_state():
    defaults = {
        "page": "Dashboard",
        "language": "english",
        "result": None,           # current pipeline result dict
        "chat_messages": [],      # list of {"role": "user"|"ai", "content": str}
        "history": [],            # list of past analysis dicts for My Analysis page
        "task_checks": {},        # checkbox states keyed by task index
        "processing": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ── Helper: count items in a numbered-list string ──────────────────────────────
def count_items(text: str) -> int:
    if not text:
        return 0
    return sum(1 for line in text.strip().splitlines() if line.strip() and line.strip()[0].isdigit())


# ── Sidebar ────────────────────────────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        # Logo & branding
        st.markdown("""
        <div style="padding: 0.5rem 0 1.5rem 0; text-align: center;">
            <div style="font-size: 2.5rem; margin-bottom: 0.25rem;">🧠</div>
            <div style="font-size: 1.3rem; font-weight: 700; color: #E2E8F0; letter-spacing: -0.5px;">MeetMind AI</div>
            <div style="font-size: 0.75rem; color: #6366F1; font-weight: 500; margin-top: 2px;">Intelligent Video & Meeting Assistant</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # Navigation
        st.markdown('<div style="font-size:0.7rem;color:#475569;font-weight:600;letter-spacing:1px;margin-bottom:0.5rem;">NAVIGATION</div>', unsafe_allow_html=True)

        nav_items = [
            ("🏠", "Dashboard"),
            ("✨", "New Analysis"),
            ("📂", "My Analysis"),
            ("💬", "AI Chat"),
            ("⚙️", "Settings"),
        ]
        for icon, label in nav_items:
            active = "active" if st.session_state.page == label else ""
            if st.button(f"{icon}  {label}", key=f"nav_{label}", use_container_width=True):
                st.session_state.page = label
                st.rerun()

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # Language selection
        st.markdown('<div style="font-size:0.7rem;color:#475569;font-weight:600;letter-spacing:1px;margin-bottom:0.5rem;">LANGUAGE</div>', unsafe_allow_html=True)
        lang = st.selectbox(
            "Transcription Language",
            ["english", "hinglish"],
            index=0 if st.session_state.language == "english" else 1,
            label_visibility="collapsed",
            key="sidebar_lang",
        )
        if lang != st.session_state.language:
            st.session_state.language = lang

        # Footer
        st.markdown("""
        <div style="position:fixed;bottom:1rem;left:0;width:260px;text-align:center;padding:0 1rem;">
            <div style="font-size:0.7rem;color:#334155;">
                <span style="color:#22C55E;">●</span> AI Engine Active
            </div>
            <div style="font-size:0.65rem;color:#1E293B;margin-top:2px;">Powered by Groq · Whisper · LangChain</div>
        </div>
        """, unsafe_allow_html=True)


# ── Page: Dashboard ────────────────────────────────────────────────────────────
def render_dashboard():
    st.markdown("""
    <div style="margin-bottom:2rem;">
        <h1 style="font-size:2rem;font-weight:700;color:#E2E8F0;margin:0;letter-spacing:-0.5px;">
            Your meetings, understood by AI.
        </h1>
        <p style="color:#64748B;margin-top:0.5rem;font-size:1rem;">
            Upload a video or paste a YouTube link — AI-Assistant handles the rest.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # CTA button
    col_btn, col_space = st.columns([1, 3])
    with col_btn:
        if st.button("✨  Start New Analysis", key="dash_new"):
            st.session_state.page = "New Analysis"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # Feature cards
    st.markdown('<div style="font-size:0.8rem;color:#475569;font-weight:600;letter-spacing:1px;margin-bottom:1rem;">CAPABILITIES</div>', unsafe_allow_html=True)
    features = [
        ("🎙️", "Smart Transcription", "Whisper & Sarvam AI for English and Hinglish audio"),
        ("📋", "AI Summarization", "Concise bullet-point summaries of any meeting"),
        ("✅", "Action Items", "Automatically extract tasks, owners, and deadlines"),
        ("🔑", "Key Decisions", "Surface the most important decisions made"),
        ("💬", "AI Chat (RAG)", "Ask anything about your meeting in natural language"),
    ]
    cols = st.columns(5)
    for col, (icon, title, desc) in zip(cols, features):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <div style="font-size:1.8rem;margin-bottom:0.75rem;">{icon}</div>
                <div style="font-weight:600;color:#E2E8F0;font-size:0.9rem;margin-bottom:0.4rem;">{title}</div>
                <div style="color:#64748B;font-size:0.78rem;line-height:1.5;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Recent analyses
    st.markdown('<div style="font-size:0.8rem;color:#475569;font-weight:600;letter-spacing:1px;margin-bottom:1rem;">RECENT ANALYSES</div>', unsafe_allow_html=True)

    if not st.session_state.history:
        st.markdown("""
        <div class="card" style="text-align:center;padding:2.5rem;">
            <div style="font-size:2rem;margin-bottom:0.75rem;">📭</div>
            <div style="color:#475569;font-size:0.9rem;">No analyses yet. Start by analyzing a video or meeting.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for item in reversed(st.session_state.history[-5:]):
            c1, c2 = st.columns([5, 1])
            with c1:
                st.markdown(f"""
                <div class="card">
                    <div style="font-weight:600;color:#E2E8F0;margin-bottom:0.3rem;">{item['title']}</div>
                    <div style="color:#64748B;font-size:0.8rem;margin-bottom:0.5rem;">{item['date']}</div>
                    <div style="color:#94A3B8;font-size:0.82rem;">{item['summary'][:120]}...</div>
                    <div style="margin-top:0.6rem;">
                        <span class="badge badge-blue">✅ {item['action_count']} actions</span>&nbsp;
                        <span class="badge badge-cyan">🔑 {item['decision_count']} decisions</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                if st.button("Open", key=f"open_{item['id']}"):
                    st.session_state.result = item["result"]
                    st.session_state.page = "New Analysis"
                    st.rerun()


# ── Page: New Analysis ─────────────────────────────────────────────────────────
def render_new_analysis():
    st.markdown("""
    <h2 style="font-size:1.5rem;font-weight:700;color:#E2E8F0;margin-bottom:0.25rem;">New Analysis</h2>
    <p style="color:#64748B;font-size:0.9rem;margin-bottom:1.5rem;">Analyze a YouTube video or upload a local audio/video file.</p>
    """, unsafe_allow_html=True)

    # If result already exists, show results directly
    if st.session_state.result:
        col_new, _ = st.columns([1, 4])
        with col_new:
            if st.button("🔄  Analyze Another"):
                st.session_state.result = None
                st.session_state.chat_messages = []
                st.rerun()
        render_results(st.session_state.result)
        return

    # Input form
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)

        input_mode = st.radio(
            "Input type",
            ["🔗  YouTube URL", "📁  Upload File"],
            horizontal=True,
            label_visibility="collapsed",
        )

        youtube_url = ""
        uploaded_file = None

        if "YouTube" in input_mode:
            youtube_url = st.text_input(
                "YouTube URL",
                placeholder="https://www.youtube.com/watch?v=...",
                label_visibility="collapsed",
            )
        else:
            uploaded_file = st.file_uploader(
                "Upload audio or video",
                type=["mp3", "wav", "m4a", "mp4", "mov"],
                label_visibility="collapsed",
            )

        lang_col, btn_col = st.columns([2, 1])
        with lang_col:
            lang = st.selectbox(
                "Language",
                ["english", "hinglish"],
                index=0 if st.session_state.language == "english" else 1,
                key="analysis_lang",
            )
        with btn_col:
            st.markdown("<br>", unsafe_allow_html=True)
            analyze_clicked = st.button("🚀  Analyze Video", key="analyze_btn")

        st.markdown('</div>', unsafe_allow_html=True)

    # Validation & processing
    if analyze_clicked:
        # Validate
        if "YouTube" in input_mode and not youtube_url.strip():
            st.error("⚠️  Please enter a YouTube URL.")
            return
        if "Upload" in input_mode and uploaded_file is None:
            st.error("⚠️  Please upload a file.")
            return
        if "YouTube" in input_mode and not (youtube_url.startswith("http://") or youtube_url.startswith("https://")):
            st.error("⚠️  Invalid URL. Must start with http:// or https://")
            return

        st.session_state.language = lang
        tmp_path = None

        try:
            with st.spinner("🧠  MeetMind AI is processing your video — this may take a few minutes..."):
                if "Upload" in input_mode:
                    suffix = Path(uploaded_file.name).suffix
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                        tmp.write(uploaded_file.read())
                        tmp_path = tmp.name
                    source = tmp_path
                else:
                    source = youtube_url.strip()

                result = run_pipeline(source, language=lang)

            # Store result in session state
            st.session_state.result = result
            st.session_state.chat_messages = []
            st.session_state.task_checks = {}

            # Save to history
            st.session_state.history.append({
                "id": datetime.now().strftime("%Y%m%d%H%M%S"),
                "title": result.get("title", "Untitled"),
                "date": datetime.now().strftime("%B %d, %Y  %H:%M"),
                "summary": result.get("summary", ""),
                "action_count": count_items(result.get("action_items", "")),
                "decision_count": count_items(result.get("decisions", "")),
                "result": result,
            })

            st.success("✅  Analysis complete!")
            st.rerun()

        except Exception as e:
            st.error(f"❌  Processing failed: {e}")
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass


# ── Results dashboard ──────────────────────────────────────────────────────────
def render_results(result: dict):
    title = result.get("title", "Untitled Meeting")
    summary = result.get("summary", "")
    action_items = result.get("action_items", "")
    decisions = result.get("decisions", "")
    questions = result.get("questions", "")
    transcript = result.get("transcript", "")

    action_count = count_items(action_items)
    decision_count = count_items(decisions)
    question_count = count_items(questions)

    # Title bar
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#111827,#1E293B);border:1px solid #1E293B;
                border-radius:12px;padding:1.25rem 1.5rem;margin-bottom:1.25rem;">
        <div style="font-size:1.3rem;font-weight:700;color:#E2E8F0;">{title}</div>
        <div style="color:#64748B;font-size:0.8rem;margin-top:4px;">
            Analysis completed · {datetime.now().strftime("%B %d, %Y")}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Metric row
    m1, m2, m3 = st.columns(3)
    for col, icon, label, val, color in [
        (m1, "✅", "Action Items", action_count, "#6366F1"),
        (m2, "🔑", "Key Decisions", decision_count, "#22D3EE"),
        (m3, "❓", "Open Questions", question_count, "#F59E0B"),
    ]:
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size:1.6rem;">{icon}</div>
                <div style="font-size:1.8rem;font-weight:700;color:{color};margin:0.25rem 0;">{val}</div>
                <div style="color:#64748B;font-size:0.8rem;">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋  Overview",
        "✅  Action Items",
        "🔑  Key Decisions",
        "❓  Open Questions",
        "📄  Transcript",
    ])

    # ── Tab 1: Overview ────────────────────────────────────────────────────────
    with tab1:
        st.markdown('<div style="font-weight:600;color:#94A3B8;font-size:0.8rem;letter-spacing:1px;margin-bottom:0.75rem;">AI SUMMARY</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="card" style="line-height:1.8;color:#CBD5E1;">{summary}</div>', unsafe_allow_html=True)

        dl_col, _ = st.columns([1, 3])
        with dl_col:
            st.download_button(
                "⬇️  Download Summary",
                data=f"Meeting Title: {title}\n\nSummary:\n{summary}",
                file_name="summary.txt",
                mime="text/plain",
                use_container_width=True,
            )

    # ── Tab 2: Action Items ────────────────────────────────────────────────────
    with tab2:
        if not action_items or "No action items" in action_items:
            st.markdown('<div class="card" style="text-align:center;color:#475569;padding:2rem;">No action items found.</div>', unsafe_allow_html=True)
        else:
            lines = [l for l in action_items.strip().splitlines() if l.strip()]
            task_idx = 0
            for line in lines:
                if line.strip() and line.strip()[0].isdigit():
                    key = f"task_{task_idx}"
                    if key not in st.session_state.task_checks:
                        st.session_state.task_checks[key] = False
                    checked = st.session_state.task_checks[key]
                    text_style = "text-decoration:line-through;color:#475569;" if checked else "color:#E2E8F0;"
                    col_check, col_text = st.columns([0.5, 9.5])
                    with col_check:
                        new_val = st.checkbox("", value=checked, key=f"cb_{task_idx}")
                        st.session_state.task_checks[key] = new_val
                    with col_text:
                        st.markdown(f'<div class="card" style="{text_style}padding:0.75rem 1rem;">{line}</div>', unsafe_allow_html=True)
                    task_idx += 1
                else:
                    st.markdown(f'<div style="color:#64748B;font-size:0.85rem;padding:0.2rem 0.5rem;">{line}</div>', unsafe_allow_html=True)

        dl_col2, _ = st.columns([1, 3])
        with dl_col2:
            st.download_button(
                "⬇️  Download Action Items",
                data=f"Action Items — {title}\n\n{action_items}",
                file_name="action_items.txt",
                mime="text/plain",
                use_container_width=True,
            )

    # ── Tab 3: Key Decisions ───────────────────────────────────────────────────
    with tab3:
        if not decisions or "No key decisions" in decisions:
            st.markdown('<div class="card" style="text-align:center;color:#475569;padding:2rem;">No key decisions found.</div>', unsafe_allow_html=True)
        else:
            for line in decisions.strip().splitlines():
                if line.strip():
                    is_numbered = line.strip()[0].isdigit()
                    icon = "🔑" if is_numbered else "›"
                    color = "#E2E8F0" if is_numbered else "#64748B"
                    st.markdown(f'<div class="card" style="color:{color};display:flex;gap:0.75rem;align-items:flex-start;"><span>{icon}</span><span>{line}</span></div>', unsafe_allow_html=True)

        dl_col3, _ = st.columns([1, 3])
        with dl_col3:
            st.download_button(
                "⬇️  Download Decisions",
                data=f"Key Decisions — {title}\n\n{decisions}",
                file_name="decisions.txt",
                mime="text/plain",
                use_container_width=True,
            )

    # ── Tab 4: Open Questions ──────────────────────────────────────────────────
    with tab4:
        if not questions or "No open questions" in questions:
            st.markdown('<div class="card" style="text-align:center;color:#475569;padding:2rem;">No open questions found.</div>', unsafe_allow_html=True)
        else:
            for line in questions.strip().splitlines():
                if line.strip():
                    is_numbered = line.strip()[0].isdigit()
                    color = "#E2E8F0" if is_numbered else "#64748B"
                    icon = "❓" if is_numbered else "›"
                    st.markdown(f'<div class="card" style="color:{color};display:flex;gap:0.75rem;align-items:flex-start;"><span>{icon}</span><span>{line}</span></div>', unsafe_allow_html=True)

        dl_col4, _ = st.columns([1, 3])
        with dl_col4:
            st.download_button(
                "⬇️  Download Questions",
                data=f"Open Questions — {title}\n\n{questions}",
                file_name="questions.txt",
                mime="text/plain",
                use_container_width=True,
            )

    # ── Tab 5: Transcript ──────────────────────────────────────────────────────
    with tab5:
        if not transcript:
            st.markdown('<div class="card" style="text-align:center;color:#475569;padding:2rem;">Transcript not available.</div>', unsafe_allow_html=True)
        else:
            search = st.text_input("🔍  Search transcript", placeholder="Type to filter...", key="transcript_search")
            display_text = transcript
            if search:
                lines = [l for l in transcript.splitlines() if search.lower() in l.lower()]
                display_text = "\n".join(lines) if lines else "No matches found."

            st.markdown(f'<div class="transcript-box">{display_text}</div>', unsafe_allow_html=True)

            dl_col5, _ = st.columns([1, 3])
            with dl_col5:
                st.download_button(
                    "⬇️  Download Transcript",
                    data=transcript,
                    file_name="transcript.txt",
                    mime="text/plain",
                    use_container_width=True,
                )


# ── Page: AI Chat ──────────────────────────────────────────────────────────────
def render_chat():
    st.markdown("""
    <h2 style="font-size:1.5rem;font-weight:700;color:#E2E8F0;margin-bottom:0.25rem;">💬 AI Chat</h2>
    <p style="color:#64748B;font-size:0.9rem;margin-bottom:1.5rem;">Ask anything about your analyzed meeting.</p>
    """, unsafe_allow_html=True)

    result = st.session_state.result
    if not result or not result.get("rag_chain"):
        st.markdown("""
        <div class="card" style="text-align:center;padding:3rem;">
            <div style="font-size:2.5rem;margin-bottom:1rem;">💬</div>
            <div style="color:#475569;font-size:0.95rem;margin-bottom:1rem;">No meeting analyzed yet.</div>
            <div style="color:#334155;font-size:0.85rem;">Go to <strong style="color:#6366F1;">New Analysis</strong> to process a video first.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    rag_chain = result["rag_chain"]

    # Example prompts
    st.markdown('<div style="font-size:0.75rem;color:#475569;margin-bottom:0.5rem;">EXAMPLE QUESTIONS</div>', unsafe_allow_html=True)
    examples = [
        "What was discussed?",
        "What tasks were assigned?",
        "What decisions were finalized?",
        "Give me a short recap.",
    ]
    ex_cols = st.columns(len(examples))
    for col, ex in zip(ex_cols, examples):
        with col:
            if st.button(ex, key=f"ex_{ex}"):
                st.session_state.chat_messages.append({"role": "user", "content": ex})
                with st.spinner("Thinking..."):
                    answer = ask_question(rag_chain, ex)
                st.session_state.chat_messages.append({"role": "ai", "content": answer})
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # Chat history
    chat_container = st.container()
    with chat_container:
        if not st.session_state.chat_messages:
            st.markdown("""
            <div style="text-align:center;padding:2rem;color:#334155;font-size:0.9rem;">
                🤖 Ask me anything about your meeting...
            </div>
            """, unsafe_allow_html=True)
        else:
            for msg in st.session_state.chat_messages:
                if msg["role"] == "user":
                    st.markdown(f'<div class="chat-label-user">You</div><div class="chat-user">{msg["content"]}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="chat-label-ai">🧠 MeetMind AI</div><div class="chat-ai">{msg["content"]}</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Input row
    input_col, btn_col, clear_col = st.columns([7, 1.2, 1.2])
    with input_col:
        user_input = st.text_input(
            "Ask a question",
            placeholder="e.g. What are the unresolved issues?",
            label_visibility="collapsed",
            key="chat_input",
        )
    with btn_col:
        send = st.button("Send ➤", key="chat_send", use_container_width=True)
    with clear_col:
        if st.button("🗑️ Clear", key="chat_clear", use_container_width=True):
            st.session_state.chat_messages = []
            st.rerun()

    if send and user_input.strip():
        st.session_state.chat_messages.append({"role": "user", "content": user_input.strip()})
        with st.spinner("🧠 Thinking..."):
            answer = ask_question(rag_chain, user_input.strip())
        st.session_state.chat_messages.append({"role": "ai", "content": answer})
        st.rerun()


# ── Page: My Analysis ─────────────────────────────────────────────────────────
def render_my_analysis():
    st.markdown("""
    <h2 style="font-size:1.5rem;font-weight:700;color:#E2E8F0;margin-bottom:0.25rem;">📂 My Analysis</h2>
    <p style="color:#64748B;font-size:0.9rem;margin-bottom:1.5rem;">Your recent meeting analyses from this session.</p>
    """, unsafe_allow_html=True)

    if not st.session_state.history:
        st.markdown("""
        <div class="card" style="text-align:center;padding:3rem;">
            <div style="font-size:2.5rem;margin-bottom:1rem;">📭</div>
            <div style="color:#475569;font-size:0.95rem;">No analyses yet.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    for item in reversed(st.session_state.history):
        with st.container():
            c1, c2 = st.columns([6, 1])
            with c1:
                st.markdown(f"""
                <div class="card">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                        <div>
                            <div style="font-weight:600;color:#E2E8F0;font-size:1rem;">{item['title']}</div>
                            <div style="color:#475569;font-size:0.78rem;margin-top:2px;">🕐 {item['date']}</div>
                        </div>
                        <div>
                            <span class="badge badge-blue">✅ {item['action_count']}</span>&nbsp;
                            <span class="badge badge-cyan">🔑 {item['decision_count']}</span>
                        </div>
                    </div>
                    <div style="color:#94A3B8;font-size:0.83rem;margin-top:0.75rem;line-height:1.6;">
                        {item['summary'][:200]}...
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                st.markdown("<br><br>", unsafe_allow_html=True)
                if st.button("Open →", key=f"hist_{item['id']}", use_container_width=True):
                    st.session_state.result = item["result"]
                    st.session_state.chat_messages = []
                    st.session_state.task_checks = {}
                    st.session_state.page = "New Analysis"
                    st.rerun()


# ── Page: Settings ─────────────────────────────────────────────────────────────
def render_settings():
    st.markdown("""
    <h2 style="font-size:1.5rem;font-weight:700;color:#E2E8F0;margin-bottom:0.25rem;">⚙️ Settings</h2>
    <p style="color:#64748B;font-size:0.9rem;margin-bottom:1.5rem;">Configure your MeetMind AI preferences.</p>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div style="font-weight:600;color:#E2E8F0;margin-bottom:1rem;">🌐 Default Language</div>', unsafe_allow_html=True)
        lang = st.selectbox(
            "Default transcription language",
            ["english", "hinglish"],
            index=0 if st.session_state.language == "english" else 1,
            key="settings_lang",
        )
        if lang != st.session_state.language:
            st.session_state.language = lang
            st.success("Language updated.")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div style="font-weight:600;color:#E2E8F0;margin-bottom:1rem;">🗑️ Session</div>', unsafe_allow_html=True)
        if st.button("Clear Current Session", key="clear_session"):
            st.session_state.result = None
            st.session_state.chat_messages = []
            st.session_state.history = []
            st.session_state.task_checks = {}
            st.success("Session cleared.")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="card">
            <div style="font-weight:600;color:#E2E8F0;margin-bottom:1rem;">🧠 About MeetMind AI</div>
            <div style="color:#94A3B8;font-size:0.85rem;line-height:1.8;">
                <b style="color:#6366F1;">MeetMind AI</b> is an intelligent meeting assistant that transcribes,
                summarizes, and extracts insights from video and audio content.<br><br>
                <span class="badge badge-blue">v1.0.0</span>&nbsp;
                <span class="badge badge-cyan">Production</span>
            </div>
        </div>
        <br>
        <div class="card">
            <div style="font-weight:600;color:#E2E8F0;margin-bottom:1rem;">⚡ AI Stack</div>
            <div style="color:#94A3B8;font-size:0.85rem;line-height:2;">
                🎙️ <b style="color:#E2E8F0;">Transcription</b> — OpenAI Whisper (local) · Sarvam AI<br>
                🤖 <b style="color:#E2E8F0;">LLM</b> — Groq (openai/gpt-oss-120b)<br>
                🔗 <b style="color:#E2E8F0;">Orchestration</b> — LangChain LCEL<br>
                🗄️ <b style="color:#E2E8F0;">Vector Store</b> — ChromaDB<br>
                📐 <b style="color:#E2E8F0;">Embeddings</b> — HuggingFace Sentence Transformers
            </div>
        </div>
        """, unsafe_allow_html=True)


# ── Main router ────────────────────────────────────────────────────────────────
def main():
    render_sidebar()

    page = st.session_state.page

    if page == "Dashboard":
        render_dashboard()
    elif page == "New Analysis":
        render_new_analysis()
    elif page == "My Analysis":
        render_my_analysis()
    elif page == "AI Chat":
        render_chat()
    elif page == "Settings":
        render_settings()


if __name__ == "__main__":
    main()
