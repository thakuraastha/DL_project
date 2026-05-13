import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const POPULAR_MONUMENTS = [
  'Taj Mahal', 'Red Fort', 'Qutub Minar', 'India Gate', 'Chittorgarh Fort',
  'Mehrangarh Fort', 'Amber Fort', 'Mysore Palace', 'Hampi', 'Konark Sun Temple',
  'Meenakshi Temple', 'Ajanta Caves', 'Ellora Caves', 'Sanchi Stupa',
  'Gateway of India', 'Hawa Mahal', 'Fatehpur Sikri', "Humayun's Tomb",
  'Khajuraho Temples', 'Mahabalipuram', 'Gwalior Fort', 'Kumbhalgarh Fort',
]

const CATEGORY_CONFIG = {
  construction: { color: 'var(--gold)',    bg: 'rgba(212,175,55,0.12)',  border: 'rgba(212,175,55,0.35)',  icon: '🏗️', label: 'Construction' },
  battle:       { color: '#F08080',        bg: 'rgba(240,128,128,0.12)', border: 'rgba(240,128,128,0.35)', icon: '⚔️', label: 'Battle' },
  renovation:   { color: 'var(--teal-lt)', bg: 'rgba(42,157,143,0.12)',  border: 'rgba(42,157,143,0.35)',  icon: '🔨', label: 'Renovation' },
  discovery:    { color: 'var(--amber)',   bg: 'rgba(232,160,32,0.12)',  border: 'rgba(232,160,32,0.35)',  icon: '🔍', label: 'Discovery' },
  recognition:  { color: '#74C69D',        bg: 'rgba(116,198,157,0.12)', border: 'rgba(116,198,157,0.35)', icon: '🏆', label: 'Recognition' },
  cultural:     { color: '#C084FC',        bg: 'rgba(192,132,252,0.12)', border: 'rgba(192,132,252,0.35)', icon: '🎭', label: 'Cultural' },
}

function TimelineEvent({ event, index, isLast }) {
  const [expanded, setExpanded] = useState(false)
  const cfg = CATEGORY_CONFIG[event.category] || CATEGORY_CONFIG.cultural

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.07 }}
      className="relative flex gap-4 pb-6"
    >
      {/* Left: timeline dot + line */}
      <div className="flex flex-col items-center flex-shrink-0">
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ delay: index * 0.07, type: 'spring', stiffness: 200 }}
          className="w-10 h-10 rounded-full flex items-center justify-center text-lg z-10 flex-shrink-0"
          style={{
            background: `linear-gradient(135deg, ${cfg.color}30, ${cfg.color}10)`,
            border: `2px solid ${cfg.color}`,
            boxShadow: `0 0 12px ${cfg.color}30`,
          }}>
          {cfg.icon}
        </motion.div>
        {!isLast && (
          <div className="w-0.5 flex-1 mt-1 rounded-full"
            style={{ background: 'linear-gradient(180deg, rgba(212,175,55,0.3), rgba(212,175,55,0.05))', minHeight: '24px' }} />
        )}
      </div>

      {/* Right: content card */}
      <div className="flex-1 min-w-0 pb-2">
        <motion.div
          onClick={() => setExpanded(!expanded)}
          className="cursor-pointer rounded-xl p-4 transition-all duration-300 hover:scale-[1.01]"
          style={{
            background: expanded ? cfg.bg : 'rgba(26,31,58,0.8)',
            border: `1px solid ${expanded ? cfg.border : 'rgba(212,175,55,0.12)'}`,
          }}>
          <div className="flex items-center gap-2 mb-2">
            <span className="text-xs font-bold uppercase tracking-widest px-2 py-0.5 rounded-full"
              style={{ background: cfg.bg, border: `1px solid ${cfg.border}`, color: cfg.color }}>
              {cfg.icon} {cfg.label}
            </span>
            <span className="text-xs font-medium ml-auto" style={{ color: 'var(--ivory-dim)' }}>
              {expanded ? '▲' : '▼'}
            </span>
          </div>
          <p className="text-base font-black mb-1" style={{ color: 'var(--gold)' }}>{event.year}</p>
          <p className="text-sm font-bold" style={{ color: 'var(--ivory)' }}>{event.event}</p>
          <AnimatePresence>
            {expanded && (
              <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }}
                className="overflow-hidden mt-3 pt-3 border-t border-[rgba(212,175,55,0.15)]">
                <p className="text-xs font-medium leading-relaxed" style={{ color: 'var(--ivory-muted)' }}>{event.significance}</p>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>
      </div>
    </motion.div>
  )
}

