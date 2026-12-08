import datetime
import streamlit as st

from dynamic_chatbot import get_dynamic_answer
from image_analyzer import analyze_image


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="MediMate AI — Clinical Assistant",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# SESSION STATE INITIALIZATION
# =====================================================

if "history" not in st.session_state:
    st.session_state.history = []
if "active_question" not in st.session_state:
    st.session_state.active_question = ""
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True


# =====================================================
# SIDEBAR NAVIGATION & THEME SWITCHER
# =====================================================

with st.sidebar:
    st.markdown("## 🩺 MediMate AI")
    st.caption("Clinical & Diagnostic Assistant")

    # Light / Dark Mode Toggle
    st.session_state.dark_mode = st.toggle(
        "🌙 Dark Mode",
        value=st.session_state.dark_mode
    )

    st.markdown("---")

    assistant_mode = st.radio(
        "WORKSPACE MODULE",
        [
            "🩺 Clinical Q&A Assistant",
            "🖼️ Medical Image Analyzer"
        ]
    )

    st.markdown("---")
    st.markdown("### 📋 Session Summary")
    st.caption(f"Questions answered: **{len(st.session_state.history)}**")

    if st.session_state.history:
        transcript = ("\n\n" + ("=" * 50) + "\n\n").join(
            [
                f"Q: {item['q']}\nTime: {item['time']}\n\n{item['a']}"
                for item in st.session_state.history
            ]
        )
        st.download_button(
            label="📥 Export Consultation Notes",
            data=transcript,
            file_name="medimate_session_notes.txt",
            mime="text/plain",
            use_container_width=True
        )
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.session_state.active_question = ""
            st.rerun()

    st.markdown("---")
    st.warning(
        "⚠️ **Medical Disclaimer:** MediMate provides educational guidance only and "
        "is not a substitute for professional medical diagnosis or treatment."
    )


# =====================================================
# DYNAMIC LIGHT / DARK THEME CSS
# =====================================================

if st.session_state.dark_mode:
    theme = {
        "bg": "#0B1120",
        "sidebar_bg": "#111827",
        "card_bg": "#131C31",
        "hero_bg": "linear-gradient(135deg, #0F292E 0%, #131C31 60%, #162238 100%)",
        "text": "#F1F5F9",
        "subtext": "#94A3B8",
        "border": "rgba(148, 163, 184, 0.22)",
        "accent": "#14B8A6",
        "badge_bg": "rgba(20, 184, 166, 0.16)",
        "badge_text": "#2DD4BF",
        "input_bg": "#1E293B",
        "btn_bg": "#1E293B",
        "btn_text": "#F1F5F9",
    }
else:
    theme = {
        "bg": "#F8FAFC",
        "sidebar_bg": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "hero_bg": "linear-gradient(135deg, #E6FFFA 0%, #F0FDFA 60%, #EFF6FF 100%)",
        "text": "#0F172A",
        "subtext": "#475569",
        "border": "#CBD5E1",
        "accent": "#0D9488",
        "badge_bg": "rgba(13, 148, 136, 0.12)",
        "badge_text": "#0F766E",
        "input_bg": "#FFFFFF",
        "btn_bg": "#FFFFFF",
        "btn_text": "#0F172A",
    }

