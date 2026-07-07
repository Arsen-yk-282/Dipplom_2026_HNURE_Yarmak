import { getJson } from './api'
import type { AIResponse, SearchResult } from '../types/api'

export async function summarizeResults(query: string, results: SearchResult[], language: string): Promise<AIResponse> {
  return getJson('/api/ai/summarize', {
    method: 'POST',
    body: JSON.stringify({ query, results, language }),
  })
}

export async function askAI(question: string, query: string, results: SearchResult[], language: string): Promise<AIResponse> {
  return getJson('/api/ai/ask', {
    method: 'POST',
    body: JSON.stringify({ question, query, results, language }),
  })
}
