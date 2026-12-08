# 🩺 MediMate AI — Clinical & Diagnostic Assistant

**MediMate AI** is a hybrid Retrieval-Augmented Generation (RAG) and multimodal clinical assistant built with Python, ChromaDB, LangChain, and Streamlit. It combines local vector search over verified medical Q&A records with LLM reasoning, emergency symptom triage, and vision-based medical image analysis.

---

## ✨ Key Features

- **Hybrid RAG Clinical Q&A:** Searches a persistent local **ChromaDB** vector store (`all-MiniLM-L6-v2` embeddings) for verified medical entries and seamlessly falls back to structured clinical LLM guidance for broader health queries.
- **Emergency Red-Flag Triage:** Automatically screens incoming queries for critical symptoms (e.g., chest pain, severe bleeding, difficulty breathing, stroke indicators) and prioritizes urgent emergency care guidance.
- **Multimodal Medical Image Analyzer:** Accepts uploaded clinical scans, skin condition photos, or lab report images (`JPG`, `JPEG`, `PNG`) and generates structured visual observations, clinical context, and recommended next steps.
- **Multi-Provider LLM Support:** Auto-detects `GOOGLE_API_KEY` (Gemini) or `GROQ_API_KEY` (Llama) from `.env` with zero code changes.
- **Polished Streamlit Interface:** Includes a **Light / Dark Mode** theme toggle, one-click sample symptom prompts, `Enter`-key form submission, session history tracking, and downloadable `.txt` consultation notes.

---

## 📁 Project Structure

```text
Medical-QA-Chatbot/
├── .streamlit/
│   └── config.toml            # Base Streamlit clinical color palette
├── datasets/                  # Local only (gitignored). MedQuAD lives here
│   └── MedQuAD/               # Cloned from https://github.com/abachaa/MedQuAD
├── vector_store/
│   └── chroma_db/             # Persistent ChromaDB HNSW vector index
├── app.py                     # Main Streamlit web UI (Q&A + Image Analyzer)
├── dynamic_chatbot.py         # Hybrid RAG retrieval, triage & LLM synthesis
├── image_analyzer.py          # Multimodal vision analysis for medical images
├── vector_database.py         # Generates embeddings & builds ChromaDB collection
├── update_dataset.py          # Cleans & formats medical Q&A records
├── knowledge_updater.py       # Appends new verified entries to ChromaDB
├── check_database.py          # Inspects stored documents & record counts
├── test_vector_database.py    # Tests vector retrieval & L2 distance scores
├── remove_test_document.py    # Removes dummy test records from ChromaDB
├── requirements.txt           # Project Python dependencies
└── .gitignore                 # Excludes .env, venv/, and cache files
```

---

## 🚀 Setup & Installation

### 1. Clone the Repository

```bash
git clone [https://github.com/](https://github.com/)<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Clone the MedQuAD Dataset

The medical Q&A source is [MedQuAD](https://github.com/abachaa/MedQuAD) (CC BY 4.0). It is not stored in this repo. Clone it into the `datasets` folder at the project root:

```bash
git clone https://github.com/abachaa/MedQuAD.git datasets/MedQuAD
```

That creates `datasets/MedQuAD/` next to the app. A zip download at `datasets/MedQuAD-master/` is used as well. `datasets/` is gitignored, so this copy stays on your machine. The first question builds `vector_store/` from that folder. You can also build it with `python knowledge_base.py`.

If you use MedQuAD, cite: Asma Ben Abacha and Dina Demner-Fushman, “A Question-Entailment Approach to Question Answering,” *BMC Bioinformatics*, 2019.

### 3. Create and Activate a Virtual Environment

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root and add **either** a Gemini or Groq API key:

```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
# OR
GROQ_API_KEY=your_groq_api_key_here
```

### 6. Run the Application

```bash
streamlit run app.py
```

Open **`http://localhost:8501`** in your browser.

---

## 🗄️ Vector Database Utilities

- **Build the knowledge index** from `datasets/` (also runs automatically the first time you ask a question): `python knowledge_base.py`
- **Inspect stored records:** `python check_database.py`
- **Rebuild vector embeddings:** `python vector_database.py`
- **Test retrieval distances:** `python test_vector_database.py`

---

## ⚠️ Medical Disclaimer

MediMate AI is developed for educational and informational purposes only. It does not provide medical diagnoses and is not a substitute for professional medical advice, diagnosis, or treatment from a licensed healthcare provider.
