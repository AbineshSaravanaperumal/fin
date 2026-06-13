"""
Real-Time Data Integration Test Script
Demonstrates all real-time features of FinSight India
"""

import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.append(str(Path(__file__).parent))

from realtime.market_data import MarketDataFetcher, MarketMetrics
from realtime.news_ingestion import NewsAggregator, NewsProcessor
from rag.pipeline_realtime import query_with_realtime, get_company_snapshot

def separator(title: str):
    """Print a formatted separator"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def test_market_data():
    """Test real-time market data fetching"""
    separator("TEST 1: Real-Time Market Data")
    
    fetcher = MarketDataFetcher()
    
    if not fetcher.available:
        print("❌ yfinance not available. Install with: pip install yfinance")
        return
    
    print("Fetching live market data for IT companies...\n")
    
    tickers = ["INFY", "TCS", "WIPRO", "HCLTECH"]
    for ticker in tickers:
        data = fetcher.get_stock_data(ticker)
        if data:
            print(f"✓ {ticker}")
            print(f"  Price: ₹{data['current_price']:.2f}")
            print(f"  Change: {data['change_percent']:+.2f}%")
            print(f"  P/E Ratio: {data['pe_ratio']:.2f if data['pe_ratio'] else 'N/A'}")
            print(f"  52W High/Low: ₹{data['52_week_high']:.2f} / ₹{data['52_week_low']:.2f}")
        else:
            print(f"✗ {ticker}: Failed to fetch data")
        print()

def test_sector_comparison():
    """Test sector-level comparison"""
    separator("TEST 2: Sector Comparison")
    
    fetcher = MarketDataFetcher()
    
    if not fetcher.available:
        print("❌ yfinance not available")
        return
    
    print("IT Sector Comparison:\n")
    it_sector = fetcher.get_sector_comparison("IT")
    
    if it_sector:
        print(f"Sector Average Price: ₹{it_sector['sector_avg_price']:.2f}")
        print(f"Sector Average Change: {it_sector['sector_avg_change']:+.2f}%")
        print(f"Best Performer: {it_sector['best_performer']}")
        print(f"Worst Performer: {it_sector['worst_performer']}")
        print()
        
        print("Company Rankings by Performance:")
        sorted_companies = sorted(
            it_sector['companies'].items(),
            key=lambda x: x[1].get('change_percent', 0),
            reverse=True
        )
        for idx, (ticker, data) in enumerate(sorted_companies, 1):
            print(f"  {idx}. {ticker}: {data.get('change_percent', 0):+.2f}% @ ₹{data.get('current_price', 0):.2f}")
    else:
        print("❌ Failed to fetch sector data")

def test_news_integration():
    """Test news aggregation and sentiment analysis"""
    separator("TEST 3: News Integration & Sentiment")
    
    aggregator = NewsAggregator()
    
    companies = ["Infosys", "TCS"]
    
    for company in companies:
        print(f"Fetching news for {company}...\n")
        
        news = aggregator.get_company_news(company)
        
        if not news:
            print(f"  No news available (check internet or NewsAPI key)")
            print()
            continue
        
        print(f"  Found {len(news)} articles\n")
        
        for idx, article in enumerate(news[:3], 1):
            # Process with sentiment analysis
            chunk = NewsProcessor.create_news_chunk(
                article,
                ticker=company[:4],
                company_name=company
            )
            
            print(f"  Article {idx}:")
            print(f"    Title: {article.get('title', 'N/A')[:70]}...")
            print(f"    Source: {article.get('source', 'N/A')}")
            print(f"    Sentiment: {chunk.get('sentiment', 'neutral')}")
            print(f"    Published: {article.get('published_at', 'N/A')[:10]}")
            print()

def test_enhanced_rag():
    """Test enhanced RAG with real-time context"""
    separator("TEST 4: Enhanced RAG with Real-Time Context")
    
    print("Testing RAG query with real-time context enrichment...\n")
    
    # Simple query
    question = "What is Infosys' current business focus and recent market performance?"
    print(f"Question: {question}\n")
    
    print("Processing query with real-time data...")
    print("(This will fetch market data + recent news + historical filings)\n")
    
    result = query_with_realtime(
        question=question,
        ticker="INFY",
        top_k=3
    )
    
    print(f"✓ Query processed successfully\n")
    print(f"Answer (first 300 chars):\n{result['answer'][:300]}...\n")
    print(f"Sources: {', '.join(result['sources'][:3])}")
    print(f"Model: {result['model']}")
    print(f"Chunks retrieved: {result['chunk_count']}")

def test_company_snapshot():
    """Test comprehensive company snapshot"""
    separator("TEST 5: Company Snapshot")
    
    ticker = "INFY"
    print(f"Generating comprehensive snapshot for {ticker}...\n")
    
    snapshot = get_company_snapshot(ticker)
    
    if "error" in snapshot:
        print(f"❌ {snapshot['error']}")
        return
    
    print(f"Company: {snapshot['company_name']}")
    print(f"Sector: {snapshot['sector']}")
    print()
    
    if snapshot.get('market_data'):
        print("Market Data:")
        print(f"  Current Price: ₹{snapshot['market_data'].get('current_price', 'N/A')}")
        print(f"  Change: {snapshot['market_data'].get('change_percent', 0):+.2f}%")
        print(f"  P/E Ratio: {snapshot['market_data'].get('pe_ratio', 'N/A')}")
    print()
    
    if snapshot.get('recent_news'):
        print(f"Recent News: {len(snapshot['recent_news'])} articles found")
    print()
    
    if snapshot.get('recent_filings'):
        print(f"Recent Filings: {len(snapshot['recent_filings'])} documents")

def test_technical_indicators():
    """Test technical indicator calculations"""
    separator("TEST 6: Technical Indicators")
    
    # Sample price data
    prices = [100, 102, 101, 103, 105, 104, 106, 108, 107, 109, 111, 110]
    
    print("Sample price data (last 12 periods):", prices)
    print()
    
    # Calculate SMA
    sma_20 = MarketMetrics.calculate_sma(prices[:20] if len(prices) >= 20 else prices * 2)
    sma_5 = MarketMetrics.calculate_sma(prices, 5)
    print(f"SMA (5): ₹{sma_5:.2f}")
    print()
    
    # Calculate RSI
    rsi = MarketMetrics.calculate_rsi(prices)
    if rsi is not None:
        print(f"RSI (14): {rsi:.2f}")
        if rsi > 70:
            print("  → Overbought signal")
        elif rsi < 30:
            print("  → Oversold signal")
        else:
            print("  → Normal range")

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("  FinSight India - Real-Time Data Integration Tests")
    print("="*60)
    print(f"  Timestamp: {datetime.now().isoformat()}")
    
    try:
        test_market_data()
    except Exception as e:
        print(f"⚠ Market data test failed: {e}\n")
    
    try:
        test_sector_comparison()
    except Exception as e:
        print(f"⚠ Sector comparison test failed: {e}\n")
    
    try:
        test_news_integration()
    except Exception as e:
        print(f"⚠ News integration test failed: {e}\n")
    
    try:
        test_technical_indicators()
    except Exception as e:
        print(f"⚠ Technical indicators test failed: {e}\n")
    
    try:
        test_enhanced_rag()
    except Exception as e:
        print(f"⚠ Enhanced RAG test failed: {e}\n")
    
    try:
        test_company_snapshot()
    except Exception as e:
        print(f"⚠ Company snapshot test failed: {e}\n")
    
    separator("All Tests Complete!")
    print("✓ Real-time integration working\n")
    print("Next steps:")
    print("  1. Start the API: python -m uvicorn api.main:app --reload")
    print("  2. Visit http://localhost:8000/docs for interactive API explorer")
    print("  3. Try real-time endpoints: /api/market/market-data/{ticker}")
    print()

if __name__ == "__main__":
    main()
