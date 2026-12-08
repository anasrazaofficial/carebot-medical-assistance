from knowledge_base import ensure_knowledge_base

collection = ensure_knowledge_base()

results = collection.get(
    include=["documents", "metadatas"]
)

print("Total documents:", collection.count())

print("\nALL DOCUMENTS:\n")

for i, document in enumerate(results["documents"]):

    print("=" * 60)
    print(f"DOCUMENT {i + 1}")
    print(document)