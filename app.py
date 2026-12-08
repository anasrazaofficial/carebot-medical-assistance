import datetime
import html
import json
import uuid
from pathlib import Path

import streamlit as st

from dynamic_chatbot import get_dynamic_answer, index_is_ready


CHAT_STORE = Path("chat_history.json")


def load_saved_chats():
    if not CHAT_STORE.is_file():
        return []
    try:
        saved = json.loads(CHAT_STORE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    return [chat for chat in saved if chat.get("messages")]


def persist_chats(chats):
    saved = [chat for chat in chats if chat.get("messages")]
    CHAT_STORE.write_text(
        json.dumps(saved, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def blank_chat():
    return {
        "id": uuid.uuid4().hex,
        "title": "New chat",
        "messages": [],
    }


def active_chat():
    for chat in st.session_state.chats:
        if chat["id"] == st.session_state.active_chat_id:
            return chat
    chat = blank_chat()
    st.session_state.chats.insert(0, chat)
    st.session_state.active_chat_id = chat["id"]
    return chat


def start_new_chat():
    current = active_chat()
    if not current["messages"]:
        return
    chat = blank_chat()
    st.session_state.chats.insert(0, chat)
    st.session_state.active_chat_id = chat["id"]


st.set_page_config(
    page_title="Carebot",
    page_icon="✦",
    layout="centered",
    initial_sidebar_state="expanded",
)

if "chats" not in st.session_state:
    st.session_state.chats = load_saved_chats()
if "active_chat_id" not in st.session_state:
    draft = blank_chat()
    st.session_state.chats.insert(0, draft)
    st.session_state.active_chat_id = draft["id"]

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,560;9..144,650&family=Figtree:wght@400;500;600&display=swap');

    #MainMenu, footer { display: none !important; }
    [data-testid="stHeader"] { background: transparent !important; }
    .stApp {
        background:
            radial-gradient(900px 420px at 70% -10%, #F7E7D4 0%, rgba(247, 231, 212, 0) 70%),
            #F3EDE3;
        color: #241C15;
        font-family: "Figtree", sans-serif;
    }
    [data-testid="stSidebar"] {
        background: #E9DFD2 !important;
        border-right: 1px solid #E0D2C3;
    }
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        color: #241C15;
        font-family: "Figtree", sans-serif;
    }
    [data-testid="stSidebar"] h2 {
        font-family: "Fraunces", serif !important;
        font-weight: 650;
        letter-spacing: -0.03em;
        margin-bottom: 0.2rem;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"],
    [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
        width: 100%;
        border: none;
        border-radius: 8px;
        justify-content: flex-start !important;
        text-align: left !important;
        font-weight: 500;
        padding: 0.5rem 0.7rem;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] > div,
    [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] > div,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        width: 100% !important;
        justify-content: flex-start !important;
        text-align: left !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        width: 100% !important;
        text-align: left !important;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {
        background: transparent;
        color: #241C15;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover {
        background: rgba(140, 58, 47, 0.08);
        color: #241C15;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
        background: #8C3A2F !important;
        color: #FFFBF6 !important;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] p {
        color: #FFFBF6 !important;
    }
    .stApp h1 {
        font-family: "Fraunces", serif !important;
        font-size: 2.6rem !important;
        font-weight: 650 !important;
        letter-spacing: -0.04em !important;
        line-height: 1 !important;
        margin: 0 0 0.35rem 0 !important;
        color: #241C15;
    }
    .lede {
        margin: 0 0 1.2rem 0;
        color: #6F645A !important;
        font-size: 1.05rem !important;
    }
    [data-testid="stForm"] {
        border: none;
        background: transparent;
        padding: 0;
    }
    .block-container {
        max-width: 740px;
        padding-top: 2.2rem;
        padding-bottom: 3rem;
    }
    .ask {
        text-align: right;
        margin: 1.35rem 0 0.35rem;
    }
    .ask p {
        display: inline-block;
        max-width: 85%;
        margin: 0;
        padding: 0.65rem 0.95rem;
        background: #E7D3C3;
        color: #241C15 !important;
        border-radius: 1rem 1rem 0.25rem 1rem;
        font-weight: 500;
        text-align: left;
    }
    .ask span {
        display: block;
        margin-top: 0.3rem;
        color: #8A7B6E;
        font-size: 0.75rem;
    }
    div.stFormSubmitButton > button {
        background: #8C3A2F;
        color: #FFFBF6;
        border: none;
        border-radius: 999px;
        font-weight: 600;
        padding: 0.45rem 1.2rem;
    }
    div.stFormSubmitButton > button:hover {
        background: #732F26;
        color: #FFFBF6;
    }
    .stTextInput input {
        background: #FFFBF6;
        color: #241C15;
        border: 1px solid #E0D2C3;
        border-radius: 999px;
        padding: 0.7rem 1rem;
    }
    .stTextInput input:focus {
        border-color: #8C3A2F;
        box-shadow: none;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

chat = active_chat()

with st.sidebar:
    st.markdown("## Carebot")
    if st.button("New chat", use_container_width=True):
        start_new_chat()
        st.rerun()

    saved = [item for item in st.session_state.chats if item["messages"]]
    if saved:
        st.caption("Saved chats")
        for item in saved:
            title = item["title"]
            if len(title) > 42:
                title = title[:39].rstrip() + "..."
            selected = item["id"] == chat["id"]
            if st.button(
                title,
                key=f"open_{item['id']}",
                use_container_width=True,
                type="primary" if selected else "secondary",
            ):
                st.session_state.active_chat_id = item["id"]
                st.rerun()

st.markdown("# Carebot")
st.markdown(
    '<p class="lede">Ask about symptoms, medicines, and everyday health.</p>',
    unsafe_allow_html=True,
)

for item in chat["messages"]:
    st.markdown(
        f"""
        <div class="ask">
            <p>{html.escape(item["q"])}</p>
            <span>{html.escape(item["time"])}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(item["a"])

with st.form("carebot_question"):
    user_question = st.text_input(
        "Your question",
        placeholder="For example, what usually causes a sore throat?",
        key=f"question_{chat['id']}_{len(chat['messages'])}",
    )
    submitted = st.form_submit_button("Send")

if submitted and user_question.strip():
    question = user_question.strip()
    spinner_message = (
        "Carebot is reading its notes..."
        if index_is_ready()
        else "Building the medical knowledge index from datasets/. This runs once and can take several minutes..."
    )
    with st.spinner(spinner_message):
        answer = get_dynamic_answer(question, history=chat["messages"])
    if not chat["messages"]:
        chat["title"] = question
    chat["messages"].append(
        {
            "q": question,
            "a": answer,
            "time": datetime.datetime.now().strftime("%I:%M %p"),
        }
    )
    st.session_state.chats = [chat] + [
        item for item in st.session_state.chats if item["id"] != chat["id"]
    ]
    persist_chats(st.session_state.chats)
    st.rerun()
elif submitted:
    st.warning("Write a question first.")
