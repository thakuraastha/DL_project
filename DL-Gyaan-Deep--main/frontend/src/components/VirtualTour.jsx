import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const POPULAR_MONUMENTS = [
  'Taj Mahal', 'Red Fort', 'Qutub Minar', 'India Gate', 'Chittorgarh Fort',
  'Mehrangarh Fort', 'Amber Fort', 'Mysore Palace', 'Hampi', 'Konark Sun Temple',
  'Meenakshi Temple', 'Ajanta Caves', 'Ellora Caves', 'Sanchi Stupa',
  'Gateway of India', 'Hawa Mahal', 'Fatehpur Sikri', "Humayun's Tomb",
  'Khajuraho Temples', 'Mahabalipuram', 'Gwalior Fort', 'Kumbhalgarh Fort',
]

const STYLE_CONFIG = {
  narrative:   { icon: '📖', label: 'Narrative',   desc: 'First-person walk-through',   color: 'var(--gold)',    bg: 'rgba(212,175,55,0.1)',  border: 'rgba(212,175,55,0.3)' },
  documentary: { icon: '🎬', label: 'Documentary', desc: 'Cinematic narration style',   color: 'var(--teal-lt)', bg: 'rgba(42,157,143,0.1)',  border: 'rgba(42,157,143,0.3)' },
  poetic:      { icon: '🌸', label: 'Poetic',      desc: 'Lyrical & evocative prose',   color: '#C084FC',        bg: 'rgba(192,132,252,0.1)', border: 'rgba(192,132,252,0.3)' },
}

const CHAPTER_ICONS = ['🚪', '🏛️', '🔍', '🌅', '💎', '🗿']

