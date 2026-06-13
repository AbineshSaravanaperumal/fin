"""
Enhanced RAG Pipeline with Real-Time Context Integration
Combines historical filings with live market data and news.
"""

import logging
from typing import Optional, Dict, List
import sys
from pathlib import Path
from datetime import datetime

sys.path.append(str(Path(__file__).parent.parent))

from rag.retriever import retrieve, get_available_filters
from rag.llm import generate_answer
from realtime.market_data import get_market_data, MarketMetrics
from realtime.news_ingestion import get_news, NewsProcessor

log = logging.getLogger(__name__)


def enrich_query_with_realtime_context(
    question: str,
    ticker: Optional[str] = None,
) -> Dict:
    """
    Enrich query with real-time market context.
    
    Args:
        question: User's natural language question
        ticker: Optional company ticker
    
    Returns:
        Dict with enriched query, market context, news
    """
    context = {
        "original_question": question,
        "market_data": None,
        "news": None,
        "market_summary": "",
    }
    
    # Fetch real-time market data if ticker provided
    if ticker:
        market_data = get_market_data(ticker)
        if market_data:
            context["market_data"] = market_data
            
            # Create market summary for LLM context
            summary = MarketMetrics.get_performance_summary(market_data)
            context["market_summary"] = summary
    
    # Fetch recent news if ticker provided
    if ticker:
        # Get company name from ticker
        from config.companies import COMPANIES
        if ticker.upper() in COMPANIES:
            company_name = COMPANIES[ticker.upper()].get("name", "")
            news = get_news(company_name)
            if news:
                context["news"] = news[:3]  # Top 3 news items
    
    return context


def build_enhanced_prompt(
    question: str,
    retrieved_chunks: List[Dict],
    real_time_context: Dict
) -> str:
    """
    Build LLM prompt with both historical and real-time context.
    
    Args:
        question: Original question
        retrieved_chunks: Historical context from ChromaDB
        real_time_context: Live market data and news
    
    Returns:
        Enhanced prompt for LLM
    """
    prompt = f"""You are a financial analyst AI specializing in Indian companies. 
Answer the following question based on both historical data and real-time market information.

QUESTION: {question}

HISTORICAL CONTEXT (from company filings and reports):
"""
    
    # Add retrieved chunks
    for i, chunk in enumerate(retrieved_chunks, 1):
        prompt += f"\n{i}. {chunk.get('text', '')[:500]}..."
    
    # Add real-time context
    if real_time_context.get("market_summary"):
        prompt += f"\n\nCURRENT MARKET DATA:\n{real_time_context['market_summary']}"
    
    if real_time_context.get("news"):
        prompt += "\n\nRECENT NEWS:"
        for news_item in real_time_context["news"]:
            sentiment = NewsProcessor.extract_sentiment(news_item.get("description", ""))
            prompt += f"\n- {news_item.get('title')} (Sentiment: {sentiment})"
    
    prompt += """

Please provide a comprehensive answer that:
1. References specific data from the filings when applicable
2. Incorporates current market metrics and trends
3. Mentions recent news if relevant
4. Clearly distinguishes between historical data and current market conditions
5. Provides actionable insights where appropriate

ANSWER:"""
    
    return prompt


def query_with_realtime(
    question: str,
    ticker: Optional[str] = None,
    sector: Optional[str] = None,
    filing_type: Optional[str] = None,
    year: Optional[str] = None,
    top_k: int = 8,
) -> Dict:
    """
    Enhanced query function that combines RAG with real-time data.
    
    Args:
        question: Natural language question
        ticker: Optional company filter
        sector: Optional sector filter
        filing_type: Optional filing type filter
        year: Optional year filter
        top_k: Number of chunks to retrieve
    
    Returns:
        Response with answer, sources, and real-time context
    """
    
    # Step 1: Get real-time context
    realtime_context = enrich_query_with_realtime_context(question, ticker)
    
    # Step 2: Retrieve historical context from ChromaDB
    chunks = retrieve(
        query=question,
        top_k=top_k,
        ticker=ticker,
        sector=sector,
        filing_type=filing_type,
        year=year,
    )
    
    # Step 3: Build enhanced prompt with both contexts
    if chunks:
        enhanced_prompt = build_enhanced_prompt(question, chunks, realtime_context)
    else:
        # If no historical data, use only real-time context
        enhanced_prompt = f"""You are a financial analyst AI. Based on current market data:
{realtime_context.get('market_summary', 'No market data available')}

Answer this question: {question}

ANSWER:"""
    
    # Step 4: Generate answer using LLM
    answer = generate_answer(enhanced_prompt)
    
    # Step 5: Prepare response
    sources = []
    if chunks:
        sources = list(set([c.get("citation", "") for c in chunks if c.get("citation")]))
    
    # Add real-time data sources
    if realtime_context.get("market_data"):
        sources.append(f"Live market data ({realtime_context['market_data'].get('timestamp')})")
    
    if realtime_context.get("news"):
        sources.append(f"{len(realtime_context['news'])} recent news articles")
    
    return {
        "query": question,
        "answer": answer,
        "sources": sources,
        "chunks": chunks,
        "real_time_context": {
            "market_data": realtime_context.get("market_data"),
            "news_count": len(realtime_context.get("news", [])),
            "timestamp": datetime.now().isoformat(),
        },
        "model": "Groq (llama-3.1-70b) + Real-Time Data",
        "chunk_count": len(chunks),
    }


def get_company_snapshot(ticker: str) -> Dict:
    """
    Get comprehensive snapshot of a company combining all data sources.
    
    Args:
        ticker: Company ticker
    
    Returns:
        Complete company profile with market data, recent news, filing summaries
    """
    from config.companies import COMPANIES
    
    ticker = ticker.upper()
    if ticker not in COMPANIES:
        return {"error": f"Company {ticker} not found"}
    
    company_info = COMPANIES[ticker]
    company_name = company_info.get("name", "")
    
    # Get market data
    market_data = get_market_data(ticker)
    
    # Get recent news
    news = get_news(company_name)
    
    # Get available filings
    available_filings = retrieve(
        query=f"summary of {company_name}",
        top_k=5,
        ticker=ticker,
        filing_type="annual_report"
    )
    
    return {
        "ticker": ticker,
        "company_name": company_name,
        "sector": company_info.get("sector", ""),
        "market_data": market_data,
        "recent_news": news[:5] if news else [],
        "recent_filings": available_filings,
        "timestamp": datetime.now().isoformat(),
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example: Query with real-time context
    result = query_with_realtime(
        question="What is Infosys' current financial position?",
        ticker="INFY"
    )
    
    print("\n=== Enhanced RAG Query Result ===")
    print(f"Answer: {result['answer'][:500]}...")
    print(f"Sources: {result['sources']}")
    print(f"Real-time data included: {result['real_time_context'].get('timestamp')}")
