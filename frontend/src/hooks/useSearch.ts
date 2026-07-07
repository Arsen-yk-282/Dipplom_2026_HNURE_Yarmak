import { useState } from 'react'
import type { SearchResponse, SearchResult } from '../types/api'
import { searchArticles } from '../services/searchService'

export default function useSearch() {
  const [results, setResults] = useState<SearchResult[]>([])
  const [lastQuery, setLastQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function runSearch(query: string) {
    setLoading(true)
    setError(null)
    try {
      const data: SearchResponse = await searchArticles(query)
      setLastQuery(data.query)
      setResults(data.results)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error')
    } finally {
      setLoading(false)
    }
  }

  return { results, setResults, lastQuery, loading, error, runSearch }
}
