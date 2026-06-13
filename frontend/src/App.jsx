import React, { useState, useEffect, useRef } from 'react'
import { Search, FileText, TrendingUp, Database, Loader2, ChevronRight, AlertCircle, BarChart3, Newspaper } from 'lucide-react'
import { api } from './api/client'
import FilterBar from './components/FilterBar'
import ResultCard from './components/ResultCard'
import SummaryView from './components/SummaryView'
import MarketData from './components/MarketData'
import SectorComparison from './components/SectorComparison'
import News from './components/News'

const EXAMPLE_QUERIES = [
  "Compare HDFC Bank and ICICI Bank NIM trends over the last year",
  "What did Infosys management say about AI and digital transformation?",
  "Which IT companies mentioned margin pressure in recent filings?",
  "What is SBI's gross NPA ratio and how has it changed?",
  "Compare revenue growth of Wipro and HCL Technologies",
  "What is HDFC Bank's CASA ratio and deposit growth?",
]

export default function App() {
  const [tab, setTab] = useState('query')
  const [question, setQuestion] = useState('')
  const [filters, setFilters] = useState({})
  const [filterOptions, setFilterOptions] = useState({})
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [dbStats, setDbStats] = useState(null)
  const inputRef = useRef(null)

  useEffect(() => {
    api.filters().then(setFilterOptions).catch(() => {})
    api.health().then(setDbStats).catch(() => {})
  }, [])

  const handleQuery = async (q = question) => {
    if (!q.trim()) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const data = await api.query({ question: q, ...filters, top_k: 8 })
      setResult(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const handleExampleClick = (q) => {
    setQuestion(q)
    handleQuery(q)
  }

  return (
    <div className="min-h-screen bg-gray-950">
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-950/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-4xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center">
              <TrendingUp size={16} className="text-white" />
            </div>
            <div>
              <h1 className="text-sm font-semibold text-white">FinSight India</h1>
              <p className="text-xs text-gray-500">IT & Banking Intelligence Engine</p>
            </div>
          </div>
          {dbStats && (
            <div className="flex items-center gap-1.5 text-xs text-gray-600">
              <Database size={11} />
              <span>{dbStats.db_chunks?.toLocaleString() || 0} vectors indexed</span>
            </div>
          )}
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 py-6 space-y-5">
        {/* Tabs */}
        <div className="flex gap-1 bg-gray-900 border border-gray-800 rounded-xl p-1 w-full overflow-x-auto">
          {[
            { id: 'query',   icon: Search,            label: 'Query' },
            { id: 'summary', icon: FileText,          label: 'Company Brief' },
            { id: 'market',  icon: TrendingUp,        label: 'Market Data' },
            { id: 'sector',  icon: BarChart3,         label: 'Sector' },
            { id: 'news',    icon: Newspaper,         label: 'News' },
          ].map(({ id, icon: Icon, label }) => (
            <button
              key={id}
              onClick={() => setTab(id)}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all whitespace-nowrap ${
                tab === id
                  ? 'bg-indigo-600 text-white'
                  : 'text-gray-500 hover:text-gray-300'
              }`}
            >
              <Icon size={14} />
              {label}
            </button>
          ))}
        </div>

        {tab === 'query' && (
          <>
            {/* Search box */}
            <div className="bg-gray-900 border border-gray-800 rounded-2xl overflow-hidden focus-within:ring-2 focus-within:ring-indigo-500/50 transition-all">
              <FilterBar
                filters={filters}
                options={filterOptions}
                onChange={setFilters}
                onClear={() => setFilters({})}
              />
              <div className="flex items-start gap-3 p-4">
                <Search size={18} className="text-gray-600 mt-0.5 shrink-0" />
                <textarea
                  ref={inputRef}
                  value={question}
                  onChange={e => setQuestion(e.target.value)}
                  onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleQuery() } }}
                  placeholder="Ask anything about Nifty IT and Banking companies..."
                  rows={2}
                  className="flex-1 bg-transparent text-gray-200 text-sm placeholder-gray-600 resize-none focus:outline-none leading-relaxed"
                />
                <button
                  onClick={() => handleQuery()}
                  disabled={loading || !question.trim()}
                  className="flex items-center gap-1.5 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 text-white text-sm font-medium px-4 py-2 rounded-xl transition-colors shrink-0"
                >
                  {loading ? <Loader2 size={14} className="animate-spin" /> : <ChevronRight size={14} />}
                  {loading ? 'Searching' : 'Ask'}
                </button>
              </div>
            </div>

            {/* Example queries */}
            {!result && !loading && (
              <div>
                <p className="text-xs text-gray-600 uppercase tracking-wider mb-3">Example queries</p>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {EXAMPLE_QUERIES.map((q, i) => (
                    <button
                      key={i}
                      onClick={() => handleExampleClick(q)}
                      className="text-left text-sm text-gray-500 hover:text-gray-300 bg-gray-900 hover:bg-gray-800 border border-gray-800 rounded-xl px-4 py-3 transition-all"
                    >
                      {q}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Loading skeleton */}
            {loading && (
              <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 space-y-3 animate-pulse">
                <div className="h-3 bg-gray-800 rounded w-3/4" />
                <div className="h-3 bg-gray-800 rounded w-full" />
                <div className="h-3 bg-gray-800 rounded w-5/6" />
                <div className="h-3 bg-gray-800 rounded w-2/3" />
              </div>
            )}

            {/* Error */}
            {error && (
              <div className="flex items-start gap-3 bg-red-950/40 border border-red-800/50 text-red-400 text-sm rounded-xl p-4">
                <AlertCircle size={16} className="shrink-0 mt-0.5" />
                <span>{error}</span>
              </div>
            )}

            {/* Result */}
            {result && <ResultCard result={result} />}
          </>
        )}

        {tab === 'summary' && <SummaryView />}

        {tab === 'market' && (
          <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6">
            <h2 className="text-lg font-semibold text-white mb-6">Live Market Data</h2>
            <MarketData />
          </div>
        )}

        {tab === 'sector' && (
          <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6">
            <h2 className="text-lg font-semibold text-white mb-6">Sector Analysis</h2>
            <SectorComparison />
          </div>
        )}

        {tab === 'news' && (
          <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6">
            <h2 className="text-lg font-semibold text-white mb-6">Financial News</h2>
            <News />
          </div>
        )}
      </main>
    </div>
  )
}
