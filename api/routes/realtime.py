"""
Real-Time Data API Routes
Provides live market data, news, and financial metrics.
"""

from fastapi import APIRouter, HTTPException, Query
import logging
import sys
from pathlib import Path
from typing import Optional, List

sys.path.append(str(Path(__file__).parent.parent))

from realtime.market_data import get_market_data, get_sector_data, MarketMetrics
from realtime.news_ingestion import get_news, NewsProcessor
from config.companies import COMPANIES

router = APIRouter()
log = logging.getLogger(__name__)


@router.get("/market-data/{ticker}")
async def get_market_data_endpoint(ticker: str):
    """
    Get live market data for a specific company.
    
    Args:
        ticker: Company ticker (e.g., INFY, TCS, HDFCBANK)
    
    Returns:
        Current price, change, PE ratio, 52-week high/low, market cap
    """
    try:
        ticker = ticker.upper()
        if ticker not in COMPANIES:
            raise HTTPException(status_code=404, detail=f"Company {ticker} not found")
        
        data = get_market_data(ticker)
        
        if not data:
            raise HTTPException(status_code=503, detail="Market data service unavailable")
        
        return data
    except Exception as e:
        log.error(f"Market data error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/market-data/sector/{sector}")
async def get_sector_data_endpoint(sector: str):
    """
    Get sector-level comparison and metrics.
    
    Args:
        sector: 'IT' or 'Banking'
    
    Returns:
        Sector averages, best/worst performers, all company prices
    """
    try:
        sector = sector.upper()
        if sector not in ["IT", "BANKING"]:
            raise HTTPException(status_code=400, detail="Sector must be IT or Banking")
        
        # Convert BANKING to Banking for API
        sector_display = "Banking" if sector == "BANKING" else sector
        
        data = get_sector_data(sector_display)
        
        if not data:
            raise HTTPException(status_code=503, detail="Sector data unavailable")
        
        return data
    except Exception as e:
        log.error(f"Sector data error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/news/{company}")
async def get_company_news(
    company: str,
    limit: int = Query(5, ge=1, le=20, description="Number of articles")
):
    """
    Get latest news and announcements for a company.
    
    Args:
        company: Company name (e.g., Infosys, TCS, HDFC Bank)
        limit: Maximum number of articles to return
    
    Returns:
        List of news articles with title, source, timestamp
    """
    try:
        news = get_news(company)
        
        if not news:
            return {
                "company": company,
                "articles": [],
                "message": "No recent news found or news service unavailable"
            }
        
        # Process articles with sentiment
        processed = []
        for article in news[:limit]:
            chunk = NewsProcessor.create_news_chunk(
                article,
                ticker="",
                company_name=company
            )
            processed.append({
                "title": article.get("title"),
                "description": article.get("description"),
                "source": article.get("source"),
                "url": article.get("url"),
                "published_at": article.get("published_at"),
                "sentiment": chunk.get("sentiment"),
            })
        
        return {
            "company": company,
            "articles": processed,
            "total": len(processed)
        }
    except Exception as e:
        log.error(f"News fetch error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/market-summary")
async def get_market_summary():
    """
    Get comprehensive market summary for all tracked companies.
    
    Returns:
        IT and Banking sector summaries with key metrics
    """
    try:
        it_data = get_sector_data("IT")
        banking_data = get_sector_data("Banking")
        
        return {
            "it_sector": it_data if it_data else {},
            "banking_sector": banking_data if banking_data else {},
            "timestamp": __import__("datetime").datetime.now().isoformat()
        }
    except Exception as e:
        log.error(f"Market summary error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/market-alert/{ticker}")
async def get_market_alert(
    ticker: str,
    price_change_threshold: float = Query(5.0, ge=0, le=100, description="Alert threshold in %")
):
    """
    Get market alert for significant price movements.
    
    Args:
        ticker: Company ticker
        price_change_threshold: Alert if price changes by this percentage
    
    Returns:
        Alert status and key metrics
    """
    try:
        ticker = ticker.upper()
        data = get_market_data(ticker)
        
        if not data:
            raise HTTPException(status_code=503, detail="Market data unavailable")
        
        change_pct = data.get("change_percent", 0)
        is_alert = abs(change_pct) >= price_change_threshold
        
        return {
            "ticker": ticker,
            "alert": is_alert,
            "change_percent": change_pct,
            "threshold": price_change_threshold,
            "current_price": data.get("current_price"),
            "recommendation": "Monitor closely" if is_alert else "Normal"
        }
    except Exception as e:
        log.error(f"Market alert error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
