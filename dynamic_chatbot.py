import os
from dotenv import load_dotenv

from knowledge_base import ensure_knowledge_base, get_collection, index_is_ready

load_dotenv()

# =====================================================
# CONFIGURATION & PERSONA
# =====================================================

BOT_NAME = "Carebot"
MAX_DISTANCE = 1.2


# =====================================================
# INITIALIZE LLM (AUTO-DETECTS GROQ OR GEMINI FROM .ENV)
# =====================================================

def load_llm():
    if os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq
        return ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            max_tokens=500
        )
    elif os.getenv("GOOGLE_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            temperature=0.3
        )
    else:
        raise ValueError(
            "Missing API key: Add GROQ_API_KEY or GOOGLE_API_KEY to your .env file."
        )


llm = load_llm()


# =====================================================
# CONNECT TO VECTOR DATABASE
# =====================================================

collection = get_collection()


# =====================================================
# EMERGENCY TRIAGE & HYBRID RAG ANSWER
# =====================================================

EMERGENCY_KEYWORDS = [
    "chest pain", "can't breathe", "cannot breathe", "difficulty breathing",
    "severe bleeding", "stroke", "unconscious", "heart attack", "suicidal"
]


def _conversation_note(history) -> str:
    """Earlier turns, so a follow-up can refer to what was just said."""
    if not history:
        return ""

    lines = []
    for item in history[-6:]:
        answer = " ".join(item["a"].split())
        if len(answer) > 500:
            answer = answer[:500].rstrip() + "..."
        lines.append(f"User: {item['q']}\nCarebot: {answer}")

    return (
        "Conversation so far. The new question may refer to it. "
        "Answer the new question, and use earlier turns when they matter.\n\n"
        + "\n\n".join(lines)
        + "\n\n"
    )


def get_dynamic_answer(user_question: str, history=None) -> str:
    cleaned_q = user_question.strip().lower()
    conversation = _conversation_note(history)

    # 1. Handle greetings naturally
    if cleaned_q in ["hi", "hello", "hey", "who are you", "what is your name"]:
        return (
            f"Hello, I'm **{BOT_NAME}**. "
            "Ask me about symptoms, medicines, or everyday health."
        )

    # 2. Clinical red-flag safety check
    if any(keyword in cleaned_q for keyword in EMERGENCY_KEYWORDS):
        return (
            "⚠️ **URGENT MEDICAL ALERT:** The symptoms you described may require immediate "
            "emergency care. Please call your local emergency number or visit the nearest "
            "hospital emergency department right away."
        )
    

    # 3. Search ChromaDB for relevant verified entries
    ensure_knowledge_base(collection)
    stored_documents = collection.count()
    if stored_documents == 0:
        documents = []
        distances = []
    else:
        results = collection.query(
            query_texts=[user_question],
            n_results=min(3, stored_documents)
        )
        documents = results.get("documents", [[]])[0]
        distances = results.get("distances", [[]])[0]

    # Filter out header artifacts and keep relevant matches
    relevant_docs = [
        doc for doc, dist in zip(documents, distances)
        if dist <= MAX_DISTANCE and not doc.startswith("Question: Question")
    ]

    # 4. Build prompt (Grounded RAG if DB matched; Clinical LLM fallback otherwise)
    if relevant_docs:
        context = "\n\n".join(relevant_docs)
        prompt = (
            f"You are {BOT_NAME}, a calm, empathetic, and clear clinical health assistant. "
            "Answer the user's question using the verified medical context below, expanding "
            "clearly so the explanation is practical and easy to understand.\n\n"
            "Formatting rules:\n"
            "- Use short bullet points (Overview, Common Options/Causes, When to See a Doctor).\n"
            "- End with one brief follow-up question to clarify their symptoms.\n"
            "- Include a short reminder to consult a doctor or pharmacist before taking medication.\n\n"
            f"Verified Medical Context:\n{context}\n\n"
            f"{conversation}"
            f"User Question: {user_question}"
        )
        source_badge = "📚 *Source: Verified Vector Knowledge Base + Clinical AI*"
    else:
        prompt = (
            f"You are {BOT_NAME}, a calm, empathetic, and clear clinical health assistant. "
            "The local database did not contain a direct entry for this query, so provide safe, "
            "accurate general medical guidance.\n\n"
            "Formatting rules:\n"
            "- Use short bullet points (Overview, Common Over-the-Counter / Care Options, When to See a Doctor).\n"
            "- Keep drug guidance general (e.g., acetaminophen/paracetamol, ibuprofen, antihistamines) "
            "without prescribing personal dosages.\n"
            "- End with one brief follow-up question to clarify their symptoms.\n"
            "- Include a short reminder to consult a licensed doctor or pharmacist before starting any medication.\n\n"
            f"{conversation}"
            f"User Question: {user_question}"
        )
        source_badge = "🤖 *Source: Clinical AI General Guidance*"

    response = llm.invoke(prompt)
    clean_answer = extract_text(response).strip()
    return clean_answer

def extract_text(response) -> str:
    content = response.content
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )
    return str(content)

# =====================================================
# DIRECT TERMINAL TEST
# =====================================================

if __name__ == "__main__":
    print("=" * 60)
    print(f"🩺 {BOT_NAME} — Clinical Knowledge Chatbot")
    print("=" * 60)

    while True:
        question = input("\nAsk a medical question (type 'exit' to quit): ")
        if question.lower().strip() == "exit":
            print("\nChatbot stopped.")
            break
        if not question.strip():
            print("\nPlease enter a question.")
            continue

        print("\n💡 Answer:\n")
        print(get_dynamic_answer(question))