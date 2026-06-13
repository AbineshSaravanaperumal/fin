"""
Day 3 - RAG Retriever
Queries ChromaDB with metadata filtering.
The metadata filter is what separates this from a basic chatbot —
you can restrict search to a specific company, sector, year, or filing type.
"""

import logging
from pathlib import Path
from typing import Optional, List, Dict
import sys

sys.path.append(str(Path(__file__).parent.parent))

log = logging.getLogger(__name__)

CHROMA_PATH      = Path("data/chromadb")
COLLECTION_NAME  = "finsight_india"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K_DEFAULT    = 8


def get_collection():
    import chromadb
    from chromadb.utils import embedding_functions

    client = chromadb.PersistentClient(path=str(CHROMA_PATH))
    embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBED_MODEL_NAME
    )
    return client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_fn
    )


def build_where_filter(
    ticker:       Optional[str] = None,
    sector:       Optional[str] = None,
    filing_type:  Optional[str] = None,
    year:         Optional[str] = None,
) -> Optional[Dict]:
    """
    Build ChromaDB $and/$or filter from optional params.
    None values are ignored — only specified filters are applied.
    """
    conditions = []

    if ticker:
        conditions.append({"ticker": {"$eq": ticker.upper()}})
    if sector:
        conditions.append({"sector": {"$eq": sector}})
    if filing_type:
        conditions.append({"filing_type": {"$eq": filing_type}})
    if year:
        conditions.append({"year": {"$eq": str(year)}})

    if not conditions:
        return None
    if len(conditions) == 1:
        return conditions[0]
    return {"$and": conditions}


def retrieve(
    query:        str,
    top_k:        int = TOP_K_DEFAULT,
    ticker:       Optional[str] = None,
    sector:       Optional[str] = None,
    filing_type:  Optional[str] = None,
    year:         Optional[str] = None,
) -> List[Dict]:
    """
    Retrieve top_k most relevant chunks for a query with optional metadata filters.
    Returns list of chunks with text, metadata, and similarity distance.
    """
    try:
        collection = get_collection()
        where = build_where_filter(ticker, sector, filing_type, year)

        query_params = {
            "query_texts": [query],
            "n_results":   min(top_k, collection.count()),
            "include":     ["documents", "metadatas", "distances"],
        }
        if where:
            query_params["where"] = where

        results = collection.query(**query_params)

        chunks = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            chunks.append({
                "text":         doc,
                "metadata":     meta,
                "distance":     round(dist, 4),
                "relevance":    round(1 - dist, 4),  # cosine: 1=identical, 0=unrelated
                "citation":     meta.get("citation", ""),
            })

        log.info(f"Retrieved {len(chunks)} chunks for query: '{query[:60]}...'")
        return chunks

    except Exception as e:
        log.error(f"Retrieval error: {e}")
        return []


def get_available_filters() -> Dict:
    """Return all unique filter values available in the DB — used to populate UI dropdowns."""
    try:
        collection = get_collection()
        all_meta = collection.get(include=["metadatas"])["metadatas"]

        tickers      = sorted(set(m["ticker"]      for m in all_meta))
        sectors      = sorted(set(m["sector"]      for m in all_meta))
        filing_types = sorted(set(m["filing_type"] for m in all_meta))
        years        = sorted(set(m["year"]        for m in all_meta), reverse=True)

        return {
            "tickers":      tickers,
            "sectors":      sectors,
            "filing_types": filing_types,
            "years":        years,
            "total_chunks": collection.count(),
        }
    except Exception as e:
        log.error(f"Could not get filter options: {e}")
        return {}
