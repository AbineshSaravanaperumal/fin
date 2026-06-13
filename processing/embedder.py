"""
Day 2 - Embedder
Converts text chunks into vector embeddings and stores them in ChromaDB
with full metadata for precise filtered retrieval.
"""

import json
import logging
from pathlib import Path
from typing import List, Dict
import sys

sys.path.append(str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger(__name__)

INDEX_PATH  = Path("data/filings_index.json")
CHUNKS_DIR  = Path("data/chunks")
CHROMA_PATH = Path("data/chromadb")

COLLECTION_NAME  = "finsight_india"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"   # fast, free, good quality
BATCH_SIZE       = 64                    # chunks per embedding batch


def get_chroma_collection():
    """Initialize ChromaDB client and return (or create) our collection."""
    import chromadb
    from chromadb.utils import embedding_functions

    CHROMA_PATH.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(path=str(CHROMA_PATH))

    embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBED_MODEL_NAME
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"}
    )

    log.info(f"ChromaDB collection '{COLLECTION_NAME}' ready. "
             f"Current count: {collection.count()}")
    return collection


def embed_chunks_batch(collection, chunks: List[Dict]) -> int:
    """Embed a list of chunks and upsert into ChromaDB. Returns count added."""
    if not chunks:
        return 0

    ids       = [c["chunk_id"] for c in chunks]
    documents = [c["text"]     for c in chunks]

    # ChromaDB metadata values must be str, int, float, or bool
    metadatas = []
    for c in chunks:
        metadatas.append({
            "ticker":       str(c["ticker"]),
            "company_name": str(c["company_name"]),
            "sector":       str(c["sector"]),
            "filing_type":  str(c["filing_type"]),
            "date":         str(c["date"]),
            "year":         str(c["year"]),
            "quarter":      str(c["quarter"]),
            "page_number":  int(c["page_number"]),
            "section":      str(c["section"]),
            "citation":     str(c["citation"]),
            "char_count":   int(c["char_count"]),
        })

    # Upsert (insert or update) — safe to run multiple times
    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )
    return len(chunks)


def embed_all_chunks():
    """Main: load all chunk files, embed, and store in ChromaDB."""
    if not INDEX_PATH.exists():
        log.error("filings_index.json not found.")
        return

    with open(INDEX_PATH) as f:
        filings = json.load(f)

    collection = get_chroma_collection()
    total_embedded = 0

    for filing in filings:
        if not filing.get("chunks_path") or not Path(filing["chunks_path"]).exists():
            continue

        ticker = filing["ticker"]
        ftype  = filing["filing_type"]

        # Check if already embedded (by checking if first chunk_id exists)
        with open(filing["chunks_path"], encoding="utf-8") as f:
            chunks = json.load(f)

        if not chunks:
            continue

        # Quick existence check
        try:
            existing = collection.get(ids=[chunks[0]["chunk_id"]])
            if existing["ids"]:
                log.info(f"{ticker} / {ftype} already in ChromaDB — skipping")
                total_embedded += len(chunks)
                continue
        except Exception:
            pass

        log.info(f"Embedding {ticker} / {ftype} ({len(chunks)} chunks)...")

        # Process in batches to manage memory
        for i in range(0, len(chunks), BATCH_SIZE):
            batch = chunks[i:i + BATCH_SIZE]
            count = embed_chunks_batch(collection, batch)
            total_embedded += count
            log.info(f"  Batch {i//BATCH_SIZE + 1}: {count} chunks embedded")

        log.info(f"  Done. Collection total: {collection.count()}")

    log.info(f"\nEmbedding complete. Total vectors in ChromaDB: {collection.count()}")
    return collection


def get_db_stats() -> dict:
    """Return stats about what's in the vector DB."""
    try:
        import chromadb
        from chromadb.utils import embedding_functions

        client = chromadb.PersistentClient(path=str(CHROMA_PATH))
        embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=EMBED_MODEL_NAME
        )
        collection = client.get_collection(
            name=COLLECTION_NAME,
            embedding_function=embedding_fn
        )

        all_meta = collection.get(include=["metadatas"])["metadatas"]

        from collections import Counter
        sectors   = Counter(m["sector"]      for m in all_meta)
        tickers   = Counter(m["ticker"]      for m in all_meta)
        ftypes    = Counter(m["filing_type"] for m in all_meta)

        return {
            "total_chunks": collection.count(),
            "by_sector":    dict(sectors),
            "by_ticker":    dict(tickers),
            "by_type":      dict(ftypes),
        }
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    embed_all_chunks()
    stats = get_db_stats()
    print("\n── ChromaDB Stats ──")
    print(json.dumps(stats, indent=2))
