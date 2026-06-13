import React, { useState, useEffect } from 'react'
import { TrendingUp, TrendingDown, AlertCircle, Loader2, DollarSign } from 'lucide-react'
import { api } from '../api/client'

export default function MarketDataComponent() {
  const [marketData, setMarketData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [selectedTicker, setSelectedTicker] = useState('INFY')

  const companies = {
    IT: ['INFY', 'TCS', 'WIPRO', 'HCLTECH'],
    Banking: ['HDFCBANK', 'ICICIBANK', 'SBIN', 'KOTAKBANK']
  }

  const allCompanies = Object.values(companies).flat()

  useEffect(() => {
    fetchMarketData(selectedTicker)
  }, [selectedTicker])

  const fetchMarketData = async (ticker) => {
    setLoading(true)
    setError(null)
    try {
      const data = await api.marketData(ticker)
      setMarketData(data)
    } catch (err) {
      setError(err.message || 'Failed to fetch market data')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Ticker Selector */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Select Company
        </label>
        <div className="grid grid-cols-4 gap-2">
          {allCompanies.map(ticker => (
            <button
              key={ticker}
              onClick={() => setSelectedTicker(ticker)}
              className={`px-3 py-2 rounded text-sm font-medium transition ${
                selectedTicker === ticker
                  ? 'bg-blue-500 text-white'
                  : 'bg-gray-200 text-gray-800 hover:bg-gray-300'
              }`}
            >
              {ticker}
            </button>
          ))}
        </div>
      </div>

      {/* Market Data Display */}
      {loading && (
        <div className="flex items-center justify-center py-12">
          <Loader2 className="w-8 h-8 text-blue-500 animate-spin" />
          <span className="ml-2 text-gray-600">Fetching live market data...</span>
        </div>
      )}

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-semibold text-red-800">Error</h3>
            <p className="text-red-700 text-sm">{error}</p>
          </div>
        </div>
      )}

      {marketData && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Price Card */}
          <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg p-6 border border-blue-200">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-blue-900">{marketData.ticker}</h3>
              {marketData.change_percent >= 0 ? (
                <TrendingUp className="w-6 h-6 text-green-500" />
              ) : (
                <TrendingDown className="w-6 h-6 text-red-500" />
              )}
            </div>

            <div className="space-y-4">
              {/* Current Price */}
              <div>
                <p className="text-sm text-gray-600">Current Price</p>
                <p className="text-4xl font-bold text-blue-900">
                  ₹{marketData.current_price?.toFixed(2) || 'N/A'}
                </p>
              </div>

              {/* Change */}
              <div>
                <p className="text-sm text-gray-600">Day Change</p>
                <p className={`text-2xl font-semibold ${
                  marketData.change_percent >= 0 ? 'text-green-600' : 'text-red-600'
                }`}>
                  {marketData.change_percent >= 0 ? '+' : ''}{marketData.change_percent?.toFixed(2)}%
                </p>
              </div>

              {/* Volume */}
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-gray-600">Volume</p>
                  <p className="font-semibold text-gray-900">
                    {(marketData.volume / 1_000_000).toFixed(1)}M
                  </p>
                </div>
                <div>
                  <p className="text-gray-600">P/E Ratio</p>
                  <p className="font-semibold text-gray-900">
                    {marketData.pe_ratio?.toFixed(2) || 'N/A'}
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Range & Metrics Card */}
          <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-lg p-6 border border-green-200">
            <h3 className="text-lg font-semibold text-green-900 mb-4">Price Range & Metrics</h3>

            <div className="space-y-4">
              {/* OHLC */}
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-gray-600">Open</p>
                  <p className="font-semibold text-gray-900">₹{marketData.open?.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-gray-600">Close</p>
                  <p className="font-semibold text-gray-900">₹{marketData.close?.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-gray-600">High</p>
                  <p className="font-semibold text-gray-900">₹{marketData.high?.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-gray-600">Low</p>
                  <p className="font-semibold text-gray-900">₹{marketData.low?.toFixed(2)}</p>
                </div>
              </div>

              <hr className="border-green-300" />

              {/* 52-Week */}
              <div>
                <p className="text-sm text-gray-600 mb-2">52-Week Range</p>
                <div className="space-y-1 text-sm">
                  <p className="flex justify-between">
                    <span className="text-gray-700">High:</span>
                    <span className="font-semibold">₹{marketData['52_week_high']?.toFixed(2) || 'N/A'}</span>
                  </p>
                  <p className="flex justify-between">
                    <span className="text-gray-700">Low:</span>
                    <span className="font-semibold">₹{marketData['52_week_low']?.toFixed(2) || 'N/A'}</span>
                  </p>
                </div>
              </div>

              {/* Dividend Yield */}
              {marketData.dividend_yield && (
                <div>
                  <p className="text-sm text-gray-600">Dividend Yield</p>
                  <p className="font-semibold text-green-700">{(marketData.dividend_yield * 100).toFixed(2)}%</p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Last Updated */}
      {marketData && (
        <p className="text-xs text-gray-500 text-center">
          Last updated: {new Date(marketData.timestamp).toLocaleTimeString()}
        </p>
      )}
    </div>
  )
}
