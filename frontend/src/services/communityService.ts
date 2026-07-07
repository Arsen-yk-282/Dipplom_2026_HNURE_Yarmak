import { getJson } from './api'
import type { ArticleInput, CommentItem, CommunityStats, SearchResult } from '../types/api'

export async function listCommunityArticles(): Promise<{ items: SearchResult[]; total: number }> {
  return getJson('/api/community/articles')
}

export async function createArticle(payload: ArticleInput): Promise<SearchResult> {
  return getJson('/api/community/articles', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function deleteArticle(articleId: number): Promise<{ ok: boolean }> {
  return getJson(`/api/community/articles/${articleId}`, {
    method: 'DELETE',
    headers: { 'Content-Type': 'application/json', 'X-Admin': 'true' },
  })
}

export async function likeArticle(articleId: number): Promise<{ id: number; likes: number }> {
  return getJson(`/api/community/articles/${articleId}/like`, { method: 'POST' })
}

export async function saveArticle(articleId: number): Promise<{ id: number; saves: number }> {
  return getJson(`/api/community/articles/${articleId}/save`, { method: 'POST' })
}

export async function rateArticle(articleId: number, rating: number): Promise<{ id: number; rating: number; rating_count: number }> {
  return getJson(`/api/community/articles/${articleId}/rate`, {
    method: 'POST',
    body: JSON.stringify({ rating }),
  })
}

export async function listComments(articleId: number): Promise<{ items: CommentItem[] }> {
  return getJson(`/api/community/articles/${articleId}/comments`)
}

export async function addComment(articleId: number, author: string, text: string): Promise<CommentItem> {
  return getJson(`/api/community/articles/${articleId}/comments`, {
    method: 'POST',
    body: JSON.stringify({ author, text }),
  })
}

export async function likeComment(commentId: number): Promise<{ id: number; likes: number }> {
  return getJson(`/api/community/comments/${commentId}/like`, { method: 'POST' })
}

export async function deleteComment(commentId: number): Promise<{ ok: boolean }> {
  return getJson(`/api/community/comments/${commentId}`, {
    method: 'DELETE',
    headers: { 'Content-Type': 'application/json', 'X-Admin': 'true' },
  })
}

export async function getCommunityStats(): Promise<CommunityStats> {
  return getJson('/api/community/stats')
}
