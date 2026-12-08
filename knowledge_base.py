import csv
import hashlib
from pathlib import Path

import chromadb


DATABASE_PATH = "vector_store/chroma_db"
COLLECTION_NAME = "medical_knowledge"
READY_FILE = Path("vector_store/.index_ready")
CSV_FILE = Path("datasets/new_questions.csv")
MEDQUAD_CANDIDATES = (
    Path("datasets/MedQuAD"),
    Path("datasets/MedQuAD-master"),
)
BATCH_SIZE = 128
MAX_ANSWER_CHARS = 2000

client = chromadb.PersistentClient(path=DATABASE_PATH)


def get_collection():
    """Open the medical collection, creating it when this is a fresh database."""
    return client.get_or_create_collection(name=COLLECTION_NAME)


def _medquad_root():
    for candidate in MEDQUAD_CANDIDATES:
        if candidate.is_dir():
            return candidate
    return None


def _source_signature():
    parts = []
    root = _medquad_root()
    if root is not None:
        parts.append(f"medquad:{root.as_posix()}:{root.stat().st_mtime_ns}")
    if CSV_FILE.is_file():
        parts.append(f"csv:{CSV_FILE.stat().st_mtime_ns}")
    return "|".join(parts)


def index_is_ready(collection=None):
    """True when there is nothing to build, or the current sources are already indexed."""
    signature = _source_signature()
    if not signature:
        return True
    if not READY_FILE.is_file() or READY_FILE.read_text(encoding="utf-8").strip() != signature:
        return False
    if collection is None:
        collection = get_collection()
    return collection.count() > 0


def _question_id(question):
    return hashlib.md5(question.strip().lower().encode("utf-8")).hexdigest()


def _records_from_xml(path):
    import xml.etree.ElementTree as ET

    try:
        document = ET.parse(path).getroot()
    except ET.ParseError:
        return

    source = document.attrib.get("source", "MedQuAD")
    url = document.attrib.get("url", "")
    focus = (document.findtext("Focus") or "").strip()

    for pair in document.findall("./QAPairs/QAPair"):
        question_node = pair.find("Question")
        question = (question_node.text or "").strip() if question_node is not None else ""
        answer = (pair.findtext("Answer") or "").strip()
        if not question or not answer:
            continue

        question_id = ""
        if question_node is not None:
            question_id = (question_node.attrib.get("qid") or "").strip()
        if not question_id:
            question_id = _question_id(question)

        if len(answer) > MAX_ANSWER_CHARS:
            answer = answer[:MAX_ANSWER_CHARS].rstrip() + "..."

        yield {
            "id": question_id,
            "text": f"Question: {question}\nAnswer: {answer}",
            "metadata": {
                "source": source,
                "url": url,
                "focus": focus[:200],
                "type": "medquad",
            },
        }


def _records_from_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.reader(handle):
            if len(row) < 2:
                continue
            question = row[0].strip()
            answer = row[1].strip()
            if not question or not answer:
                continue
            yield {
                "id": _question_id(question),
                "text": f"Question: {question}\nAnswer: {answer}",
                "metadata": {
                    "source": path.name,
                    "url": "",
                    "focus": "",
                    "type": "csv",
                },
            }


def _iter_records():
    root = _medquad_root()
    if root is not None:
        for path in sorted(root.rglob("*.xml")):
            yield from _records_from_xml(path)
    if CSV_FILE.is_file():
        yield from _records_from_csv(CSV_FILE)


def ensure_knowledge_base(collection=None):
    """
    Create medical_knowledge and fill it from MedQuAD when the index is missing.
    A finished build is recorded in vector_store/.index_ready so later startups skip it.
    """
    if collection is None:
        collection = get_collection()
    if index_is_ready(collection):
        return collection

    signature = _source_signature()
    if not signature:
        print(
            "No MedQuAD folder or datasets/new_questions.csv found. "
            "The knowledge index is empty.",
            flush=True,
        )
        return collection

    root = _medquad_root()
    print(
        "Building the medical knowledge index from "
        f"{root if root is not None else CSV_FILE}. This runs once.",
        flush=True,
    )
    ids = []
    documents = []
    metadatas = []
    seen = set()
    total = 0

    def flush():
        nonlocal total
        if not ids:
            return
        collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
        total += len(ids)
        print(f"Indexed {total} documents...", flush=True)
        ids.clear()
        documents.clear()
        metadatas.clear()

    for record in _iter_records():
        if record["id"] in seen:
            continue
        seen.add(record["id"])
        ids.append(record["id"])
        documents.append(record["text"])
        metadatas.append(record["metadata"])
        if len(ids) >= BATCH_SIZE:
            flush()

    flush()

    if total == 0 and collection.count() == 0:
        print("No answered medical Q&A pairs were found to index.", flush=True)
        return collection

    READY_FILE.parent.mkdir(parents=True, exist_ok=True)
    READY_FILE.write_text(signature, encoding="utf-8")
    print(f"Knowledge index ready. Documents stored: {collection.count()}", flush=True)
    return collection


if __name__ == "__main__":
    ensure_knowledge_base()
