# Carebot

## Group Members

- Khwaja Usman Rizwan - 23-CS-06
- Syed Anas Raza - 23-CS-22
- Nasir Mehmood - 23-CS-32

**Carebot** is a health question-and-answer assistant built with Python, ChromaDB, LangChain, and Streamlit. It searches a local medical knowledge index, uses that context in the reply, and keeps earlier messages in the conversation so follow-up questions stay on topic.

---

## ✨ Key Features

- **Grounded answers:** Searches a local **ChromaDB** index (`all-MiniLM-L6-v2` embeddings) built from MedQuAD, then answers from those records. If nothing is close enough, it falls back to general health guidance.
- **Conversation context:** Later questions can refer to what was already said in the same chat.
- **Emergency red-flag check:** Screens for critical symptoms (such as chest pain, severe bleeding, trouble breathing, or stroke signs) and tells the user to get emergency care.
- **Saved chats:** A left sidebar stores each conversation locally and reopens it when selected.
- **Multi-provider LLM support:** Uses `GOOGLE_API_KEY` (Gemini) from `.env`.

---

## 📁 Project Structure

```text
carebot-medical-assistance/
├── .streamlit/
│   └── config.toml            # Carebot Streamlit theme
├── datasets/                  # Local only (gitignored). MedQuAD lives here
│   └── MedQuAD/               # Cloned from https://github.com/abachaa/MedQuAD
├── vector_store/              # Local ChromaDB index (gitignored)
│   └── chroma_db/
├── app.py                     # Carebot Streamlit UI
├── dynamic_chatbot.py         # Retrieval, triage, and reply
├── image_analyzer.py          # Unused by the current Carebot screen
├── knowledge_base.py          # Builds the ChromaDB index from datasets/
├── vector_database.py         # Embedding helpers for the collection
├── knowledge_updater.py       # Appends rows from datasets/new_questions.csv
├── update_dataset.py          # Merges medical Q&A CSV files
├── check_database.py          # Prints stored documents and the record count
├── test_vector_database.py    # Checks retrieval distances
├── remove_test_document.py    # Removes a dummy record from ChromaDB
├── requirements.txt           # Python dependencies
└── .gitignore                 # Excludes .env, venv/, datasets/, and vector_store/
```

---

## 🚀 Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Clone the MedQuAD Dataset

The medical Q&A source is [MedQuAD](https://github.com/abachaa/MedQuAD) (CC BY 4.0). It is not stored in this repo. Clone it into the `datasets` folder at the project root:

```bash
git clone https://github.com/abachaa/MedQuAD.git datasets/MedQuAD
```

That creates `datasets/MedQuAD/` next to the app. A zip download at `datasets/MedQuAD-master/` is used as well. The first question builds `vector_store/` from that folder. You can also build it with `python knowledge_base.py`.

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

Create a `.env` file in the project root and add **either** a Gemini API key:

```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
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

Carebot is developed for educational and informational purposes only. It does not provide medical diagnoses and is not a substitute for professional medical advice, diagnosis, or treatment from a licensed healthcare provider.
