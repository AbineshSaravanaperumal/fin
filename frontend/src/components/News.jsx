import React, { useState, useEffect } from 'react'
import { Newspaper, AlertCircle, Loader2, Smile, Meh, Frown } from 'lucide-react'
import { api } from '../api/client'

export default function NewsComponent() {
  const [newsData, setNewsData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [selectedCompany, setSelectedCompany] = useState('Infosys')
  const [newsLimit, setNewsLimit] = useState(5)

  const companies = ['Infosys', 'TCS', 'Wipro', 'HDFC Bank', 'ICICI Bank', 'SBI', 'Kotak Bank']

  useEffect(() => {
    fetchNews(selectedCompany)
  }, [selectedCompany, newsLimit])

  const fetchNews = async (company) => {
    setLoading(true)
    setError(null)
    try {
      const data = await api.news(company, newsLimit)
      setNewsData(data)
    } catch (err) {
      setError(err.message || 'Failed to fetch news')
    } finally {
      setLoading(false)
    }
  }

  const getSentimentIcon = (sentiment) => {
    switch (sentiment?.toLowerCase()) {
      case 'positive':
        return <Smile className="w-5 h-5 text-green-500" />
      case 'negative':
        return <Frown className="w-5 h-5 text-red-500" />
      default:
        return <Meh className="w-5 h-5 text-gray-500" />
    }
  }

  return (
    <div className="space-y-6">
      {/* Company & Limit Selector */}
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Company</label>
          <select
            value={selectedCompany}
            onChange={(e) => setSelectedCompany(e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {companies.map(company => (
              <option key={company} value={company}>{company}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Number of Articles: {newsLimit}
          </label>
          <input
            type="range"
            min="1"
            max="20"
            value={newsLimit}
            onChange={(e) => setNewsLimit(parseInt(e.target.value))}
            className="w-full"
          />
        </div>
      </div>

      {loading && (
        <div className="flex items-center justify-center py-12">
          <Loader2 className="w-8 h-8 text-blue-500 animate-spin" />
          <span className="ml-2 text-gray-600">Fetching latest news...</span>
        </div>
      )}

      {error && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-semibold text-yellow-800">News Service</h3>
            <p className="text-yellow-700 text-sm">
              {error.includes('NewsAPI') ? 
                'NewsAPI integration requires a free API key. Configure it for full news access.' :
                error
              }
            </p>
          </div>
        </div>
      )}

      {newsData && (
        <div className="space-y-4">
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <p className="text-sm text-blue-800">
              <span className="font-semibold">{newsData.total} articles</span> found for{' '}
              <span className="font-semibold">{newsData.company}</span>
            </p>
          </div>

          {newsData.articles && newsData.articles.length > 0 ? (
            <div className="space-y-3">
              {newsData.articles.map((article, idx) => (
                <a
                  key={idx}
                  href={article.url || '#'}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="block bg-white rounded-lg p-4 border border-gray-200 hover:border-blue-400 hover:shadow-md transition"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      <h4 className="font-semibold text-gray-900 mb-2 text-sm leading-snug">
                        {article.title}
                      </h4>

                      {article.description && (
                        <p className="text-sm text-gray-600 line-clamp-2 mb-2">
                          {article.description}
                        </p>
                      )}

                      <div className="flex items-center gap-2 text-xs text-gray-500">
                        <span>{article.source}</span>
                        {article.published_at && (
                          <>
                            <span>•</span>
                            <span>{new Date(article.published_at).toLocaleDateString()}</span>
                          </>
                        )}
                      </div>
                    </div>

                    {article.sentiment && (
                      <div className="flex-shrink-0">
                        {getSentimentIcon(article.sentiment)}
                      </div>
                    )}
                  </div>
                </a>
              ))}
            </div>
          ) : (
            <div className="text-center py-12 text-gray-500">
              <Newspaper className="w-12 h-12 mx-auto mb-2 opacity-50" />
              <p>No articles found</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
