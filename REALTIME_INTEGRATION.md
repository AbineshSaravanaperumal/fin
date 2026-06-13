# FinSight India - Real-Time Data Integration Guide

## Overview

FinSight India has been enhanced with **real-time market data integration** to combine historical financial insights with live market information. This enables more accurate, context-aware financial analysis.

### What's New

✅ **Live Market Data** - Real-time stock prices, market caps, P/E ratios  
✅ **Sector Comparisons** - Compare all companies in IT and Banking sectors  
✅ **News Integration** - Latest financial news and announcements  
✅ **Enhanced RAG** - LLM context includes current market conditions  
✅ **Market Alerts** - Notifications for significant price movements  

---

## Architecture

### Real-Time Data Sources

```
┌─────────────────────────────────────────────────────┐
│          Real-Time Data Integration Layer           │
├─────────────────────────────────────────────────────┤
│                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────┐ │
│  │   yfinance   │  │   NewsAPI    │  │ BSE/NSE  │ │
│  │ (Stock Data) │  │ (Articles)   │  │ (Feeds)  │ │
│  └──────────────┘  └──────────────┘  └──────────┘ │
│         ↓                 ↓                  ↓      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────┐ │
│  │ market_data  │  │ news_ingestion  │ Sentiment │ │
│  │   .py        │  │     .py       │ Analysis  │ │
│  └──────────────┘  └──────────────┘  └──────────┘ │
│         ↓                 ↓                  ↓      │
│  ┌──────────────────────────────────────────────┐  │
│  │   Enhanced RAG Pipeline (pipeline_realtime)  │  │
│  │  - Historical Filings (ChromaDB)             │  │
│  │  - Live Market Data                          │  │
│  │  - Recent News & Sentiment                   │  │
│  └──────────────────────────────────────────────┘  │
│         ↓                                           │
│  ┌──────────────────────────────────────────────┐  │
│  │        FastAPI + Groq LLM                    │  │
│  │   Generates context-aware responses          │  │
│  └──────────────────────────────────────────────┘  │
│         ↓                                           │
│  ┌──────────────────────────────────────────────┐  │
│  │     React Frontend                           │  │
│  │   - Market Dashboard                         │  │
│  │   - News Feed                                │  │
│  │   - Company Snapshots                        │  │
│  └──────────────────────────────────────────────┘  │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

## API Endpoints

### 1. Get Live Market Data for a Company

```http
GET /api/market/market-data/{ticker}
```

**Example:**
```bash
curl http://localhost:8000/api/market/market-data/INFY
```

**Response:**
```json
{
  "ticker": "INFY",
  "current_price": 1850.50,
  "open": 1840.00,
  "high": 1860.00,
  "low": 1835.00,
  "close": 1850.50,
  "volume": 2500000,
  "market_cap": 776000000000,
  "pe_ratio": 22.45,
  "dividend_yield": 0.0235,
  "52_week_high": 1950.00,
  "52_week_low": 1420.00,
  "change_percent": 0.75,
  "timestamp": "2026-06-08T10:30:00"
}
```

### 2. Get Sector Comparison

```http
GET /api/market/market-data/sector/{sector}
```

**Example:**
```bash
curl http://localhost:8000/api/market/market-data/sector/IT
```

**Response:**
```json
{
  "sector": "IT",
  "companies": {
    "INFY": { "current_price": 1850.50, "change_percent": 0.75, ... },
    "TCS": { "current_price": 4200.00, "change_percent": 1.20, ... },
    "WIPRO": { "current_price": 520.50, "change_percent": -0.50, ... },
    "HCLTECH": { "current_price": 1650.00, "change_percent": 0.30, ... }
  },
  "sector_avg_price": 2055.25,
  "sector_avg_change": 0.44,
  "best_performer": "TCS",
  "worst_performer": "WIPRO",
  "timestamp": "2026-06-08T10:30:00"
}
```

### 3. Get Latest News

```http
GET /api/market/news/{company}?limit=5
```

**Example:**
```bash
curl "http://localhost:8000/api/market/news/Infosys?limit=5"
```

**Response:**
```json
{
  "company": "Infosys",
  "total": 3,
  "articles": [
    {
      "title": "Infosys Q1 earnings beat analyst expectations",
      "description": "Infosys reported strong Q1 FY25 results...",
      "source": "Bloomberg",
      "url": "https://...",
      "published_at": "2026-06-08T08:00:00Z",
      "sentiment": "positive"
    }
  ]
}
```

### 4. Get Market Summary

```http
GET /api/market/market-summary
```

**Response:**
```json
{
  "it_sector": { ... },
  "banking_sector": { ... },
  "timestamp": "2026-06-08T10:30:00"
}
```

### 5. Get Market Alert

```http
GET /api/market/market-alert/{ticker}?price_change_threshold=5.0
```

**Response:**
```json
{
  "ticker": "INFY",
  "alert": false,
  "change_percent": 0.75,
  "threshold": 5.0,
  "current_price": 1850.50,
  "recommendation": "Normal"
}
```

---

## Enhanced Query Endpoint with Real-Time Context

The original `/api/query` endpoint now includes real-time data in the LLM context.

```http
POST /api/query
```

**Request:**
```json
{
  "question": "What is Infosys' current financial health considering recent market movements?",
  "ticker": "INFY",
  "top_k": 8
}
```

**Response includes:**
- Historical context from filings
- Current stock price and metrics
- Recent news and sentiment
- Combined analysis from Groq LLM

---

## Python API Usage Examples

### Example 1: Get Real-Time Market Data

```python
from realtime.market_data import get_market_data, get_sector_data

