import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const CATEGORY_COLORS = {
  Fort:     { color: 'var(--gold)',    bg: 'rgba(212,175,55,0.1)',  border: 'rgba(212,175,55,0.3)',  icon: '🏰' },
  Temple:   { color: 'var(--teal-lt)', bg: 'rgba(42,157,143,0.1)',  border: 'rgba(42,157,143,0.3)',  icon: '🛕' },
  Palace:   { color: '#C084FC',        bg: 'rgba(192,132,252,0.1)', border: 'rgba(192,132,252,0.3)', icon: '🏯' },
  Cave:     { color: 'var(--amber)',   bg: 'rgba(232,160,32,0.1)',  border: 'rgba(232,160,32,0.3)',  icon: '🪨' },
  Stupa:    { color: '#74C69D',        bg: 'rgba(116,198,157,0.1)', border: 'rgba(116,198,157,0.3)', icon: '☸️' },
  Memorial: { color: '#F08080',        bg: 'rgba(240,128,128,0.1)', border: 'rgba(240,128,128,0.3)', icon: '🏛️' },
  Museum:   { color: 'var(--jade-lt)', bg: 'rgba(64,145,108,0.1)',  border: 'rgba(64,145,108,0.3)',  icon: '🏛️' },
}

function getCatConfig(category) {
  if (!category) return { color: 'var(--ivory-muted)', bg: 'rgba(255,255,255,0.05)', border: 'rgba(255,255,255,0.1)', icon: '🏛️' }
  for (const [key, cfg] of Object.entries(CATEGORY_COLORS)) {
    if (category.toLowerCase().includes(key.toLowerCase())) return cfg
  }
  return { color: 'var(--ivory-muted)', bg: 'rgba(255,255,255,0.05)', border: 'rgba(255,255,255,0.1)', icon: '🏛️' }
}

function ResultCard({ result, index }) {
  const cfg = getCatConfig(result.category)
  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.06 }}
      whileHover={{ y: -4, scale: 1.01 }}
      className="rounded-xl p-4 transition-all duration-300 cursor-default"
      style={{
        background: 'linear-gradient(135deg, rgba(26,31,58,0.9), rgba(20,24,48,0.9))',
        border: `1px solid ${cfg.border}`,
        boxShadow: '0 4px 16px rgba(0,0,0,0.3)',
      }}>
      <div className="flex items-start gap-3">
        <div className="w-10 h-10 rounded-xl flex items-center justify-center text-xl flex-shrink-0"
          style={{ background: cfg.bg, border: `1px solid ${cfg.border}` }}>
          {cfg.icon}
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2 mb-1">
            <h3 className="text-base font-black" style={{ color: 'var(--ivory)' }}>{result.name}</h3>
            <div className="flex items-center gap-1.5 flex-shrink-0">
              {result.unesco && (
                <span className="badge-jade text-xs">🏆 UNESCO</span>
              )}
            </div>
          </div>
          <div className="flex flex-wrap gap-2 mb-2">
            <span className="text-xs font-semibold px-2 py-0.5 rounded-full"
              style={{ background: cfg.bg, border: `1px solid ${cfg.border}`, color: cfg.color }}>
              {cfg.icon} {result.category}
            </span>
            {result.location && (
              <span className="text-xs font-medium" style={{ color: 'var(--ivory-dim)' }}>
                📍 {result.location}
              </span>
            )}
            {result.built_year && (
              <span className="text-xs font-medium" style={{ color: 'var(--ivory-dim)' }}>
                📅 {result.built_year}
              </span>
            )}
          </div>
          <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
            {result.brief_description}
          </p>
          {result.match_reason && (
            <p className="text-xs font-semibold mt-2" style={{ color: cfg.color }}>
              🎯 {result.match_reason}
            </p>
          )}
        </div>
      </div>
    </motion.div>
  )
}

