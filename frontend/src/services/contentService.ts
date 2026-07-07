import { getJson } from './api'

export async function listArticles(): Promise<{items: any[]; total: number}> {
  return getJson('/api/articles')
}