function ChapterCard({ chapter, index, isActive, onClick }) {
  const icon = CHAPTER_ICONS[index % CHAPTER_ICONS.length]
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      onClick={onClick}
      className="cursor-pointer rounded-xl overflow-hidden transition-all duration-300"
      style={{
        background: isActive
          ? 'linear-gradient(135deg, rgba(212,175,55,0.12), rgba(26,31,58,0.98))'
          : 'linear-gradient(135deg, rgba(26,31,58,0.9), rgba(20,24,48,0.9))',
        border: `1px solid ${isActive ? 'rgba(212,175,55,0.45)' : 'rgba(212,175,55,0.12)'}`,
        boxShadow: isActive ? '0 4px 24px rgba(0,0,0,0.4), 0 0 16px rgba(212,175,55,0.1)' : 'none',
      }}>
      {/* Chapter header */}
      <div className="flex items-center gap-3 p-4"
        style={{ borderBottom: isActive ? '1px solid rgba(212,175,55,0.15)' : 'none' }}>
        <div className="w-10 h-10 rounded-xl flex items-center justify-center text-xl flex-shrink-0"
          style={{ background: 'rgba(212,175,55,0.1)', border: '1px solid rgba(212,175,55,0.25)' }}>
          {icon}
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-xs font-bold uppercase tracking-widest" style={{ color: 'var(--ivory-dim)' }}>
            Chapter {index + 1}
          </p>
          <h3 className="text-base font-black truncate" style={{ color: isActive ? 'var(--gold)' : 'var(--ivory)' }}>
            {chapter.title}
          </h3>
        </div>
        <span className="text-lg">{isActive ? '▼' : '▶'}</span>
      </div>

      {/* Expanded content */}
      <AnimatePresence>
        {isActive && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.3 }}
            className="overflow-hidden">
            <div className="p-4 space-y-4">
              {/* Main content */}
              <p className="text-sm leading-relaxed font-medium" style={{ color: 'var(--ivory)' }}>
                {chapter.content}
              </p>

              {/* Sensory detail */}
              {chapter.sensory_detail && (
                <div className="p-3 rounded-lg"
                  style={{ background: 'rgba(42,157,143,0.08)', border: '1px solid rgba(42,157,143,0.2)' }}>
                  <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--teal-lt)' }}>
                    👁️ What You Experience
                  </p>
                  <p className="text-sm font-medium italic" style={{ color: 'var(--ivory-muted)' }}>
                    {chapter.sensory_detail}
                  </p>
                </div>
              )}

              {/* Historical note */}
              {chapter.historical_note && (
                <div className="p-3 rounded-lg"
                  style={{ background: 'rgba(212,175,55,0.06)', border: '1px solid rgba(212,175,55,0.15)' }}>
                  <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--gold)' }}>
                    📜 Historical Note
                  </p>
                  <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
                    {chapter.historical_note}
                  </p>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

export default function VirtualTour() {
  const [monument,     setMonument]     = useState('')
  const [style,        setStyle]        = useState('narrative')
  const [story,        setStory]        = useState(null)
  const [loading,      setLoading]      = useState(false)
  const [error,        setError]        = useState(null)
  const [activeChapter,setActiveChapter]= useState(0)
  const [showDropdown, setShowDropdown] = useState(false)

  const generateStory = async () => {
    if (!monument.trim()) { setError('Please enter a monument name'); return }
    setLoading(true)
    setError(null)
    setStory(null)
    setActiveChapter(0)
    try {
      const res = await fetch('http://localhost:8000/monument-story', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ monument_name: monument, style }),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      setStory(data)
    } catch (e) {
      setError(e.message || 'Failed to generate story. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const styleCfg = STYLE_CONFIG[style]

  return (
    <div className="max-w-3xl mx-auto">
      {/* Setup card */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="card mb-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-12 h-12 rounded-xl flex items-center justify-center text-2xl"
            style={{ background: 'rgba(192,132,252,0.12)', border: '1px solid rgba(192,132,252,0.3)' }}>
            🎭
          </div>
          <div>
            <h2 className="text-2xl font-black gradient-gold">Virtual Tour</h2>
            <p className="text-xs font-medium" style={{ color: 'var(--ivory-muted)' }}>
              AI-generated immersive storytelling experience
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-5">
          {/* Monument input */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--gold)' }}>
              Monument
            </label>
            <div className="relative">
              <input
                value={monument}
                onChange={e => { setMonument(e.target.value); setShowDropdown(true) }}
                onFocus={() => setShowDropdown(true)}
                onBlur={() => setTimeout(() => setShowDropdown(false), 200)}
                placeholder="e.g. Taj Mahal…"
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
          </div>

          {/* Style selector */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--ivory-dim)' }}>
              Narration Style
            </label>
            <div className="flex gap-2">
              {Object.entries(STYLE_CONFIG).map(([key, cfg]) => (
                <button key={key} onClick={() => setStyle(key)}
                  className="flex-1 p-2.5 rounded-xl text-center transition-all duration-200 hover:scale-105"
                  style={{
                    background: style === key ? cfg.bg : 'rgba(26,31,58,0.6)',
                    border: `1.5px solid ${style === key ? cfg.border : 'rgba(212,175,55,0.1)'}`,
                  }}>
                  <div className="text-xl mb-0.5">{cfg.icon}</div>
                  <p className="text-xs font-black" style={{ color: style === key ? cfg.color : 'var(--ivory-dim)' }}>{cfg.label}</p>
                </button>
              ))}
            </div>
          </div>
        </div>

        <AnimatePresence>
          {error && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="mb-4 p-3 rounded-xl text-sm font-semibold text-[#F08080]"
              style={{ background: 'rgba(139,26,26,0.12)', border: '1px solid rgba(178,34,34,0.35)' }}>
              ⚠️ {error}
            </motion.div>
          )}
        </AnimatePresence>

        <button onClick={generateStory} disabled={loading || !monument.trim()}
          className="btn-gold w-full disabled:opacity-40 disabled:cursor-not-allowed">
          {loading ? (
            <span className="flex items-center justify-center gap-2">
              <span className="w-4 h-4 border-2 border-[#0D1020] border-t-transparent rounded-full animate-spin" />
              Crafting your tour…
            </span>
          ) : `${styleCfg.icon} Begin Virtual Tour`}
        </button>
      </motion.div>

      {/* Story output */}
      <AnimatePresence>
        {story && (
          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} className="space-y-5">

            {/* Story header */}
            <div className="card" style={{ borderColor: 'rgba(192,132,252,0.3)' }}>
              <div className="flex items-start gap-4 mb-5">
                <div className="w-14 h-14 rounded-xl flex items-center justify-center text-3xl flex-shrink-0"
                  style={{ background: 'rgba(192,132,252,0.1)', border: '1px solid rgba(192,132,252,0.3)' }}>
                  🎭
                </div>
                <div>
                  <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'rgba(192,132,252,0.8)' }}>
                    {STYLE_CONFIG[story.style]?.icon} {STYLE_CONFIG[story.style]?.label} Tour
                  </p>
                  <h2 className="text-2xl font-black gradient-gold">{story.title}</h2>
                  <p className="text-sm font-semibold mt-1" style={{ color: 'var(--ivory-muted)' }}>
                    {story.monument}
                  </p>
                </div>
              </div>

              {/* Opening */}
              <div className="p-5 rounded-xl mb-5"
                style={{ background: 'rgba(192,132,252,0.06)', border: '1px solid rgba(192,132,252,0.2)' }}>
                <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'rgba(192,132,252,0.8)' }}>
                  ✨ Opening
                </p>
                <p className="text-base leading-relaxed font-medium italic" style={{ color: 'var(--ivory)' }}>
                  "{story.opening}"
                </p>
              </div>

              {/* Quick info pills */}
              <div className="flex flex-wrap gap-2">
                {story.visitor_tip && (
                  <div className="flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-semibold"
                    style={{ background: 'rgba(116,198,157,0.08)', border: '1px solid rgba(116,198,157,0.2)', color: '#74C69D' }}>
                    💡 {story.visitor_tip}
                  </div>
                )}
              </div>
            </div>

            {/* Chapters */}
            <div className="card-hover">
              <div className="section-header">
                <div className="section-icon" style={{ background: 'rgba(212,175,55,0.1)', border: '1px solid rgba(212,175,55,0.3)' }}>📖</div>
                <h2 className="text-lg font-bold" style={{ color: 'var(--gold)' }}>
                  Your Journey — {story.chapters?.length || 0} Chapters
                </h2>
              </div>
              <div className="space-y-3">
                {story.chapters?.map((ch, i) => (
                  <ChapterCard
                    key={i}
                    chapter={ch}
                    index={i}
                    isActive={activeChapter === i}
                    onClick={() => setActiveChapter(activeChapter === i ? -1 : i)}
                  />
                ))}
              </div>
            </div>

            {/* Closing + extras */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {story.closing && (
                <div className="card-hover">
                  <p className="text-xs font-bold uppercase tracking-widest mb-3" style={{ color: 'var(--gold)' }}>
                    🌅 Closing Reflection
                  </p>
                  <p className="text-sm leading-relaxed font-medium italic" style={{ color: 'var(--ivory-muted)' }}>
                    "{story.closing}"
                  </p>
                </div>
              )}
              <div className="space-y-3">
                {story.best_photo_spot && (
                  <div className="p-4 rounded-xl"
                    style={{ background: 'rgba(212,175,55,0.06)', border: '1px solid rgba(212,175,55,0.2)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--gold)' }}>📸 Best Photo Spot</p>
                    <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{story.best_photo_spot}</p>
                  </div>
                )}
                {story.hidden_gem && (
                  <div className="p-4 rounded-xl"
                    style={{ background: 'rgba(116,198,157,0.06)', border: '1px solid rgba(116,198,157,0.2)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: '#74C69D' }}>💎 Hidden Gem</p>
                    <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{story.hidden_gem}</p>
                  </div>
                )}
              </div>
            </div>

            {/* Try another */}
            <div className="text-center">
              <button onClick={() => { setStory(null); setMonument('') }} className="btn-outline-gold">
                🎭 Explore Another Monument
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
