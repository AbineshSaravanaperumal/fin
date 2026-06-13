"""
Day 3 - RAG Pipeline
Orchestrates retrieve → generate. Single entry point for all queries.
"""

import logging
from typing import Optional, Dict
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from rag.retriever import retrieve, get_available_filters
from rag.llm       import generate_answer

log = logging.getLogger(__name__)


def query(
    question:    str,
    ticker:      Optional[str] = None,
    sector:      Optional[str] = None,
    filing_type: Optional[str] = None,
    year:        Optional[str] = None,
    top_k:       int = 8,
) -> Dict:
    """
    Full RAG query pipeline.
    1. Retrieve relevant chunks from ChromaDB (with optional filters)
    2. Generate answer using Groq LLM with retrieved context
    3. Return answer + citations + metadata
    """
    log.info(f"Query: {question}")
    log.info(f"Filters — ticker:{ticker} sector:{sector} type:{filing_type} year:{year}")

    filters = {k: v for k, v in {
        "ticker":      ticker,
        "sector":      sector,
        "filing_type": filing_type,
        "year":        year,
    }.items() if v}

    # Step 1: Retrieve
    chunks = retrieve(
        query=question,
        top_k=top_k,
        ticker=ticker,
        sector=sector,
        filing_type=filing_type,
        year=year,
    )

    # Step 2: Generate
    result = generate_answer(question, chunks, filters)

    # Step 3: Attach request context
    result["query"]   = question
    result["filters"] = filters

    return result


def get_filters() -> Dict:
    """Return available filter values for UI dropdowns."""
    return get_available_filters()
