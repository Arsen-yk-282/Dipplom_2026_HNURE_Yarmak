import { FormEvent, useMemo, useState } from 'react'
import useSearch from './hooks/useSearch'
import { askAI, summarizeResults } from './services/aiService'
import {
  addComment,
  createArticle,
  deleteArticle,
  deleteComment,
  getCommunityStats,
  likeArticle,
  likeComment,
  listComments,
  listCommunityArticles,
  rateArticle,
  saveArticle,
} from './services/communityService'
import type { AIResponse, ArticleInput, CommentItem, CommunityStats, SearchResult } from './types/api'

const DEFAULT_QUESTION = 'Сделай краткий вывод по найденным материалам'
const DEFAULT_IMAGE = 'https://images.unsplash.com/photo-1495020689067-958852a7765e?auto=format&fit=crop&w=1200&q=80'

const emptyArticle: ArticleInput = {
  title: '',
  text: '',
  category: 'news',
  language: 'ru',
  image_url: '',
  url: '',
  author: 'Admin',
}

export default function App() {
  const [query, setQuery] = useState('AI search')
  const [question, setQuestion] = useState(DEFAULT_QUESTION)
  const [language, setLanguage] = useState('ru')
  const [aiLoading, setAiLoading] = useState(false)
  const [aiError, setAiError] = useState<string | null>(null)
  const [aiResponse, setAiResponse] = useState<AIResponse | null>(null)
  const [showArticleForm, setShowArticleForm] = useState(false)
  const [articleDraft, setArticleDraft] = useState<ArticleInput>(emptyArticle)
  const [selectedArticle, setSelectedArticle] = useState<SearchResult | null>(null)
  const [likes, setLikes] = useState<Record<number, number>>({})
  const [saves, setSaves] = useState<Record<number, number>>({})
  const [ratings, setRatings] = useState<Record<number, { rating: number; rating_count: number }>>({})
  const [comments, setComments] = useState<Record<number, CommentItem[]>>({})
  const [commentDrafts, setCommentDrafts] = useState<Record<number, string>>({})
  const [authorName, setAuthorName] = useState('Арсен')
  const [role, setRole] = useState<'user' | 'admin'>('admin')
  const [notice, setNotice] = useState<string | null>(null)
  const [stats, setStats] = useState<CommunityStats | null>(null)
  const [sortMode, setSortMode] = useState<'relevance' | 'likes' | 'comments' | 'rating'>('relevance')
  const { results, lastQuery, loading, error, runSearch, setResults } = useSearch()

  const sortedResults = useMemo(() => {
    const items = [...results]
    if (sortMode === 'likes') return items.sort((a, b) => (likes[b.id] ?? b.likes ?? 0) - (likes[a.id] ?? a.likes ?? 0))
    if (sortMode === 'comments') return items.sort((a, b) => (b.comments_count ?? 0) - (a.comments_count ?? 0))
    if (sortMode === 'rating') return items.sort((a, b) => (ratings[b.id]?.rating ?? b.rating ?? 0) - (ratings[a.id]?.rating ?? a.rating ?? 0))
    return items
  }, [results, sortMode, likes, ratings])

  const topResult = useMemo(() => sortedResults[0], [sortedResults])
  const totalLikes = results.reduce((sum, item) => sum + (likes[item.id] ?? item.likes ?? 0), 0)
  const totalComments = results.reduce((sum, item) => sum + (item.comments_count ?? comments[item.id]?.length ?? 0), 0)

  function syncArticle(id: number, patch: Partial<SearchResult>) {
    setResults(results.map((r) => (r.id === id ? { ...r, ...patch } : r)))
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    setAiResponse(null)
    setAiError(null)
    runSearch(query)
  }

  async function onLoadCommunity() {
    try {
      const data = await listCommunityArticles()
      setResults(data.items)
      setNotice('Загружены все статьи сообщества.')
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Не удалось загрузить статьи')
    }
  }

  async function onLoadStats() {
    try {
      const data = await getCommunityStats()
      setStats(data)
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Не удалось загрузить статистику')
    }
  }

  async function onCreateArticle(event: FormEvent) {
    event.preventDefault()
    setNotice(null)
    const payload = {
      ...articleDraft,
      image_url: articleDraft.image_url.trim() || DEFAULT_IMAGE,
      author: articleDraft.author.trim() || authorName || 'Admin',
    }
    try {
      const article = await createArticle(payload)
      setResults([article, ...results])
      setArticleDraft(emptyArticle)
      setShowArticleForm(false)
      setNotice('Статья опубликована. Теперь её можно сохранять, оценивать, лайкать и обсуждать.')
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Не удалось добавить статью')
    }
  }

  async function onLike(item: SearchResult) {
    try {
      const data = await likeArticle(item.id)
      setLikes((prev) => ({ ...prev, [item.id]: data.likes }))
      syncArticle(item.id, { likes: data.likes })
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Не удалось поставить лайк')
    }
  }

  async function onSave(item: SearchResult) {
    try {
      const data = await saveArticle(item.id)
      setSaves((prev) => ({ ...prev, [item.id]: data.saves }))
      syncArticle(item.id, { saves: data.saves })
      setNotice('Материал сохранён в избранное.')
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Не удалось сохранить')
    }
  }

  async function onRate(item: SearchResult, rating: number) {
    try {
      const data = await rateArticle(item.id, rating)
      setRatings((prev) => ({ ...prev, [item.id]: { rating: data.rating, rating_count: data.rating_count } }))
      syncArticle(item.id, { rating: data.rating, rating_count: data.rating_count })
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Не удалось оценить статью')
    }
  }

  async function loadArticleComments(item: SearchResult) {
    setSelectedArticle(selectedArticle?.id === item.id ? null : item)
    if (selectedArticle?.id === item.id) return
    try {
      const data = await listComments(item.id)
      setComments((prev) => ({ ...prev, [item.id]: data.items }))
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Не удалось загрузить комментарии')
    }
  }

  async function onAddComment(item: SearchResult) {
    const text = (commentDrafts[item.id] || '').trim()
    if (!text) return
    try {
      const comment = await addComment(item.id, authorName || 'Гость', text)
      setComments((prev) => ({ ...prev, [item.id]: [...(prev[item.id] || []), comment] }))
      setCommentDrafts((prev) => ({ ...prev, [item.id]: '' }))
      syncArticle(item.id, { comments_count: (item.comments_count || 0) + 1 })
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Не удалось добавить комментарий')
    }
  }

  async function onLikeComment(item: SearchResult, comment: CommentItem) {
    try {
      const data = await likeComment(comment.id)
      setComments((prev) => ({
        ...prev,
        [item.id]: (prev[item.id] || []).map((c) => (c.id === comment.id ? { ...c, likes: data.likes } : c)),
      }))
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Не удалось лайкнуть комментарий')
    }
  }

  async function onDeleteComment(item: SearchResult, commentId: number) {
    try {
      await deleteComment(commentId)
      setComments((prev) => ({ ...prev, [item.id]: (prev[item.id] || []).filter((c) => c.id !== commentId) }))
      syncArticle(item.id, { comments_count: Math.max(0, (item.comments_count || 1) - 1) })
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Удалять комментарии может только admin')
    }
  }

  async function onDeleteArticle(item: SearchResult) {
    if (role !== 'admin') {
      setNotice('Удалять статьи может только admin.')
      return
    }
    try {
      await deleteArticle(item.id)
      setResults(results.filter((r) => r.id !== item.id))
      setNotice('Статья удалена администратором.')
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Не удалось удалить статью')
    }
  }

  async function onSummarize() {
    if (!results.length) return
    setAiLoading(true)
    setAiError(null)
    try {
      const data = await summarizeResults(lastQuery || query, results, language)
      setAiResponse(data)
    } catch (err) {
      setAiError(err instanceof Error ? err.message : 'Unknown AI error')
    } finally {
      setAiLoading(false)
    }
  }

  async function onAskAI() {
    if (!question.trim()) return
    setAiLoading(true)
    setAiError(null)
    try {
      const data = await askAI(question, lastQuery || query, results, language)
      setAiResponse(data)
    } catch (err) {
      setAiError(err instanceof Error ? err.message : 'Unknown AI error')
    } finally {
      setAiLoading(false)
    }
  }

  function updateDraft(key: keyof ArticleInput, value: string) {
    setArticleDraft((prev) => ({ ...prev, [key]: value }))
  }

  return (
    <div className="page-shell">
      <section className="hero card glass-card">
        <div>
          <div className="eyebrow">AI Research Community · дипломний проєкт</div>
          <h1>World AI Search</h1>
          <p className="subtitle">
            Платформа для пошуку, AI-аналізу, публікації матеріалів, оцінок, збережень і дискусій.
          </p>
          <div className="hero-actions">
            <button type="button" onClick={() => setShowArticleForm((v) => !v)}>
              {showArticleForm ? 'Скрыть форму' : '+ Добавить статью'}
            </button>
            <button className="secondary" type="button" onClick={() => runSearch('AI search')}>
              Демо-поиск
            </button>
            <button className="secondary" type="button" onClick={onLoadCommunity}>
              Все статьи
            </button>
            <button className="secondary" type="button" onClick={onLoadStats}>
              Статистика
            </button>
          </div>
        </div>
        <div className="hero-panel">
          <div className="metric"><span>Роль</span><strong>{role}</strong></div>
          <div className="metric"><span>Материалов</span><strong>{results.length}</strong></div>
          <div className="metric"><span>Лайков</span><strong>{totalLikes}</strong></div>
          <div className="metric"><span>Комментариев</span><strong>{totalComments}</strong></div>
          <div className="metric wide"><span>Лучшее совпадение</span><strong>{topResult?.title || '—'}</strong></div>
        </div>
      </section>

      {notice && <div className="notice">{notice}</div>}

      <section className="card toolbar-card">
        <div className="toolbar">
          <div>
            <label className="mini-label">Имя пользователя</label>
            <input value={authorName} onChange={(e) => setAuthorName(e.target.value)} placeholder="Ваше имя" />
          </div>
          <div>
            <label className="mini-label">Роль</label>
            <select value={role} onChange={(e) => setRole(e.target.value as 'user' | 'admin')}>
              <option value="user">user</option>
              <option value="admin">admin</option>
            </select>
          </div>
          <div>
            <label className="mini-label">Сортировка</label>
            <select value={sortMode} onChange={(e) => setSortMode(e.target.value as typeof sortMode)}>
              <option value="relevance">релевантность</option>
              <option value="likes">лайки</option>
              <option value="comments">комментарии</option>
              <option value="rating">рейтинг</option>
            </select>
          </div>
        </div>
        {stats && (
          <div className="stats-strip">
            <span>📰 {stats.articles} статей</span>
            <span>💬 {stats.comments} комментариев</span>
            <span>❤️ {stats.likes} лайков</span>
            <span>🔖 {stats.saves} сохранений</span>
            <span>👁️ {stats.views} просмотров</span>
            <span>⭐ {stats.avg_rating} средний рейтинг</span>
          </div>
        )}
      </section>

      {showArticleForm && (
        <section className="card article-form-card">
          <div className="section-heading">
            <div>
              <h2>Добавить свою статью</h2>
              <p className="muted">Для диплома это модуль user-generated content: текст, источник, фото, автор и категория.</p>
            </div>
          </div>
          <form onSubmit={onCreateArticle} className="article-form">
            <input value={articleDraft.title} onChange={(e) => updateDraft('title', e.target.value)} placeholder="Заголовок статьи" required />
            <input value={articleDraft.image_url} onChange={(e) => updateDraft('image_url', e.target.value)} placeholder="URL картинки, например https://...jpg" />
            <textarea value={articleDraft.text} onChange={(e) => updateDraft('text', e.target.value)} placeholder="Текст / описание статьи" required />
            <div className="form-grid">
              <input value={articleDraft.category} onChange={(e) => updateDraft('category', e.target.value)} placeholder="Категория" />
              <select value={articleDraft.language} onChange={(e) => updateDraft('language', e.target.value)}>
                <option value="ru">Русский</option>
                <option value="uk">Українська</option>
                <option value="en">English</option>
                <option value="cs">Čeština</option>
              </select>
              <input value={articleDraft.url} onChange={(e) => updateDraft('url', e.target.value)} placeholder="Ссылка на источник" />
              <input value={articleDraft.author} onChange={(e) => updateDraft('author', e.target.value)} placeholder="Автор" />
            </div>
            <button type="submit">Опубликовать</button>
          </form>
        </section>
      )}

      <div className="main-grid">
        <main>
          <section className="card search-card">
            <div className="section-heading">
              <div>
                <h2>Поиск</h2>
                <p className="muted">Ищи добавленные статьи и локальные материалы; затем используй AI для анализа.</p>
              </div>
            </div>
            <form onSubmit={onSubmit} className="search-row">
              <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Например: Japan, AI, Flask, React" />
              <button type="submit" disabled={loading}>{loading ? 'Поиск...' : 'Искать'}</button>
            </form>
            {error && <p className="error">Ошибка поиска: {error}</p>}
          </section>

          <section className="card">
            <div className="section-heading">
              <div>
                <h2>Материалы</h2>
                <p className="muted">Фото, оценки, лайки, сохранения, обсуждения и модерация.</p>
              </div>
            </div>
            {sortedResults.length === 0 ? (
              <div className="empty-state">Пока ничего нет. Выполни поиск или добавь свою статью.</div>
            ) : (
              <div className="article-list">
                {sortedResults.map((item) => {
                  const currentRating = ratings[item.id]?.rating ?? item.rating ?? 0
                  const currentRatingCount = ratings[item.id]?.rating_count ?? item.rating_count ?? 0
                  return (
                    <article key={item.id} className="article-card">
                      <img className="article-image" src={item.image_url || DEFAULT_IMAGE} alt="" onError={(e) => { e.currentTarget.src = DEFAULT_IMAGE }} />
                      <div className="article-content">
                        <div className="article-meta">
                          <span>{item.category}</span>
                          <span>{item.language}</span>
                          {item.source && <span>{item.source}</span>}
                          {item.author && <span>by {item.author}</span>}
                        </div>
                        <h3>{item.title}</h3>
                        <p>{item.text}</p>

                        <div className="rating-row">
                          <span className="rating-label">Оценка: ⭐ {currentRating || '—'} ({currentRatingCount})</span>
                          {[1, 2, 3, 4, 5].map((star) => (
                            <button key={star} className="star-button" type="button" onClick={() => onRate(item, star)}>★{star}</button>
                          ))}
                        </div>

                        <div className="article-footer">
                          <button className="ghost" type="button" onClick={() => onLike(item)}>👍 {likes[item.id] ?? item.likes ?? 0}</button>
                          <button className="ghost" type="button" onClick={() => onSave(item)}>🔖 {saves[item.id] ?? item.saves ?? 0}</button>
                          <button className="ghost" type="button" onClick={() => loadArticleComments(item)}>💬 {item.comments_count ?? comments[item.id]?.length ?? 0}</button>
                          {item.url && <a className="ghost link-button" href={item.url} target="_blank" rel="noreferrer">Источник</a>}
                          {role === 'admin' && <button className="danger" type="button" onClick={() => onDeleteArticle(item)}>Удалить</button>}
                          <span className="score-pill">Score: {item.score ?? 'new'}</span>
                        </div>

                        {selectedArticle?.id === item.id && (
                          <div className="comments-box">
                            <div className="comment-author-row">
                              <input value={authorName} onChange={(e) => setAuthorName(e.target.value)} placeholder="Ваше имя" />
                            </div>
                            <div className="comment-compose">
                              <input value={commentDrafts[item.id] || ''} onChange={(e) => setCommentDrafts((prev) => ({ ...prev, [item.id]: e.target.value }))} placeholder="Напиши комментарий..." />
                              <button type="button" onClick={() => onAddComment(item)}>Отправить</button>
                            </div>
                            <div className="comments-list">
                              {(comments[item.id] || []).length === 0 ? (
                                <p className="muted">Комментариев пока нет. Будь первым.</p>
                              ) : (
                                comments[item.id].map((comment) => (
                                  <div key={comment.id} className="comment-item">
                                    <div><strong>{comment.author}</strong> <span>{new Date(comment.created_at).toLocaleString()}</span></div>
                                    <p>{comment.text}</p>
                                    <div className="comment-actions">
                                      <button className="ghost small" type="button" onClick={() => onLikeComment(item, comment)}>👍 {comment.likes ?? 0}</button>
                                      {role === 'admin' && <button className="text-button" type="button" onClick={() => onDeleteComment(item, comment.id)}>Удалить как admin</button>}
                                    </div>
                                  </div>
                                ))
                              )}
                            </div>
                          </div>
                        )}
                      </div>
                    </article>
                  )
                })}
              </div>
            )}
          </section>
        </main>

        <aside>
          <section className="card ai-card">
            <h2>AI помощник</h2>
            <div className="row compact-row">
              <select value={language} onChange={(e) => setLanguage(e.target.value)}>
                <option value="ru">Русский</option>
                <option value="uk">Українська</option>
                <option value="en">English</option>
                <option value="cs">Čeština</option>
              </select>
              <button className="secondary" type="button" disabled={!results.length || aiLoading} onClick={onSummarize}>{aiLoading ? 'AI работает...' : 'AI summary'}</button>
            </div>
            <textarea value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Спроси AI о найденных материалах" />
            <button type="button" disabled={aiLoading || !question.trim()} onClick={onAskAI}>{aiLoading ? 'Отправка...' : 'Спросить AI'}</button>
            {aiError && <p className="error">Ошибка AI: {aiError}</p>}
          </section>

          <section className="card ai-answer-card">
            <h2>AI ответ</h2>
            {aiResponse ? (
              <>
                <div className="row badges-row">
                  <span className="badge">model: {aiResponse.model}</span>
                  <span className="badge">provider: {aiResponse.provider}</span>
                  {aiResponse.fallback && <span className="badge">fallback mode</span>}
                </div>
                <pre className="answer">{aiResponse.answer || aiResponse.summary}</pre>
              </>
            ) : (
              <p className="muted">После поиска можно сделать summary или задать вопрос по найденным материалам.</p>
            )}
          </section>

          <section className="card roadmap-card">
            <h2>Для захисту</h2>
            <ul>
              <li>UGC: пользователь добавляет статьи</li>
              <li>Community: лайки, сохранения, оценки, комментарии</li>
              <li>Admin: удаление контента и модерация</li>
              <li>AI/RAG: анализ найденных материалов</li>
            </ul>
          </section>
        </aside>
      </div>
    </div>
  )
}