st.markdown(
    f"""
    <style>
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    [data-testid="stHeader"] {{background: transparent !important;}}

    /* Main App & Sidebar Surfaces */
    .stApp {{
        background-color: {theme["bg"]};
        color: {theme["text"]};
    }}
    [data-testid="stSidebar"] {{
        background-color: {theme["sidebar_bg"]};
        border-right: 1px solid {theme["border"]};
    }}

    /* Typography */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp p, .stApp li, .stApp label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {{
        color: {theme["text"]} !important;
    }}
    .stApp .stCaption, [data-testid="stSidebar"] .stCaption {{
        color: {theme["subtext"]} !important;
    }}

    /* Hero Banner */
    .hero-card {{
        background: {theme["hero_bg"]};
        border: 1px solid {theme["accent"]};
        border-radius: 16px;
        padding: 22px 26px;
        margin-bottom: 20px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
    }}
    .hero-badge {{
        display: inline-block;
        background: {theme["badge_bg"]};
        color: {theme["badge_text"]};
        border: 1px solid {theme["accent"]};
        border-radius: 999px;
        padding: 4px 12px;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.4px;
        margin-bottom: 8px;
    }}
    .hero-title {{
        font-size: 28px;
        font-weight: 700;
        color: {theme["text"]} !important;
        margin: 0 0 6px 0;
    }}
    .hero-subtitle {{
        font-size: 15px;
        color: {theme["subtext"]} !important;
        margin: 0;
    }}

    /* Styled Clinical Answer Container */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {theme["card_bg"]} !important;
        border: 1px solid {theme["border"]} !important;
        border-left: 4px solid {theme["accent"]} !important;
        border-radius: 12px !important;
        padding: 12px 16px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.06);
    }}

    /* Inputs & Buttons */
    .stTextInput input {{
        background-color: {theme["input_bg"]} !important;
        color: {theme["text"]} !important;
        border: 1px solid {theme["border"]} !important;
        border-radius: 10px !important;
    }}
    div.stButton > button {{
        background-color: {theme["btn_bg"]} !important;
        color: {theme["btn_text"]} !important;
        border: 1px solid {theme["border"]} !important;
        border-radius: 10px !important;
        font-weight: 600;
    }}
    div.stFormSubmitButton > button {{
        background-color: {theme["accent"]} !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# HERO BANNER
# =====================================================

st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">HYBRID VECTOR RAG + MULTIMODAL AI</div>
        <h1 class="hero-title">🩺 MediMate AI Assistant</h1>
        <p class="hero-subtitle">
            Evidence-grounded symptom guidance and diagnostic medical image review.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 1. CLINICAL Q&A ASSISTANT
# =====================================================

if assistant_mode == "🩺 Clinical Q&A Assistant":

    st.markdown("#### Quick Sample Prompts")
    c1, c2, c3 = st.columns(3)
    if c1.button("🤒 Medications for common flu", use_container_width=True):
        st.session_state.active_question = "What drugs can I take for common flu?"
    if c2.button("🩸 Early signs of diabetes", use_container_width=True):
        st.session_state.active_question = "What is diabetes and what are its common symptoms?"
    if c3.button("🫁 Managing asthma triggers", use_container_width=True):
        st.session_state.active_question = "What is asthma and how can breathing difficulties be managed?"

    with st.form(key="medical_qa_form"):
        user_question = st.text_input(
            "Ask a health or medication question (press Enter to submit):",
            value=st.session_state.active_question,
            placeholder="e.g., What are safe over-the-counter options for seasonal allergies?"
        )
        submit_medical = st.form_submit_button("🔍 Ask MediMate")

    query_to_run = None
    if submit_medical:
        query_to_run = user_question.strip()
        st.session_state.active_question = query_to_run
    elif st.session_state.active_question and (
        not st.session_state.history
        or st.session_state.history[-1]["q"] != st.session_state.active_question
    ):
        query_to_run = st.session_state.active_question

    if query_to_run:
        with st.spinner("MediMate is reviewing medical context..."):
            answer = get_dynamic_answer(query_to_run)

        if not st.session_state.history or st.session_state.history[-1]["q"] != query_to_run:
            st.session_state.history.append(
                {
                    "q": query_to_run,
                    "a": answer,
                    "time": datetime.datetime.now().strftime("%I:%M %p")
                }
            )

        st.markdown("### 💡 Clinical Guidance")
        with st.container(border=True):
            st.markdown(answer)

    elif submit_medical:
        st.warning("Please enter a medical question before submitting.")


# =====================================================
# 2. MULTIMODAL MEDICAL IMAGE ANALYZER
# =====================================================

elif assistant_mode == "🖼️ Medical Image Analyzer":

    st.markdown("### 🖼️ Diagnostic Image Review")
    st.caption("Upload a clinical scan, rash photo, or lab report image and ask a question about it.")

    col_upload, col_result = st.columns([1, 1.3])

    with col_upload:
        uploaded_image = st.file_uploader(
            "Select an image (JPG, JPEG, PNG):",
            type=["jpg", "jpeg", "png"]
        )
        if uploaded_image is not None:
            st.image(
                uploaded_image,
                caption="Uploaded Clinical Image",
                use_container_width=True
            )
            image_question = st.text_input(
                "What would you like to know about this image?",
                value="Describe the key visual findings in this medical image and explain what they may indicate."
            )
            analyze_clicked = st.button("🧠 Analyze Image", use_container_width=True)
        else:
            analyze_clicked = False

    with col_result:
        if uploaded_image is not None and analyze_clicked:
            if image_question.strip():
                try:
                    with st.spinner("Analyzing visual features..."):
                        result = analyze_image(uploaded_image, image_question)

                    st.markdown("### 🧠 Visual Assessment")
                    with st.container(border=True):
                        st.markdown(result)
                except Exception as error:
                    st.error(f"Image analysis failed: {error}")
            else:
                st.warning("Please enter a question about the uploaded image.")
        elif uploaded_image is None:
            st.info("Upload an image on the left to begin multimodal analysis.")