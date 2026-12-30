import os
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from main import run_pipeline
from core.rag_engine import ask_question

load_dotenv()

# --------------------------- Page setup ---------------------------
st.set_page_config(
    page_title="VYBE | AI Video Assistant",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------ Styling ---------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

    :root {
        --bg: #080b12;
        --panel: #101522;
        --panel-2: #141b2b;
        --border: rgba(166, 184, 220, .14);
        --muted: #929db4;
        --text: #f3f6ff;
        --violet: #9b8cff;
        --cyan: #66e3dc;
    }
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background:
            radial-gradient(ellipse at 10% 0%, rgba(91, 75, 180, .18), transparent 32%),
            radial-gradient(ellipse at 90% 5%, rgba(40, 180, 180, .10), transparent 28%),
            var(--bg);
        color: var(--text);
    }
    [data-testid="stHeader"] { background: rgba(8, 11, 18, .8); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101522 0%, #0b0f19 100%);
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] > div { padding-top: 1.5rem; }
    .block-container { padding-top: 1.7rem; padding-bottom: 3rem; max-width: 1450px; }
    h1, h2, h3, h4 { font-family: 'Space Grotesk', sans-serif !important; letter-spacing: -.035em; }
    .brand {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.35rem; font-weight: 700; letter-spacing: -.05em;
        color: #f7f8ff; display: flex; align-items: center; gap: .55rem;
    }
    .brand-mark {
        width: 34px; height: 34px; border-radius: 12px;
        display: inline-flex; align-items: center; justify-content: center;
        background: linear-gradient(135deg, #a99cff, #5de1d7);
        color: #101321; font-weight: 900; box-shadow: 0 0 28px rgba(139, 125, 255, .28);
    }
    .eyebrow {
        text-transform: uppercase; letter-spacing: .18em; font-size: .72rem;
        font-weight: 700; color: var(--cyan); margin-bottom: .6rem;
    }
    .hero-title {
        font-family: 'Space Grotesk', sans-serif; font-size: clamp(2.5rem, 5vw, 4.25rem);
        line-height: 1.02; letter-spacing: -.065em; font-weight: 700; margin: .2rem 0 1rem;
        color: #f7f8ff;
    }
    .gradient-text {
        background: linear-gradient(90deg, #b9adff 0%, #7be8e0 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .hero-copy { color: #a9b3c8; font-size: 1.03rem; max-width: 650px; line-height: 1.7; }
    .surface {
        background: linear-gradient(145deg, rgba(22, 29, 46, .92), rgba(14, 19, 31, .92));
        border: 1px solid var(--border); border-radius: 22px; padding: 1.2rem 1.25rem;
        box-shadow: 0 18px 60px rgba(0,0,0,.14);
    }
    .surface-label { color: #98a5bd; text-transform: uppercase; letter-spacing: .12em; font-size: .68rem; font-weight: 700; }
    .metric { font-family: 'Space Grotesk', sans-serif; font-size: 1.75rem; font-weight: 700; margin-top: .3rem; color: #f6f7ff; }
    .metric-caption { color: #98a5bd; font-size: .82rem; margin-top: .15rem; }
    .pill {
        display: inline-flex; align-items: center; gap: .4rem; border-radius: 999px;
        padding: .38rem .68rem; font-size: .74rem; font-weight: 700;
        color: #bff8ee; background: rgba(61, 206, 185, .10); border: 1px solid rgba(102, 227, 220, .22);
    }
    .section-heading { font-family: 'Space Grotesk', sans-serif; font-size: 1.55rem; font-weight: 700; letter-spacing: -.04em; }
    .section-sub { color: #98a5bd; margin-top: -.35rem; margin-bottom: 1.15rem; font-size: .92rem; }
    .result-box {
        background: rgba(17, 23, 37, .8); border: 1px solid var(--border);
        border-radius: 16px; padding: 1rem 1.1rem; margin-bottom: .75rem;
        color: #e8ecf7; line-height: 1.7;
    }
    .small-muted { color: #929db4; font-size: .83rem; }
    div.stButton > button {
        border-radius: 12px; border: 1px solid rgba(174, 164, 255, .45);
        background: linear-gradient(100deg, #a99cff, #75e2db); color: #101321;
        font-weight: 800; min-height: 2.8rem; transition: all .2s ease;
    }
    div.stButton > button:hover { border-color: #d2ccff; box-shadow: 0 0 28px rgba(139,125,255,.2); transform: translateY(-1px); }
    div[data-testid="stDownloadButton"] > button {
        border-radius: 10px; background: #171e2e; color: #eaf0ff; border: 1px solid var(--border);
    }
    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {
        background-color: #0e1421 !important; border-color: var(--border) !important; border-radius: 12px !important;
    }
    .stTabs [data-baseweb="tab-list"] { gap: .4rem; border-bottom: 1px solid var(--border); }
    .stTabs [data-baseweb="tab"] {
        background: transparent; border-radius: 10px 10px 0 0; padding: .75rem 1rem;
        color: #9ba7bf;
    }
    .stTabs [aria-selected="true"] { color: #d7d0ff !important; border-bottom-color: #a99cff !important; }
    div[data-testid="stExpander"] { background: rgba(17,23,37,.65); border: 1px solid var(--border); border-radius: 14px; }
    [data-testid="stFileUploader"] section { border: 1px dashed rgba(169,156,255,.45); background: rgba(20,27,43,.55); border-radius: 16px; }
    hr { border-color: var(--border); }
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------- Session state ------------------------
if "result" not in st.session_state:
    st.session_state.result = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "source_label" not in st.session_state:
    st.session_state.source_label = ""

# ------------------------------- Sidebar --------------------------
with st.sidebar:
    st.markdown(
        '<div class="brand"><span class="brand-mark">✦</span> VYBE <span style="color:#7e8ba5;font-size:.72rem;font-weight:600;letter-spacing:.12em">STUDIO</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">WORKSPACE</div>', unsafe_allow_html=True)
    page = st.radio(
        "Navigate",
        ["✦  Studio", "▤  Your insights", "◉  Ask your video"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown('<div class="eyebrow">PROCESSING ENGINE</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="result-box"><b>Speech recognition</b><br><span class="small-muted">Whisper · Sarvam</span><br><br><b>Intelligence</b><br><span class="small-muted">Google Gemini</span><br><br><b>Knowledge base</b><br><span class="small-muted">ChromaDB + MiniLM</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="small-muted">Private workspace · Local-first processing where supported</div>', unsafe_allow_html=True)

# ------------------------------- Hero -----------------------------
st.markdown('<div class="eyebrow">YOUR VIDEO, UNDERSTOOD</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-title">Turn hours into<br><span class="gradient-text">clear insights.</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="hero-copy">Drop in a lecture, meeting, or YouTube video. VYBE turns spoken content into searchable knowledge, sharp summaries, decisions, and action items — all in one focused workspace.</div>',
    unsafe_allow_html=True,
)
st.markdown("<br>", unsafe_allow_html=True)

# ----------------------------- Input panel ------------------------
left, right = st.columns([1.15, 0.85], gap="large")
with left:
    st.markdown('<div class="surface"><div class="surface-label">01 / ADD YOUR SOURCE</div><br>', unsafe_allow_html=True)
    input_mode = st.radio("Choose input", ["YouTube link", "Upload a video/audio file"], horizontal=True, label_visibility="collapsed")
    youtube_url = ""
    uploaded_file = None

    if input_mode == "YouTube link":
        youtube_url = st.text_input(
            "YouTube URL",
            placeholder="https://www.youtube.com/watch?v=…",
            label_visibility="collapsed",
        )
        st.caption("Paste a public video URL. Audio will be extracted automatically.")
    else:
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=["mp4", "mov", "mkv", "webm", "mp3", "wav", "m4a", "aac", "flac", "ogg"],
            help="Video or audio files supported by your installed FFmpeg build.",
        )
        st.caption("Your file is temporarily saved for processing. Large files may take a while.")
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown('<div class="surface"><div class="surface-label">02 / SET PREFERENCES</div><br>', unsafe_allow_html=True)
    language_choice = st.selectbox(
        "Spoken language",
        ["English", "Hindi / Hinglish"],
        index=0,
        help="English uses local Whisper. Hindi / Hinglish uses your configured Sarvam transcription route.",
    )
    st.markdown(
        '<div class="result-box"><span class="pill">✦ AI WORKFLOW</span><br><br><b>Automatic output</b><br><span class="small-muted">Transcript · Summary · Action items · Decisions · Open questions · AI chat</span></div>',
        unsafe_allow_html=True,
    )
    process_clicked = st.button("✦  Analyze video", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------- Run pipeline ------------------------
if process_clicked:
    source = None
    temp_path = None

    if input_mode == "YouTube link":
        if not youtube_url.strip():
            st.error("Add a YouTube URL first.")
        elif not youtube_url.strip().startswith(("https://", "http://")):
            st.error("Please enter a valid URL starting with http:// or https://.")
        else:
            source = youtube_url.strip()
            st.session_state.source_label = youtube_url.strip()
    else:
        if uploaded_file is None:
            st.error("Upload a video or audio file first.")
        else:
            suffix = Path(uploaded_file.name).suffix or ".mp4"
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
                    temp.write(uploaded_file.getbuffer())
                    temp_path = temp.name
                source = temp_path
                st.session_state.source_label = uploaded_file.name
            except Exception as exc:
                st.error(f"Could not prepare the uploaded file: {exc}")

    if source:
        if not os.getenv("GOOGLE_API_KEY"):
            st.error("GOOGLE_API_KEY was not found. Add it to your .env file and restart Streamlit.")
        else:
            try:
                with st.status("Preparing your video intelligence workspace…", expanded=True) as status:
                    st.write("Extracting and preparing audio")
                    st.write("Transcribing speech")
                    st.write("Generating your summary and meeting insights")
                    st.write("Building a searchable knowledge base")
                    result = run_pipeline(
                        source,
                        language="hinglish" if language_choice == "Hindi / Hinglish" else "english",
                    )
                    st.session_state.result = result
                    st.session_state.chat_history = []
                    status.update(label="Your video is ready to explore.", state="complete", expanded=False)
                st.success("Analysis complete. Explore the tabs below.")
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")
                st.info("Check your API keys, FFmpeg installation, model availability, and terminal logs.")
            finally:
                if temp_path and os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except OSError:
                        pass

# ----------------------------- Results ----------------------------
result = st.session_state.result

if result:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        f'<div class="surface"><div class="eyebrow">ANALYSIS COMPLETE</div><div style="font-family:Space Grotesk;font-size:1.8rem;font-weight:700;letter-spacing:-.04em">{result.get("title", "Your video insights")}</div><div class="small-muted">{st.session_state.source_label or "Processed source"} · Ready to explore</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    transcript = result.get("transcript", "")
    summary = result.get("summary", "")
    action_items = result.get("action_items", "")
    decisions = result.get("key_decisions", "")
    open_questions = result.get("open_questions", "")

    m1, m2, m3, m4 = st.columns(4, gap="medium")
    metrics = [
        (m1, "TRANSCRIPT", f"{len(transcript.split()):,}", "words captured"),
        (m2, "SUMMARY", "Ready", "key takeaways"),
        (m3, "ACTION ITEMS", "Ready", "tasks to follow up"),
        (m4, "VIDEO CHAT", "Live", "ask about the content"),
    ]
    for col, label, value, caption in metrics:
        with col:
            st.markdown(
                f'<div class="surface"><div class="surface-label">{label}</div><div class="metric">{value}</div><div class="metric-caption">{caption}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)
    tab_summary, tab_actions, tab_decisions, tab_questions, tab_transcript, tab_chat = st.tabs(
        ["✦ Summary", "✓ Action items", "◇ Decisions", "? Open questions", "≡ Transcript", "◉ Ask your video"]
    )

    with tab_summary:
        st.markdown('<div class="section-heading">The big picture</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">A concise overview generated from the content.</div>', unsafe_allow_html=True)
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown(summary or "No summary was generated.")
        st.markdown("</div>", unsafe_allow_html=True)
        st.download_button(
            "Download summary",
            data=f"{result.get('title', 'Video summary')}\n\n{summary}",
            file_name="video_summary.txt",
            mime="text/plain",
        )

    with tab_actions:
        st.markdown('<div class="section-heading">What needs to happen next?</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Tasks, owners, and deadlines identified from the transcript.</div>', unsafe_allow_html=True)
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown(action_items or "No action items found.")
        st.markdown("</div>", unsafe_allow_html=True)
        st.download_button("Download action items", data=action_items, file_name="action_items.txt", mime="text/plain")

    with tab_decisions:
        st.markdown('<div class="section-heading">Decisions made</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">The key outcomes and commitments mentioned in the source.</div>', unsafe_allow_html=True)
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown(decisions or "No key decisions found.")
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_questions:
        st.markdown('<div class="section-heading">Still to be answered</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Open questions and follow-ups extracted from the content.</div>', unsafe_allow_html=True)
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown(open_questions or "No open questions found.")
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_transcript:
        st.markdown('<div class="section-heading">Full transcript</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Searchable, copyable source text used by the AI.</div>', unsafe_allow_html=True)
        search_text = st.text_input("Find in transcript", placeholder="Search a phrase…", key="transcript_search")
        if search_text:
            st.caption(f"Showing transcript text containing “{search_text}” where possible.")
            matching_lines = [line for line in transcript.splitlines() if search_text.lower() in line.lower()]
            display_transcript = "\n".join(matching_lines) if matching_lines else "No matching lines found. Try another phrase."
        else:
            display_transcript = transcript
        st.text_area("Transcript text", value=display_transcript, height=360, label_visibility="collapsed")
        st.download_button("Download transcript", data=transcript, file_name="transcript.txt", mime="text/plain")

    with tab_chat:
        st.markdown('<div class="section-heading">Talk to your video</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Ask specific questions. Answers are grounded in the transcript knowledge base.</div>', unsafe_allow_html=True)
        for item in st.session_state.chat_history:
            with st.chat_message(item["role"]):
                st.markdown(item["content"])

        question = st.chat_input("Ask anything about this video…", key="video_chat_input")
        if question:
            st.session_state.chat_history.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                with st.spinner("Searching the transcript…"):
                    try:
                        answer = ask_question(result["rag_chain"], question)
                        st.markdown(answer)
                        st.session_state.chat_history.append({"role": "assistant", "content": answer})
                    except Exception as exc:
                        st.error(f"Could not answer that question: {exc}")

else:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="surface">
            <div class="eyebrow">YOUR WORKSPACE, READY</div>
            <div class="section-heading">One video. A lot less busywork.</div>
            <p class="hero-copy">Start with a YouTube link or upload a file. Your transcript, summary, follow-ups, and grounded Q&A will appear here after processing.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br><hr>", unsafe_allow_html=True)
st.markdown(
    '<div style="display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;color:#77839b;font-size:.78rem"><span>✦ VYBE STUDIO · AI VIDEO ASSISTANT</span><span>Built for learning, meetings, and ideas worth keeping.</span></div>',
    unsafe_allow_html=True,
)
