import base64
import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

load_dotenv()

BOT_NAME = "MediMate"


def load_vision_llm():
    """Loads a multimodal vision model using whichever API key is set in .env."""
    if os.getenv("GOOGLE_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            temperature=0.3
        )
    elif os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq
        return ChatGroq(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            temperature=0.3,
            max_tokens=600
        )
    else:
        raise ValueError(
            "Missing API key: Add GOOGLE_API_KEY or GROQ_API_KEY to your .env file."
        )


def extract_text(response) -> str:
    """Normalizes string or block-list responses into clean Markdown."""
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


def analyze_image(image_file, question: str) -> str:
    """Encodes an uploaded Streamlit image and analyzes it with a multimodal LLM."""
    llm = load_vision_llm()

    # Reset stream pointer so repeated questions on the same upload work reliably
    image_file.seek(0)
    image_bytes = image_file.read()
    mime_type = getattr(image_file, "type", "image/jpeg") or "image/jpeg"
    base64_image = base64.b64encode(image_bytes).decode("utf-8")

    clinical_prompt = (
        f"You are {BOT_NAME}, a careful, empathetic clinical AI assistant reviewing an uploaded "
        "medical image or lab report for educational purposes.\n\n"
        "Structure your response clearly with these sections:\n"
        "1. **Key Visual Observations:** Describe what is visibly present in the image objectively.\n"
        "2. **Possible Clinical Context:** Explain what these findings or values generally indicate in plain language.\n"
        "3. **Recommended Next Steps:** Note what a doctor or specialist would typically evaluate next.\n\n"
        "Safety rule: Do not provide a definitive medical diagnosis. Remind the user to have a "
        "qualified physician or specialist review the original image or report.\n\n"
        f"User Question: {question}"
    )

    message = HumanMessage(
        content=[
            {"type": "text", "text": clinical_prompt},
            {
                "type": "image_url",
                "image_url": {"url": f"data:{mime_type};base64,{base64_image}"}
            }
        ]
    )

    response = llm.invoke([message])
    return extract_text(response).strip()