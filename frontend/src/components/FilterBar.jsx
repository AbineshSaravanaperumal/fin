import React from 'react'
import { Filter, X } from 'lucide-react'

const FILING_LABELS = {
  annual_report: 'Annual Report',
  quarterly_result: 'Quarterly Result',
  investor_presentation: 'Investor Presentation',
}

export default function FilterBar({ filters, options, onChange, onClear }) {
  const hasAny = Object.values(filters).some(Boolean)

  return (
    <div className="flex flex-wrap items-center gap-2 py-3 border-b border-gray-800">
      <span className="flex items-center gap-1.5 text-xs text-gray-500 uppercase tracking-wider">
        <Filter size={12} /> Filters
      </span>

      {/* Sector */}
      <select
        value={filters.sector || ''}
        onChange={e => onChange({ ...filters, sector: e.target.value || null, ticker: null })}
        className="bg-gray-900 border border-gray-700 text-sm text-gray-300 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-1 focus:ring-indigo-500"
      >
        <option value="">All Sectors</option>
        {(options.sectors || []).map(s => <option key={s}>{s}</option>)}
      </select>

      {/* Ticker */}
      <select
        value={filters.ticker || ''}
        onChange={e => onChange({ ...filters, ticker: e.target.value || null })}
        className="bg-gray-900 border border-gray-700 text-sm text-gray-300 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-1 focus:ring-indigo-500"
      >
        <option value="">All Companies</option>
        {(options.tickers || []).map(t => <option key={t}>{t}</option>)}
      </select>

      {/* Filing type */}
      <select
        value={filters.filing_type || ''}
        onChange={e => onChange({ ...filters, filing_type: e.target.value || null })}
        className="bg-gray-900 border border-gray-700 text-sm text-gray-300 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-1 focus:ring-indigo-500"
      >
        <option value="">All Filing Types</option>
        {(options.filing_types || []).map(f => (
          <option key={f} value={f}>{FILING_LABELS[f] || f}</option>
        ))}
      </select>

      {/* Year */}
      <select
        value={filters.year || ''}
        onChange={e => onChange({ ...filters, year: e.target.value || null })}
        className="bg-gray-900 border border-gray-700 text-sm text-gray-300 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-1 focus:ring-indigo-500"
      >
        <option value="">All Years</option>
        {(options.years || []).map(y => <option key={y}>{y}</option>)}
      </select>

      {hasAny && (
        <button
          onClick={onClear}
          className="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-300 transition-colors ml-1"
        >
          <X size={12} /> Clear
        </button>
      )}
    </div>
  )
}
