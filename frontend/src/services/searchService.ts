import { getJson } from './api'
import type { SearchResponse } from '../types/api'

export async function searchArticles(query: string): Promise<SearchResponse> {
  return getJson(`/api/search?q=${encodeURIComponent(query)}`)
}
