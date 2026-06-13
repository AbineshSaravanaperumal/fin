const BASE = import.meta.env.VITE_API_URL || ''

async function apiFetch(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'API error')
  }
  return res.json()
}

export const api = {
  // Historical/RAG endpoints
  query: (body)        => apiFetch('/api/query',   { method: 'POST', body: JSON.stringify(body) }),
  summary: (body)      => apiFetch('/api/summary', { method: 'POST', body: JSON.stringify(body) }),
  filters: ()          => apiFetch('/api/filters'),
  health: ()           => apiFetch('/api/health'),
  
  // Real-time market endpoints (NEW)
  marketData: (ticker) => apiFetch(`/api/market/market-data/${ticker.toUpperCase()}`),
  sectorData: (sector) => apiFetch(`/api/market/market-data/sector/${sector}`),
  news: (company, limit = 5) => apiFetch(`/api/market/news/${company}?limit=${limit}`),
  marketSummary: () => apiFetch('/api/market/market-summary'),
  marketAlert: (ticker, threshold = 5) => apiFetch(`/api/market/market-alert/${ticker}?price_change_threshold=${threshold}`),
}