export default function MonumentSearch({ onClose }) {
  const [query,   setQuery]   = useState('')
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)
  const inputRef = useRef(null)

  useEffect(() => {
    setTimeout(() => inputRef.current?.focus(), 100)
  }, [])

  const search = async (q) => {
    const searchQuery = q || query
    if (!searchQuery.trim()) return
    setLoading(true)
    setError(null)
    try {
      const res = await fetch('http://localhost:8000/search-monument', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: searchQuery }),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      setResults(data)
    } catch (e) {
      setError(e.message || 'Search failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleKey = (e) => {
    if (e.key === 'Enter') search()
    if (e.key === 'Escape' && onClose) onClose()
  }

  const QUICK_SEARCHES = [
    'UNESCO sites in Rajasthan', 'Mughal architecture', 'Rock-cut caves',
    'Dravidian temples', 'Forts of Rajasthan', 'Buddhist heritage',
  ]

  return (
    <div className="w-full max-w-2xl mx-auto">
      {/* Search input */}
      <div className="flex gap-3 mb-4">
        <div className="relative flex-1">
          <span className="absolute left-3 top-1/2 -translate-y-1/2 text-lg" style={{ color: 'var(--ivory-dim)' }}>🔍</span>
          <input
            ref={inputRef}
            value={query}
            onChange={e => setQuery(e.target.value)}
            onKeyDown={handleKey}
            placeholder="Search monuments, locations, dynasties, styles…"
            className="input-royal w-full pl-10"
          />
        </div>
        <button onClick={() => search()} disabled={loading || !query.trim()}
          className="btn-gold flex-shrink-0 disabled:opacity-40">
          {loading ? (
            <span className="w-4 h-4 border-2 border-[#0D1020] border-t-transparent rounded-full animate-spin" />
          ) : 'Search'}
        </button>
      </div>

      {/* Quick searches */}
      {!results && !loading && (
        <div className="mb-4">
          <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--ivory-dim)' }}>
            Quick Searches
          </p>
          <div className="flex flex-wrap gap-2">
            {QUICK_SEARCHES.map((q, i) => (
              <button key={i} onClick={() => { setQuery(q); search(q) }}
                className="text-xs px-3 py-1.5 rounded-full font-semibold transition-all hover:scale-105"
                style={{ background: 'rgba(26,107,124,0.1)', border: '1px solid rgba(42,157,143,0.25)', color: 'var(--teal-lt)' }}>
                {q}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Error */}
      <AnimatePresence>
        {error && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="mb-4 p-3 rounded-xl text-sm font-semibold text-[#F08080]"
            style={{ background: 'rgba(139,26,26,0.12)', border: '1px solid rgba(178,34,34,0.35)' }}>
            ⚠️ {error}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Loading */}
      {loading && (
        <div className="text-center py-8">
          <div className="w-10 h-10 border-2 border-[rgba(212,175,55,0.2)] border-t-[var(--gold)] rounded-full animate-spin mx-auto mb-3" />
          <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>Searching heritage database…</p>
        </div>
      )}

      {/* Results */}
      <AnimatePresence>
        {results && !loading && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            <div className="flex items-center justify-between mb-3">
              <p className="text-xs font-bold uppercase tracking-widest" style={{ color: 'var(--ivory-dim)' }}>
                {results.total || results.results?.length || 0} Results for "{results.query}"
              </p>
              {results.suggestion && (
                <button onClick={() => { setQuery(results.suggestion); search(results.suggestion) }}
                  className="text-xs font-semibold" style={{ color: 'var(--teal-lt)' }}>
                  Did you mean: {results.suggestion}?
                </button>
              )}
            </div>
            <div className="space-y-3">
              {results.results?.map((r, i) => (
                <ResultCard key={i} result={r} index={i} />
              ))}
              {(!results.results || results.results.length === 0) && (
                <div className="text-center py-8">
                  <p className="text-4xl mb-3">🔍</p>
                  <p className="font-semibold" style={{ color: 'var(--ivory-muted)' }}>No results found</p>
                  <p className="text-sm mt-1" style={{ color: 'var(--ivory-dim)' }}>Try a different search term</p>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
