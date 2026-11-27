"""Create a local ChromaDB collection from sample_document.txt."""
import os
from pathlib import Path
import chromadb
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / '.env')
MODEL = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
COLLECTION = os.getenv('CHROMA_COLLECTION', 'week2_documents')


def split_text(text, chunk_size=650, overlap=100):
    if chunk_size <= overlap:
        raise ValueError('chunk_size must be greater than overlap')
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap
    return chunks


def main():
    source = ROOT / 'sample_document.txt'
    text = source.read_text(encoding='utf-8').strip()
    if not text:
        raise ValueError('sample_document.txt is empty')
    chunks = split_text(text)
    embedder = SentenceTransformer(MODEL)
    vectors = embedder.encode(chunks).tolist()
    db = chromadb.PersistentClient(path=str(ROOT / 'chroma_db'))
    collection = db.get_or_create_collection(COLLECTION)
    # Idempotent updates for the included sample document.
    collection.upsert(ids=[f'sample_{i}' for i in range(len(chunks))],
                      documents=chunks, embeddings=vectors,
                      metadatas=[{'source': source.name, 'chunk_index': i} for i in range(len(chunks))])
    print(f'Ingested {len(chunks)} chunks into {COLLECTION}.')
    print('Note: use the same embedding model in ingest.py and rag_pipeline.py.')


if __name__ == '__main__':
    main()
