import React, { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { FileText, Loader2, ChevronDown } from 'lucide-react'
import { api } from '../api/client'

const COMPANIES = {
  INFY: 'Infosys', TCS: 'TCS', WIPRO: 'Wipro', HCLTECH: 'HCL Tech',
  HDFCBANK: 'HDFC Bank', ICICIBANK: 'ICICI Bank', SBIN: 'SBI', KOTAKBANK: 'Kotak Bank'
}

export default function SummaryView() {
  const [ticker, setTicker] = useState('INFY')
  const [filingType, setFilingType] = useState('annual_report')
  const [loading, setLoading] = useState(false)
  const [summary, setSummary] = useState(null)
  const [error, setError] = useState(null)

  const handleGenerate = async () => {
    setLoading(true)
    setError(null)
    setSummary(null)
    try {
      const result = await api.summary({ ticker, filing_type: filingType })
      setSummary(result)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-5">
      <div className="bg-gray-900 border border-gray-800 rounded-2xl p-5">
        <h2 className="text-sm font-medium text-gray-300 mb-4">Generate Company Brief</h2>
        <div className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-gray-500 mb-1.5">Company</label>
            <select
              value={ticker}
              onChange={e => setTicker(e.target.value)}
              className="bg-gray-800 border border-gray-700 text-sm text-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-1 focus:ring-indigo-500"
            >
              {Object.entries(COMPANIES).map(([k, v]) => (
                <option key={k} value={k}>{v}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1.5">Filing Type</label>
            <select
              value={filingType}
              onChange={e => setFilingType(e.target.value)}
              className="bg-gray-800 border border-gray-700 text-sm text-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-1 focus:ring-indigo-500"
            >
              <option value="annual_report">Annual Report</option>
              <option value="quarterly_result">Quarterly Result</option>
            </select>
          </div>
          <button
            onClick={handleGenerate}
            disabled={loading}
            className="flex items-center gap-2 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-sm font-medium px-5 py-2 rounded-lg transition-colors"
          >
            {loading ? <Loader2 size={14} className="animate-spin" /> : <FileText size={14} />}
            {loading ? 'Generating...' : 'Generate Brief'}
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-red-950/40 border border-red-800/50 text-red-400 text-sm rounded-xl p-4">
          {error}
        </div>
      )}

      {summary && (
        <div className="bg-gray-900 border border-gray-800 rounded-2xl overflow-hidden">
          <div className="px-5 py-3 border-b border-gray-800 flex items-center gap-2">
            <FileText size={14} className="text-emerald-400" />
            <span className="text-xs text-gray-400">
              {summary.company_name} · {summary.period} · {summary.filing_type.replace('_', ' ')}
            </span>
          </div>
          <div className="px-5 py-5 prose prose-invert prose-sm max-w-none
                          prose-headings:text-gray-100 prose-headings:font-medium prose-headings:text-sm
                          prose-p:text-gray-300 prose-li:text-gray-300 prose-strong:text-gray-100">
            <ReactMarkdown>{summary.summary}</ReactMarkdown>
          </div>
          {summary.sources_used?.length > 0 && (
            <div className="px-5 pb-4 border-t border-gray-800 pt-3">
              <p className="text-xs text-gray-600 mb-2">Sources</p>
              <div className="flex flex-wrap gap-1.5">
                {summary.sources_used.map((s, i) => (
                  <span key={i} className="text-xs bg-gray-800 text-gray-500 px-2 py-0.5 rounded">{s}</span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
