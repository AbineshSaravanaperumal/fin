from fastapi import APIRouter, HTTPException
import logging
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

from api.schemas      import SummaryRequest, SummaryResponse, FiltersResponse, HealthResponse
from rag.summarizer   import generate_summary
from rag.retriever    import get_available_filters

router = APIRouter()
log    = logging.getLogger(__name__)


@router.post("/summary", response_model=SummaryResponse)
async def get_summary(req: SummaryRequest):
    """Generate a structured one-page brief for a company's filing."""
    try:
        result = generate_summary(
            ticker      = req.ticker,
            filing_type = req.filing_type,
            year        = req.year,
        )
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return SummaryResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Summary error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/filters", response_model=FiltersResponse)
async def get_filters():
    """Return all available filter values — used to populate UI dropdowns."""
    try:
        filters = get_available_filters()
        return FiltersResponse(**filters)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", response_model=HealthResponse)
async def health_check():
    try:
        filters     = get_available_filters()
        total       = filters.get("total_chunks", 0)
        return HealthResponse(status="ok", db_chunks=total)
    except Exception:
        return HealthResponse(status="degraded", db_chunks=0)