# Get single stock data
data = get_market_data("INFY")
print(f"Infosys current price: ₹{data['current_price']}")
print(f"Change: {data['change_percent']}%")

# Get sector comparison
sector = get_sector_data("IT")
print(f"IT Sector avg change: {sector['sector_avg_change']}%")
print(f"Best performer: {sector['best_performer']}")
```

### Example 2: Enhanced RAG Query with Real-Time Data

```python
from rag.pipeline_realtime import query_with_realtime

result = query_with_realtime(
    question="Compare Infosys and TCS current performance",
    ticker="INFY",
    top_k=5
)

print(f"Answer: {result['answer']}")
print(f"Sources: {result['sources']}")
print(f"Real-time data included: {result['real_time_context']}")
```

### Example 3: Get Company Snapshot

```python
from rag.pipeline_realtime import get_company_snapshot

snapshot = get_company_snapshot("INFY")
print(f"Company: {snapshot['company_name']}")
print(f"Current Price: ₹{snapshot['market_data']['current_price']}")
print(f"Recent News Count: {len(snapshot['recent_news'])}")
print(f"Recent Filings: {len(snapshot['recent_filings'])}")
```

### Example 4: News Processing and Sentiment Analysis

```python
from realtime.news_ingestion import NewsProcessor, NewsAggregator

aggregator = NewsAggregator()
news = aggregator.get_company_news("Infosys")

for article in news:
    # Process article
    chunk = NewsProcessor.create_news_chunk(
        article,
        ticker="INFY",
        company_name="Infosys"
    )
    
    print(f"Title: {article['title']}")
    print(f"Sentiment: {chunk['sentiment']}")
    print(f"Entities: {chunk['metadata']['entities']}")
```

---

## Configuration & Setup

### 1. Install Real-Time Dependencies

```bash
pip install yfinance textblob
```

### 2. Optional: NewsAPI Integration

For news articles, get a free API key from [newsapi.org](https://newsapi.org):

```bash
# Add to .env
NEWS_API_KEY=your_api_key_here
```

Then use in code:
```python
from realtime.news_ingestion import get_news

