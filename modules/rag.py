import os
import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "study_materials"

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text


def chunk_text(text, chunk_size=800, overlap=100):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


def get_collection():
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    return collection


def add_pdf_to_chroma(file_path, subject):
    text = read_pdf(file_path)
    chunks = chunk_text(text)

    collection = get_collection()

    for i, chunk in enumerate(chunks):
        embedding = embedding_model.encode(chunk).tolist()

        collection.add(
            ids=[f"{subject}_{os.path.basename(file_path)}_{i}"],
            embeddings=[embedding],
            documents=[chunk],
            metadatas=[{"subject": subject}]
        )

    return len(chunks)


def retrieve_context(query, subject=None, n_results=4):
    collection = get_collection()
    query_embedding = embedding_model.encode(query).tolist()

    if subject:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where={"subject": subject}
        )
    else:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )

    docs = results["documents"][0]

    if not docs:
        return "No relevant study material found."

    return "\n\n".join(docs)