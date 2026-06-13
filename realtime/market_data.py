"""
Real-Time Market Data Module
Fetches live stock prices, technical indicators, and market metrics.
Supports multiple data sources: yfinance, Finnhub, NSE/BSE APIs.
"""

import logging
import json
from datetime import datetime
from typing import Dict, Optional, List
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

log = logging.getLogger(__name__)

# Company ticker to NSE mapping
TICKER_MAPPING = {
    "INFY": "INFY",
    "TCS": "TCS",
    "WIPRO": "WIPRO",
    "HCLTECH": "HCLTECH",
    "HDFCBANK": "HDFCBANK",
    "ICICIBANK": "ICICIBANK",
    "SBIN": "SBIN",
    "KOTAKBANK": "KOTAKBANK",
}


class MarketDataFetcher:
    """Fetch live market data from yfinance (free, no API key needed)"""
    
    def __init__(self):
        try:
            import yfinance
            self.yf = yfinance
            self.available = True
        except ImportError:
            log.warning("yfinance not installed. Install with: pip install yfinance")
            self.available = False
    
    def get_stock_data(self, ticker: str, period: str = "1d") -> Optional[Dict]:
        """
        Fetch stock data for given ticker.
        
        Args:
            ticker: Company ticker (e.g., 'INFY')
            period: Time period ('1d', '5d', '1mo', '3mo', '1y')
        
        Returns:
            Dict with current price, change, market cap, etc.
        """
        if not self.available:
            return None
        
        try:
            # NSE format: ticker.NS
            nse_ticker = f"{ticker}.NS"
            
            # Fetch historical data for last 1 day
            data = self.yf.download(nse_ticker, period="1d", progress=False)
            info = self.yf.Ticker(nse_ticker).info
            
            if data.empty:
                log.warning(f"No data for {ticker}")
                return None
            
            # Get latest price data
            latest = data.iloc[-1]
            
            return {
                "ticker": ticker,
                "current_price": float(info.get("currentPrice", latest["Close"] if "Close" in latest else 0)),
                "open": float(latest["Open"] if "Open" in latest else 0),
                "high": float(latest["High"] if "High" in latest else 0),
                "low": float(latest["Low"] if "Low" in latest else 0),
                "close": float(latest["Close"] if "Close" in latest else 0),
                "volume": int(latest["Volume"] if "Volume" in latest else 0),
                "market_cap": info.get("marketCap", None),
                "pe_ratio": info.get("trailingPE", None),
                "dividend_yield": info.get("dividendYield", None),
                "52_week_high": info.get("fiftyTwoWeekHigh", None),
                "52_week_low": info.get("fiftyTwoWeekLow", None),
                "change_percent": float(info.get("regularMarketChangePercent", 0)),
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            log.error(f"Error fetching market data for {ticker}: {e}")
            return None
    
    def get_multiple_stocks(self, tickers: List[str]) -> Dict[str, Dict]:
        """Fetch market data for multiple tickers"""
        result = {}
        for ticker in tickers:
            data = self.get_stock_data(ticker)
            if data:
                result[ticker] = data
        return result
    
    def get_sector_comparison(self, sector: str = "IT") -> Dict:
        """
        Get comparison across all companies in a sector.
        
        Args:
            sector: 'IT' or 'Banking'
        
        Returns:
            Dict with sector-level metrics
        """
        if sector == "IT":
            tickers = ["INFY", "TCS", "WIPRO", "HCLTECH"]
        elif sector == "Banking":
            tickers = ["HDFCBANK", "ICICIBANK", "SBIN", "KOTAKBANK"]
        else:
            return {}
        
        stock_data = self.get_multiple_stocks(tickers)
        
        # Calculate sector averages
        if not stock_data:
            return {}
        
        prices = [s["current_price"] for s in stock_data.values() if s]
        changes = [s["change_percent"] for s in stock_data.values() if s]
        
        return {
            "sector": sector,
            "companies": stock_data,
            "sector_avg_price": sum(prices) / len(prices) if prices else 0,
            "sector_avg_change": sum(changes) / len(changes) if changes else 0,
            "best_performer": max(stock_data.items(), 
                                  key=lambda x: x[1].get("change_percent", 0))[0] if stock_data else None,
            "worst_performer": min(stock_data.items(), 
                                   key=lambda x: x[1].get("change_percent", 0))[0] if stock_data else None,
            "timestamp": datetime.now().isoformat(),
        }


class MarketMetrics:
    """Calculate technical indicators and market metrics"""
    
    @staticmethod
    def calculate_sma(prices: List[float], period: int = 20) -> Optional[float]:
        """Simple Moving Average"""
        if len(prices) < period:
            return None
        return sum(prices[-period:]) / period
    
    @staticmethod
    def calculate_rsi(prices: List[float], period: int = 14) -> Optional[float]:
        """Relative Strength Index"""
        if len(prices) < period + 1:
            return None
        
        deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        gains = [d for d in deltas if d > 0]
        losses = [-d for d in deltas if d < 0]
        
        avg_gain = sum(gains) / period if period > 0 else 0
        avg_loss = sum(losses) / period if period > 0 else 0
        
        if avg_loss == 0:
            return 100 if avg_gain > 0 else 0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def get_performance_summary(stock_data: Dict) -> str:
        """Generate text summary of stock performance"""
        ticker = stock_data.get("ticker", "")
        price = stock_data.get("current_price", 0)
        change = stock_data.get("change_percent", 0)
        pe = stock_data.get("pe_ratio")
        
        summary = f"{ticker} is trading at ₹{price:.2f}"
        
        if change > 0:
            summary += f" (↑ +{change:.2f}%)"
        elif change < 0:
            summary += f" (↓ {change:.2f}%)"
        else:
            summary += " (→ no change)"
        
        if pe:
            summary += f". P/E ratio: {pe:.2f}"
        
        return summary


# Global fetcher instance
_fetcher = None

def get_market_data(ticker: str) -> Optional[Dict]:
    """Get market data for a single ticker"""
    global _fetcher
    if _fetcher is None:
        _fetcher = MarketDataFetcher()
    return _fetcher.get_stock_data(ticker)


def get_sector_data(sector: str) -> Dict:
    """Get sector-level market data"""
    global _fetcher
    if _fetcher is None:
        _fetcher = MarketDataFetcher()
    return _fetcher.get_sector_comparison(sector)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    fetcher = MarketDataFetcher()
    
    # Example: Get single stock data
    print("\n=== Single Stock Data ===")
    data = fetcher.get_stock_data("INFY")
    if data:
        print(json.dumps(data, indent=2, default=str))
    
    # Example: Get sector comparison
    print("\n=== IT Sector Comparison ===")
    sector = fetcher.get_sector_comparison("IT")
    if sector:
        print(json.dumps(sector, indent=2, default=str))
