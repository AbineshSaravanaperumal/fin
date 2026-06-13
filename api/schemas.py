"""
Pydantic schemas for all API request/response models.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class QueryRequest(BaseModel):
    question:    str            = Field(..., min_length=5, description="Natural language question")
    ticker:      Optional[str]  = Field(None, description="Company ticker e.g. INFY, TCS")
    sector:      Optional[str]  = Field(None, description="IT or Banking")
    filing_type: Optional[str]  = Field(None, description="annual_report, quarterly_result, investor_presentation")
    year:        Optional[str]  = Field(None, description="e.g. 2024")
    top_k:       int            = Field(8, ge=3, le=20, description="Number of chunks to retrieve")


class ChunkResult(BaseModel):
    text:       str
    citation:   str
    relevance:  float
    metadata:   Dict[str, Any]


class QueryResponse(BaseModel):
    query:        str
    answer:       str
    sources:      List[str]
    chunks:       List[ChunkResult]
    filters:      Dict[str, Any]
    model:        str
    chunk_count:  int


class SummaryRequest(BaseModel):
    ticker:      str
    filing_type: str           = "annual_report"
    year:        Optional[str] = None


class SummaryResponse(BaseModel):
    ticker:       str
    company_name: str
    sector:       str
    filing_type:  str
    period:       str
    summary:      str
    sources_used: List[str]


class FiltersResponse(BaseModel):
    tickers:      List[str]
    sectors:      List[str]
    filing_types: List[str]
    years:        List[str]
    total_chunks: int


class HealthResponse(BaseModel):
    status:       str
    db_chunks:    int
    version:      str = "1.0.0"
