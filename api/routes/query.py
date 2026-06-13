from fastapi import APIRouter, HTTPException
import logging
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

from api.schemas  import QueryRequest, QueryResponse, ChunkResult
from rag.pipeline import query as rag_query

router = APIRouter()
log    = logging.getLogger(__name__)


@router.post("/query", response_model=QueryResponse)
async def run_query(req: QueryRequest):
    """
    Main query endpoint. Accepts a natural language question with optional filters.
    Returns an LLM-generated answer with source citations.
    """
    try:
        result = rag_query(
            question    = req.question,
            ticker      = req.ticker,
            sector      = req.sector,
            filing_type = req.filing_type,
            year        = req.year,
            top_k       = req.top_k,
        )

        chunks = [
            ChunkResult(
                text      = c["text"],
                citation  = c["citation"],
                relevance = c["relevance"],
                metadata  = c["metadata"],
            )
            for c in result.get("all_chunks", [])
        ]

        return QueryResponse(
            query       = result["query"],
            answer      = result["answer"],
            sources     = result["sources"],
            chunks      = chunks,
            filters     = result["filters"],
            model       = result["model"],
            chunk_count = result["chunk_count"],
        )

    except Exception as e:
        log.error(f"Query error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
