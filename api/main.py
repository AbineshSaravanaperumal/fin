"""
Day 3 - FastAPI Application
Route groups:
  /api/query   — RAG query endpoint
  /api/summary — Auto-summary + filters + health
  /api/market  — Real-time market data, news, and metrics (NEW)
"""

import logging
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

sys.path.append(str(Path(__file__).parent.parent))

from api.routes.query    import router as query_router
from api.routes.summary  import router as summary_router
from api.routes.realtime import router as realtime_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

app = FastAPI(
    title       = "FinSight India API",
    description = "Cross-sector financial intelligence for Indian listed companies (IT + Banking) + Real-Time Market Data",
    version     = "2.0.0",
    docs_url    = "/docs",
)

# CORS — allow React dev server and production domain
app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

app.include_router(query_router,    prefix="/api", tags=["Query"])
app.include_router(summary_router,  prefix="/api", tags=["Summary"])
app.include_router(realtime_router, prefix="/api/market", tags=["Real-Time Market Data"])


@app.get("/")
async def root():
    return {"message": "FinSight India API is running. Visit /docs for the API explorer."}


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logging.error(f"Unhandled error: {exc}")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


if __name__ == "__main__":
    import uvicorn
    import os
    uvicorn.run(
        "api.main:app",
        host   = os.getenv("API_HOST", "0.0.0.0"),
        port   = int(os.getenv("API_PORT", 8000)),
        reload = True,
    )
