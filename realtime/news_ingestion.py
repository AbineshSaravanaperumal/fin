"""
Real-Time News & Announcements Module
Fetches latest financial news, press releases, and BSE announcements.
"""

import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

log = logging.getLogger(__name__)

CACHE_DIR = Path("data/news_cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)


class NewsAggregator:
    """Aggregate news from multiple sources"""
    
    def __init__(self):
        self.sources = []
        try:
            import requests
            self.requests = requests
        except ImportError:
            log.warning("requests not installed")
            self.requests = None
    
    def fetch_from_newsapi(self, company_name: str, api_key: Optional[str] = None) -> List[Dict]:
        """
        Fetch news from NewsAPI (requires free API key from newsapi.org)
        """
        if not self.requests or not api_key:
            return []
        
        try:
            url = "https://newsapi.org/v2/everything"
            params = {
                "q": f'"{company_name}" OR "{company_name.split()[0]}"',
                "sortBy": "publishedAt",
                "language": "en",
                "pageSize": 10,
                "apiKey": api_key
            }
            
            resp = self.requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
            
            articles = resp.json().get("articles", [])
            news = []
            
            for article in articles:
                news.append({
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "source": article.get("source", {}).get("name", ""),
                    "url": article.get("url", ""),
                    "published_at": article.get("publishedAt", ""),
                    "sentiment": None,  # Can be added with sentiment analysis
                })
            
            return news
        except Exception as e:
            log.error(f"NewsAPI error: {e}")
            return []
    
    def fetch_bse_announcements(self, ticker: str) -> List[Dict]:
        """
        Fetch latest BSE announcements for a company.
        Note: Actual implementation would require scraping BSE website or using BSE API.
        This is a placeholder structure.
        """
        # In production, this would scrape BSE or use their API
        log.info(f"Fetching BSE announcements for {ticker}")
        
        announcements = []
        # Placeholder: would fetch actual data from BSE
        # announcements = self._scrape_bse(ticker)
        
        return announcements
    
    def get_cached_news(self, company: str, max_age_hours: int = 24) -> Optional[List[Dict]]:
        """Get cached news if it's recent enough"""
        cache_file = CACHE_DIR / f"{company.lower()}_news.json"
        
        if not cache_file.exists():
            return None
        
        # Check age
        file_age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
        if file_age > timedelta(hours=max_age_hours):
            return None
        
        try:
            with open(cache_file, "r") as f:
                data = json.load(f)
                return data.get("articles", [])
        except Exception as e:
            log.error(f"Error reading cache: {e}")
            return None
    
    def cache_news(self, company: str, news: List[Dict]):
        """Cache news articles"""
        cache_file = CACHE_DIR / f"{company.lower()}_news.json"
        
        try:
            with open(cache_file, "w") as f:
                json.dump({
                    "company": company,
                    "timestamp": datetime.now().isoformat(),
                    "articles": news
                }, f, indent=2, default=str)
        except Exception as e:
            log.error(f"Error caching news: {e}")
    
    def get_company_news(self, company_name: str, newsapi_key: Optional[str] = None) -> List[Dict]:
        """Get latest news for a company"""
        
        # Check cache first
        cached = self.get_cached_news(company_name, max_age_hours=6)
        if cached:
            log.info(f"Using cached news for {company_name}")
            return cached
        
        # Fetch fresh news
        news = []
        
        # Try NewsAPI
        if newsapi_key:
            news.extend(self.fetch_from_newsapi(company_name, newsapi_key))
        
        # Try BSE announcements
        # news.extend(self.fetch_bse_announcements(ticker))
        
        # Cache results
        if news:
            self.cache_news(company_name, news)
        
        return news


class NewsProcessor:
    """Process and contextualize news for RAG integration"""
    
    @staticmethod
    def extract_sentiment(text: str) -> Optional[str]:
        """
        Determine sentiment from text (positive, negative, neutral)
        Can use TextBlob or transformers for better accuracy
        """
        try:
            from textblob import TextBlob
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                return "positive"
            elif polarity < -0.1:
                return "negative"
            else:
                return "neutral"
        except ImportError:
            # Fallback to keyword-based sentiment
            positive_words = {"growth", "gain", "profit", "strong", "rise", "beat", "succeed"}
            negative_words = {"loss", "decline", "fall", "weak", "risk", "miss", "fail"}
            
            text_lower = text.lower()
            pos_count = sum(1 for w in positive_words if w in text_lower)
            neg_count = sum(1 for w in negative_words if w in text_lower)
            
            if pos_count > neg_count:
                return "positive"
            elif neg_count > pos_count:
                return "negative"
            else:
                return "neutral"
    
    @staticmethod
    def extract_entities(text: str) -> Dict[str, List[str]]:
        """
        Extract key entities: companies, people, locations, metrics
        """
        entities = {
            "companies": [],
            "metrics": [],
            "keywords": []
        }
        
        # Simple keyword extraction
        metrics = ["revenue", "profit", "earnings", "growth", "margin", "ratio", "return"]
        companies = ["Infosys", "TCS", "Wipro", "HDFC", "ICICI", "SBI", "Kotak"]
        
        text_lower = text.lower()
        
        for metric in metrics:
            if metric in text_lower:
                entities["metrics"].append(metric)
        
        for company in companies:
            if company.lower() in text_lower:
                entities["companies"].append(company)
        
        return entities
    
    @staticmethod
    def create_news_chunk(article: Dict, ticker: str, company_name: str) -> Dict:
        """
        Convert news article to RAG chunk format for ChromaDB
        """
        text = f"{article.get('title', '')}. {article.get('description', '')}"
        sentiment = NewsProcessor.extract_sentiment(text)
        entities = NewsProcessor.extract_entities(text)
        
        return {
            "text": text[:1000],  # Limit length
            "source": article.get("source", "Unknown"),
            "url": article.get("url", ""),
            "published_at": article.get("published_at", ""),
            "sentiment": sentiment,
            "entities": entities,
            "metadata": {
                "ticker": ticker,
                "company_name": company_name,
                "source_type": "news",
                "timestamp": datetime.now().isoformat()
            }
        }


# Global aggregator instance
_aggregator = None

def get_news(company_name: str, newsapi_key: Optional[str] = None) -> List[Dict]:
    """Get latest news for a company"""
    global _aggregator
    if _aggregator is None:
        _aggregator = NewsAggregator()
    return _aggregator.get_company_news(company_name, newsapi_key)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    aggregator = NewsAggregator()
    
    # Example: Get news without API key (would only use BSE)
    print("\n=== News for Infosys ===")
    news = aggregator.get_company_news("Infosys")
    print(f"Found {len(news)} articles")
    
    # Process one article
    if news:
        processed = NewsProcessor.create_news_chunk(news[0], "INFY", "Infosys")
        print("\nProcessed news chunk:")
        print(json.dumps(processed, indent=2, default=str))
