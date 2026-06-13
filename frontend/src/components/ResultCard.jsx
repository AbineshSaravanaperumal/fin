import React, { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { ChevronDown, ChevronUp, FileText, Cpu } from 'lucide-react'

export default function ResultCard({ result }) {
  const [showChunks, setShowChunks] = useState(false)

  if (!result) return null

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-2xl overflow-hidden">

      {/* Answer header */}
      <div className="flex items-center gap-2 px-5 py-3 border-b border-gray-800 bg-gray-900/60">
        <Cpu size={14} className="text-indigo-400" />
        <span className="text-xs text-gray-500">
          {result.model} · {result.chunk_count} sources searched
        </span>
        {Object.keys(result.filters || {}).map(k => (
          <span key={k} className="text-xs bg-indigo-900/40 text-indigo-300 border border-indigo-800/50 px-2 py-0.5 rounded-full">
            {k}: {result.filters[k]}
          </span>
        ))}
      </div>

      {/* Answer body */}
      <div className="px-5 py-5 prose prose-invert prose-sm max-w-none
                      prose-headings:text-gray-100 prose-headings:font-medium
                      prose-p:text-gray-300 prose-p:leading-relaxed
                      prose-li:text-gray-300 prose-strong:text-gray-100">
        <ReactMarkdown>{result.answer}</ReactMarkdown>
      </div>

      {/* Sources */}
      {result.sources && result.sources.length > 0 && (
        <div className="px-5 pb-4">
          <p className="text-xs text-gray-600 uppercase tracking-wider mb-2">Sources cited</p>
          <div className="flex flex-wrap gap-2">
            {result.sources.map((src, i) => (
              <span key={i} className="flex items-center gap-1.5 text-xs bg-gray-800 text-gray-400 border border-gray-700 rounded-lg px-2.5 py-1">
                <FileText size={10} className="text-emerald-500" />
                {src}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Raw chunks toggle */}
      {result.chunks && result.chunks.length > 0 && (
        <div className="border-t border-gray-800">
          <button
            onClick={() => setShowChunks(!showChunks)}
            className="w-full flex items-center justify-between px-5 py-3 text-xs text-gray-600 hover:text-gray-400 transition-colors"
          >
            <span>View retrieved chunks ({result.chunks.length})</span>
            {showChunks ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </button>

          {showChunks && (
            <div className="px-5 pb-4 space-y-3 max-h-96 overflow-y-auto">
              {result.chunks.map((chunk, i) => (
                <div key={i} className="bg-gray-800/50 border border-gray-700/50 rounded-xl p-3">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs text-indigo-400">{chunk.citation}</span>
                    <span className="text-xs text-gray-600">
                      relevance: {(chunk.relevance * 100).toFixed(0)}%
                    </span>
                  </div>
                  <p className="text-xs text-gray-400 leading-relaxed line-clamp-4">{chunk.text}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