export default function HeritageTimeline() {
  const [monument,     setMonument]     = useState('')
  const [timeline,     setTimeline]     = useState(null)
  const [loading,      setLoading]      = useState(false)
  const [error,        setError]        = useState(null)
  const [showDropdown, setShowDropdown] = useState(false)

  const generateTimeline = async () => {
    if (!monument.trim()) { setError('Please enter a monument name'); return }
    setLoading(true)
    setError(null)
    setTimeline(null)
    try {
      const res = await fetch('http://localhost:8000/heritage-timeline', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ monument_name: monument }),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      setTimeline(data)
    } catch (e) {
      setError(e.message || 'Failed to generate timeline. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      {/* Setup */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="card mb-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-12 h-12 rounded-xl flex items-center justify-center text-2xl"
            style={{ background: 'rgba(212,175,55,0.1)', border: '1px solid rgba(212,175,55,0.3)' }}>
            ⏳
          </div>
          <div>
            <h2 className="text-2xl font-black gradient-gold">Heritage Timeline</h2>
            <p className="text-xs font-medium" style={{ color: 'var(--ivory-muted)' }}>
              Explore the complete historical journey of any monument
            </p>
          </div>
        </div>

        <div className="flex gap-3">
          <div className="relative flex-1">
            <input
              value={monument}
              onChange={e => { setMonument(e.target.value); setShowDropdown(true) }}
              onFocus={() => setShowDropdown(true)}
              onBlur={() => setTimeout(() => setShowDropdown(false), 200)}
              placeholder="Enter monument name…"
              className="input-royal w-full"
            />
            <AnimatePresence>
              {showDropdown && (
                <motion.div
                  initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
                  className="absolute top-full left-0 right-0 mt-1 rounded-xl overflow-hidden z-20 max-h-48 overflow-y-auto"
                  style={{ background: '#1A1F3A', border: '1px solid rgba(212,175,55,0.3)', boxShadow: '0 8px 32px rgba(0,0,0,0.6)' }}>
                  {POPULAR_MONUMENTS.filter(p => !monument || p.toLowerCase().includes(monument.toLowerCase())).map((p, i) => (
                    <button key={i} onMouseDown={() => { setMonument(p); setShowDropdown(false) }}
                      className="w-full text-left px-4 py-2.5 text-sm font-medium transition-colors hover:bg-[rgba(212,175,55,0.1)]"
                      style={{ color: 'var(--ivory-muted)', borderBottom: '1px solid rgba(212,175,55,0.06)' }}>
                      🏛️ {p}
                    </button>
                  ))}
                </motion.div>
              )}
            </AnimatePresence>
          </div>
          <button onClick={generateTimeline} disabled={loading || !monument.trim()}
            className="btn-gold flex-shrink-0 disabled:opacity-40 disabled:cursor-not-allowed">
            {loading ? (
              <span className="flex items-center gap-2">
                <span className="w-4 h-4 border-2 border-[#0D1020] border-t-transparent rounded-full animate-spin" />
                Loading…
              </span>
            ) : '⏳ Generate Timeline'}
          </button>
        </div>

        <AnimatePresence>
          {error && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="mt-3 p-3 rounded-xl text-sm font-semibold text-[#F08080]"
              style={{ background: 'rgba(139,26,26,0.12)', border: '1px solid rgba(178,34,34,0.35)' }}>
              ⚠️ {error}
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>

      {/* Timeline output */}
      <AnimatePresence>
        {timeline && (
          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">

            {/* Header info */}
            <div className="card" style={{ borderColor: 'rgba(212,175,55,0.35)' }}>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-5">
                <div className="md:col-span-2">
                  <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--ivory-dim)' }}>Historical Timeline</p>
                  <h2 className="text-3xl font-black gradient-gold mb-2">{timeline.monument}</h2>
                  <p className="text-sm font-semibold" style={{ color: 'var(--ivory-muted)' }}>
                    {timeline.era}
                  </p>
                </div>
                {timeline.dynasty_info && (
                  <div className="p-4 rounded-xl"
                    style={{ background: 'rgba(212,175,55,0.06)', border: '1px solid rgba(212,175,55,0.2)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--gold)' }}>👑 Dynasty</p>
                    <p className="text-base font-black" style={{ color: 'var(--ivory)' }}>{timeline.dynasty_info.name}</p>
                    <p className="text-xs font-semibold mt-1" style={{ color: 'var(--ivory-dim)' }}>{timeline.dynasty_info.period}</p>
                    <p className="text-xs font-medium mt-1" style={{ color: 'var(--ivory-muted)' }}>{timeline.dynasty_info.known_for}</p>
                  </div>
                )}
              </div>

              {/* Category legend */}
              <div className="flex flex-wrap gap-2 pt-4 border-t border-[rgba(212,175,55,0.1)]">
                <p className="text-xs font-bold uppercase tracking-widest w-full mb-1" style={{ color: 'var(--ivory-dim)' }}>
                  Click any event to expand details
                </p>
                {Object.entries(CATEGORY_CONFIG).map(([key, cfg]) => (
                  <span key={key} className="inline-flex items-center gap-1 text-xs font-semibold px-2 py-1 rounded-full"
                    style={{ background: cfg.bg, border: `1px solid ${cfg.border}`, color: cfg.color }}>
                    {cfg.icon} {cfg.label}
                  </span>
                ))}
              </div>
            </div>

            {/* World context */}
            {timeline.world_context && (
              <div className="card-hover">
                <div className="flex items-start gap-3">
                  <span className="text-2xl flex-shrink-0">🌍</span>
                  <div>
                    <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--teal-lt)' }}>World Context</p>
                    <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--ivory-muted)' }}>{timeline.world_context}</p>
                  </div>
                </div>
              </div>
            )}

            {/* Timeline events */}
            <div className="card-hover">
              <div className="section-header">
                <div className="section-icon" style={{ background: 'rgba(212,175,55,0.1)', border: '1px solid rgba(212,175,55,0.3)' }}>⏳</div>
                <h2 className="text-lg font-bold" style={{ color: 'var(--gold)' }}>
                  Historical Events — {timeline.timeline?.length || 0} Milestones
                </h2>
              </div>

              <div className="space-y-0">
                {timeline.timeline?.map((event, i) => (
                  <TimelineEvent
                    key={i}
                    event={event}
                    index={i}
                    isLast={i === timeline.timeline.length - 1}
                  />
                ))}
              </div>
            </div>

            {/* Legacy */}
            {timeline.legacy && (
              <div className="card-hover" style={{ borderColor: 'rgba(116,198,157,0.3)' }}>
                <div className="flex items-start gap-3">
                  <span className="text-2xl flex-shrink-0">🌟</span>
                  <div>
                    <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: '#74C69D' }}>Legacy & Impact</p>
                    <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--ivory-muted)' }}>{timeline.legacy}</p>
                  </div>
                </div>
              </div>
            )}

            <div className="text-center">
              <button onClick={() => { setTimeline(null); setMonument('') }} className="btn-outline-gold">
                ⏳ Explore Another Monument
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
