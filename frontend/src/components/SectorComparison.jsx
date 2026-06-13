import React, { useState, useEffect } from 'react'
import { BarChart, AlertCircle, Loader2, TrendingUp, TrendingDown } from 'lucide-react'
import { api } from '../api/client'

export default function SectorComparison() {
  const [sectorData, setSectorData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [selectedSector, setSelectedSector] = useState('IT')

  useEffect(() => {
    fetchSectorData(selectedSector)
  }, [selectedSector])

  const fetchSectorData = async (sector) => {
    setLoading(true)
    setError(null)
    try {
      const data = await api.sectorData(sector)
      setSectorData(data)
    } catch (err) {
      setError(err.message || 'Failed to fetch sector data')
    } finally {
      setLoading(false)
    }
  }

  const sectors = ['IT', 'Banking']

  return (
    <div className="space-y-6">
      {/* Sector Selector */}
      <div className="flex gap-2">
        {sectors.map(sector => (
          <button
            key={sector}
            onClick={() => setSelectedSector(sector)}
            className={`px-6 py-2 rounded-lg font-medium transition ${
              selectedSector === sector
                ? 'bg-purple-500 text-white'
                : 'bg-gray-200 text-gray-800 hover:bg-gray-300'
            }`}
          >
            {sector}
          </button>
        ))}
      </div>

      {loading && (
        <div className="flex items-center justify-center py-12">
          <Loader2 className="w-8 h-8 text-purple-500 animate-spin" />
          <span className="ml-2 text-gray-600">Loading sector data...</span>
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

      {sectorData && (
        <div className="space-y-6">
          {/* Sector Overview */}
          <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg p-6 border border-purple-200">
            <h3 className="text-lg font-semibold text-purple-900 mb-4">
              {sectorData.sector} Sector Overview
            </h3>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <p className="text-sm text-gray-600">Avg Price</p>
                <p className="text-2xl font-bold text-purple-900">
                  ₹{sectorData.sector_avg_price?.toFixed(0)}
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-600">Avg Change</p>
                <p className={`text-2xl font-bold ${
                  sectorData.sector_avg_change >= 0 ? 'text-green-600' : 'text-red-600'
                }`}>
                  {sectorData.sector_avg_change >= 0 ? '+' : ''}{sectorData.sector_avg_change?.toFixed(2)}%
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-600">Best</p>
                <p className="text-xl font-bold text-green-600">{sectorData.best_performer}</p>
              </div>

              <div>
                <p className="text-sm text-gray-600">Worst</p>
                <p className="text-xl font-bold text-red-600">{sectorData.worst_performer}</p>
              </div>
            </div>
          </div>

          {/* Company Comparison */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Company Comparison</h3>

            <div className="space-y-3">
              {Object.entries(sectorData.companies || {}).map(([ticker, data]) => (
                <div
                  key={ticker}
                  className="bg-white rounded-lg p-4 border border-gray-200 hover:border-purple-300 transition"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <h4 className="font-semibold text-gray-900">{ticker}</h4>
                      <p className="text-sm text-gray-600">
                        Price: ₹{data.current_price?.toFixed(2)}
                      </p>
                    </div>

                    <div className="flex items-center gap-2">
                      {data.change_percent >= 0 ? (
                        <TrendingUp className="w-5 h-5 text-green-500" />
                      ) : (
                        <TrendingDown className="w-5 h-5 text-red-500" />
                      )}
                      <p className={`text-lg font-bold ${
                        data.change_percent >= 0 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {data.change_percent >= 0 ? '+' : ''}{data.change_percent?.toFixed(2)}%
                      </p>
                    </div>
                  </div>

                  {/* Visual Bar */}
                  <div className="mt-3 bg-gray-100 rounded-full h-2 overflow-hidden">
                    <div
                      className={`h-full transition-all ${
                        data.change_percent >= 0 ? 'bg-green-500' : 'bg-red-500'
                      }`}
                      style={{
                        width: `${Math.min(Math.abs(data.change_percent || 0) * 5, 100)}%`
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Last Updated */}
          <p className="text-xs text-gray-500 text-center">
            Last updated: {new Date(sectorData.timestamp).toLocaleTimeString()}
          </p>
        </div>
      )}
    </div>
  )
}
