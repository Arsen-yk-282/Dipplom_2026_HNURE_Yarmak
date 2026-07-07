export interface SearchResult {
  id: number
  title: string
  text: string
  category: string
  language: string
  url: string
  image_url?: string
  author?: string
  source?: string
  created_at?: string
  likes?: number
  saves?: number
  views?: number
  rating?: number
  rating_count?: number
  comments_count?: number
  score: number | string
}

export interface SearchResponse {
  query: string
  results: SearchResult[]
  total: number
}

export interface CommentItem {
  id: number
  article_id: number
  author: string
  text: string
  created_at: string
  likes?: number
}

export interface ArticleInput {
  title: string
  text: string
  category: string
  language: string
  image_url: string
  url: string
  author: string
}

export interface CommunityStats {
  articles: number
  comments: number
  likes: number
  saves: number
  views: number
  avg_rating: number
}

export interface AIResponse {
  answer?: string
  summary?: string
  model: string
  provider: string
  fallback: boolean
  results_used: number
  error?: string
}