news = get_news("Infosys", newsapi_key=os.getenv("NEWS_API_KEY"))
```

### 3. BSE/NSE Real-Time Data

Currently uses yfinance (Yahoo Finance) for Indian stock data. For official BSE/NSE APIs:

```python
# Future: Direct NSE API integration
# from realtime.bse_nsee_connector import get_nse_data
# data = get_nse_data("INFY")
```

---

## Data Flow Diagram

```
User Query
    ↓
FastAPI /api/query endpoint
    ↓
    ├─ Real-time Context Enrichment
    │  ├─ Fetch live market data (yfinance)
    │  ├─ Fetch recent news (NewsAPI)
    │  └─ Analyze sentiment (TextBlob)
    │
    ├─ Historical Context Retrieval
    │  └─ Query ChromaDB for relevant filings
    │
    └─ Enhanced RAG Processing
       ├─ Build combined prompt with:
       │  ├─ Historical filing excerpts
       │  ├─ Current market metrics
       │  ├─ Recent news with sentiment
       │  └─ Company fundamentals
       │
       └─ Groq LLM Inference
          ├─ Generate comprehensive answer
          ├─ Reference both sources
          └─ Provide actionable insights
              ↓
          Response to user
```

---

## Real-Time Features Summary

| Feature | Source | Update Frequency | Use Case |
|---------|--------|------------------|----------|
| Stock Prices | yfinance | Real-time | Quick price checks |
| Market Metrics | yfinance | Real-time | P/E, Dividend Yield, etc. |
| News Articles | NewsAPI | 6-hour cache | Market sentiment |
| Sentiment | TextBlob | On-demand | Gauge market sentiment |
| Sector Comparison | Aggregated | Real-time | Comparative analysis |
| Market Alerts | Real-time | On-demand | Price movement alerts |

---

## Performance Considerations

### Caching Strategy

- **Market Data**: Cached for 5 minutes (live data is costly)
- **News**: Cached for 6 hours (reduces API calls)
- **Company Snapshots**: Generated on-demand

### Rate Limiting

- yfinance: No rate limits (free)
- NewsAPI: 100 requests/day (free tier)
- Consider premium accounts for production

### Optimization Tips

1. **Batch Queries**: Fetch multiple stocks in one request
2. **Selective Loading**: Only load market data when needed
3. **News Caching**: Use cached news for repeated queries
4. **ChromaDB**: Local vector DB has no external rate limits

---

## Troubleshooting

### "Market data service unavailable"

```python
# Check yfinance availability
import yfinance as yf
ticker = yf.Ticker("INFY.NS")
print(ticker.info)
```

### "News service unavailable"

- Verify NewsAPI key if using
- Check internet connection
- Verify NewsAPI quota not exceeded

### Missing real-time data in LLM response

- Ensure ticker is correct
- Check market hours (IST: 9:30 AM - 3:30 PM, Monday-Friday)
- Verify yfinance has data for ticker

---

## Future Enhancements

1. **WebSocket Streaming**: Real-time price updates to frontend
2. **Direct BSE/NSE APIs**: More accurate Indian market data
3. **Sentiment Indicators**: VIX-like volatility metrics
4. **Technical Analysis**: RSI, MACD, Bollinger Bands
5. **Insider Trading**: Track institutional activity
6. **Earnings Calendar**: Auto-detect earnings announcements
7. **Multi-Language News**: News in Hindi, regional languages
8. **Alternative Data**: Social media sentiment, trading activity

---

## API Documentation (Live)

Visit `http://localhost:8000/docs` after starting the API to see:
- All real-time endpoints
- Interactive test interface
- Request/response schemas
- Error handling details

---

## Questions & Support

For issues or feature requests related to real-time data integration, check:

- `realtime/market_data.py` - Market data module
- `realtime/news_ingestion.py` - News integration
- `rag/pipeline_realtime.py` - Enhanced RAG logic
- `api/routes/realtime.py` - API endpoints
