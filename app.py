"""
AI Personal Tutor - Streamlit Frontend (redesigned)
Run with: streamlit run app.py
"""

import streamlit as st
from tutor_backend import PersonalTutor

st.set_page_config(page_title="AI Personal Tutor", page_icon="📚", layout="wide")

# ------------------------------------------------------------------ #
# Fancy styling
# ------------------------------------------------------------------ #
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Overall page background */
    .stApp {
        background: radial-gradient(circle at 20% -10%, #241b3a 0%, #0f0c1a 45%, #0a0812 100%);
    }

    /* Hide default Streamlit chrome for a cleaner look */
    #MainMenu, footer {visibility: hidden;}

    /* Hero header */
    .hero-title {
        font-family: 'Poppins', sans-serif;
        font-weight: 700;
        font-size: 3rem;
        text-align: center;
        background: linear-gradient(90deg, #a78bfa, #f472b6 60%, #fbbf24);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .hero-subtitle {
        text-align: center;
        color: #a1a1c2;
        font-size: 1.05rem;
        margin-bottom: 2.2rem;
    }

    /* Glass card */
    .glass-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.09);
        border-radius: 20px;
        padding: 2rem 2rem 1.5rem 2rem;
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
    }

    /* Mode selection cards act like buttons via st.button styling below */
    div[data-testid="stButton"] > button {
        border-radius: 14px;
        border: 1px solid rgba(255,255,255,0.12);
        background: linear-gradient(135deg, rgba(167,139,250,0.18), rgba(244,114,182,0.12));
        color: #f3f0ff;
        font-weight: 600;
        padding: 0.9rem 1rem;
        transition: all 0.2s ease;
        width: 100%;
    }
    div[data-testid="stButton"] > button:hover {
        border-color: #a78bfa;
        background: linear-gradient(135deg, rgba(167,139,250,0.35), rgba(244,114,182,0.25));
        transform: translateY(-2px);
        color: white;
    }

    /* File uploader box */
    [data-testid="stFileUploaderDropzone"] {
        border-radius: 16px;
        border: 1.5px dashed rgba(167,139,250,0.5);
        background: rgba(167,139,250,0.05);
    }

    /* Pills for progress metrics */
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 0.6rem 0.8rem;
    }

    .badge {
        display: inline-block;
        padding: 0.25rem 0.8rem;
        border-radius: 999px;
        background: rgba(167,139,250,0.15);
        color: #c4b5fd;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }

    hr {
        border-color: rgba(255,255,255,0.08);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ #
# Session state setup
# ------------------------------------------------------------------ #
if "tutor" not in st.session_state:
    st.session_state.tutor = None
if "doc_loaded" not in st.session_state:
    st.session_state.doc_loaded = False
if "doc_name" not in st.session_state:
    st.session_state.doc_name = None
if "mode" not in st.session_state:
    st.session_state.mode = None  # "explain" or "quiz"
if "current_explanation" not in st.session_state:
    st.session_state.current_explanation = None
if "answers_submitted" not in st.session_state:
    st.session_state.answers_submitted = {}
if "show_settings" not in st.session_state:
    st.session_state.show_settings = False

# ------------------------------------------------------------------ #
# Settings (collapsed, out of the way, but still front-and-center accessible)
# ------------------------------------------------------------------ #
top_l, top_r = st.columns([6, 1])
with top_r:
    if st.button("⚙️ Settings", use_container_width=True):
        st.session_state.show_settings = not st.session_state.show_settings

if st.session_state.show_settings or st.session_state.tutor is None:
    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.caption("Uses [Groq](https://console.groq.com/keys) — free, cloud-based, no local install needed.")
        c1, c2 = st.columns(2)
        with c1:
            model = st.selectbox(
                "Groq model",
                ["llama-3.1-8b-instant", "llama-3.3-70b-versatile", "gemma2-9b-it"],
                index=0,
            )
        with c2:
            base_url = st.text_input("Groq API Key", value="", type="password")
        st.markdown("</div>", unsafe_allow_html=True)
else:
    model = st.session_state.get("_model", "llama-3.1-8b-instant")
    base_url = st.session_state.get("_base_url", "")

st.session_state["_model"] = model if "model" in dir() else st.session_state.get("_model", "llama3.1")
st.session_state["_base_url"] = base_url if "base_url" in dir() else st.session_state.get("_base_url", "http://localhost:11434")

if st.session_state.tutor is None:
    if not base_url:
        st.warning("Paste your free Groq API key above (get one at console.groq.com/keys) to continue.")
        st.stop()
    try:
        st.session_state.tutor = PersonalTutor(model=model, api_key=base_url)
    except Exception as e:
        st.error(f"Couldn't connect to Groq: {e}")
        st.stop()

tutor: PersonalTutor = st.session_state.tutor

# ------------------------------------------------------------------ #
# Hero header
# ------------------------------------------------------------------ #
st.markdown('<div class="hero-title">📚 AI Personal Tutor</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-subtitle">Upload your book or lecture notes, then get an explanation or a quiz — instantly.</div>',
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ #
# Step 1: Centered upload box (front and center, not sidebar)
# ------------------------------------------------------------------ #
if not st.session_state.doc_loaded:
    left, mid, right = st.columns([1, 2, 1])
    with mid:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<span class="badge">STEP 1 · UPLOAD</span>', unsafe_allow_html=True)
        st.markdown("#### Drop in your material")
        uploaded_file = st.file_uploader(
            "Chapter, book, or lecture notes (PDF or TXT)",
            type=["pdf", "txt"],
            label_visibility="collapsed",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    if uploaded_file:
        with st.spinner("Indexing document..."):
            n_chunks = tutor.load_document(uploaded_file)
        st.session_state.doc_loaded = True
        st.session_state.doc_name = uploaded_file.name
        st.session_state.mode = None
        st.rerun()

    st.stop()

# ------------------------------------------------------------------ #
# Step 2: Mode selection (front and center)
# ------------------------------------------------------------------ #
status_l, status_r = st.columns([5, 1])
with status_l:
    st.success(f"📄 Loaded: **{st.session_state.doc_name}**")
with status_r:
    if st.button("Change file", use_container_width=True):
        st.session_state.doc_loaded = False
        st.session_state.doc_name = None
        st.session_state.mode = None
        st.session_state.current_explanation = None
        st.session_state.answers_submitted = {}
        st.rerun()

if st.session_state.mode is None:
    left, mid, right = st.columns([1, 2, 1])
    with mid:
        st.markdown('<span class="badge">STEP 2 · CHOOSE AN ACTION</span>', unsafe_allow_html=True)
        st.markdown("#### What would you like to do?")
        b1, b2 = st.columns(2)
        with b1:
            if st.button("💡  Explain a Topic", use_container_width=True):
                st.session_state.mode = "explain"
                st.rerun()
        with b2:
            if st.button("📝  Quiz Me", use_container_width=True):
                st.session_state.mode = "quiz"
                st.rerun()

    # Progress snapshot, still visible on the landing step
    if tutor.topics_covered:
        st.divider()
        p1, p2 = st.columns(2)
        p1.metric("Average Quiz Score", f"{tutor.average_score}/10")
        p2.metric("Topics Covered", len(tutor.topics_covered))
    st.stop()

# ------------------------------------------------------------------ #
# Step 3: Topic input (shared by both modes)
# ------------------------------------------------------------------ #
mode_label = "Explain a Topic" if st.session_state.mode == "explain" else "Quiz Me"
back_l, title_l = st.columns([1, 5])
with back_l:
    if st.button("← Back", use_container_width=True):
        st.session_state.mode = None
        st.rerun()
with title_l:
    st.markdown(f"#### {mode_label}")

col1, col2 = st.columns([4, 1])
with col1:
    topic = st.text_input(
        "Topic",
        placeholder="e.g. Newton's Second Law",
        label_visibility="collapsed",
    )
with col2:
    go_clicked = st.button("Go ➜", use_container_width=True)

if go_clicked and topic:
    with st.spinner("Thinking..."):
        try:
            st.session_state.current_explanation = tutor.explain_topic(topic)
            st.session_state.answers_submitted = {}
        except Exception as e:
            st.error(
                f"⚠️ The model failed to respond. Check your Groq API key is valid, or you may have hit the free-tier rate limit — wait a few seconds and retry.\n\nDetails: {e}"
            )

# ------------------------------------------------------------------ #
# Results: explanation + quiz, order/emphasis depends on chosen mode
# ------------------------------------------------------------------ #
explanation = st.session_state.current_explanation
if explanation:
    st.divider()

    def render_explanation():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader(f"💡 {explanation.topic}")
        st.write(explanation.explanation)
        with st.expander("Example", expanded=True):
            st.write(explanation.example)
        st.markdown("</div>", unsafe_allow_html=True)

    def render_quiz():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📝 Quiz")
        for i, q in enumerate(explanation.quiz):
            st.markdown(f"**Q{i + 1}. {q.question}**")

            answer_key = f"answer_{i}_{explanation.topic}"
            if q.options:
                student_answer = st.radio(
                    "Choose an answer:", q.options, key=answer_key, index=None, label_visibility="collapsed"
                )
            else:
                student_answer = st.text_area("Your answer:", key=answer_key, label_visibility="collapsed")

            submit_key = f"submit_{i}_{explanation.topic}"
            if st.button(f"Submit Q{i + 1}", key=submit_key):
                if student_answer:
                    with st.spinner("Grading..."):
                        try:
                            result = tutor.evaluate_answer(
                                question=q.question,
                                correct_answer=q.correct_answer,
                                student_answer=student_answer,
                                topic=explanation.topic,
                            )
                            st.session_state.answers_submitted[q.question] = result
                        except Exception as e:
                            st.error(
                                f"⚠️ Grading failed — check your Groq API key or rate limit.\n\nDetails: {e}"
                            )
                else:
                    st.warning("Please provide an answer first.")

            result = st.session_state.answers_submitted.get(q.question)
            if result:
                if result.is_correct:
                    st.success(f"Score: {result.score}/10 — {result.feedback}")
                else:
                    st.error(f"Score: {result.score}/10 — {result.feedback}")
                if result.missing_points:
                    st.write("**Missing points:**")
                    for mp in result.missing_points:
                        st.write(f"- {mp}")
            st.divider()
        st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.mode == "explain":
        render_explanation()
        with st.expander("📝 Also test yourself with a quiz on this topic"):
            render_quiz()
    else:
        with st.expander("💡 Show explanation first"):
            render_explanation()
        render_quiz()

    # Progress snapshot
    st.divider()
    p1, p2 = st.columns(2)
    p1.metric("Average Quiz Score", f"{tutor.average_score}/10")
    p2.metric("Topics Covered", len(tutor.topics_covered))