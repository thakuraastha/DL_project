import { motion, AnimatePresence } from 'framer-motion'
import { useState, lazy, Suspense } from 'react'

const MonumentMap = lazy(() => import('./MonumentMap'))

// ── Helpers ───────────────────────────────────────────────────────────────────

function fmt(sec) {
  if (!sec && sec !== 0) return '0:00'
  return Math.floor(sec / 60) + ':' + String(Math.floor(sec % 60)).padStart(2, '0')
}

function fmtDuration(sec) {
  if (sec < 60) return sec.toFixed(0) + 's'
  return Math.floor(sec / 60) + 'm ' + (sec % 60).toFixed(0) + 's'
}

function confColor(conf) {
  if (conf > 0.7) return { color: '#74C69D', bg: 'rgba(116,198,157,0.12)', border: 'rgba(116,198,157,0.35)', label: 'HIGH' }
  if (conf > 0.5) return { color: 'var(--gold)', bg: 'rgba(212,175,55,0.1)', border: 'rgba(212,175,55,0.35)', label: 'MEDIUM' }
  return { color: '#F08080', bg: 'rgba(240,128,128,0.1)', border: 'rgba(240,128,128,0.35)', label: 'LOW' }
}

const ASPECT_META = {
  architecture: { icon: '🏗️', color: 'var(--teal-lt)',  bg: 'rgba(42,157,143,0.1)',  border: 'rgba(42,157,143,0.3)',  label: 'Architecture' },
  history:      { icon: '📜', color: 'var(--gold)',      bg: 'rgba(212,175,55,0.1)',  border: 'rgba(212,175,55,0.3)',  label: 'History' },
  culture:      { icon: '🎭', color: '#F08080',          bg: 'rgba(240,128,128,0.1)', border: 'rgba(240,128,128,0.3)', label: 'Culture' },
  landscape:    { icon: '🌿', color: 'var(--jade-lt)',   bg: 'rgba(64,145,108,0.1)',  border: 'rgba(64,145,108,0.3)',  label: 'Landscape' },
  detail:       { icon: '🔍', color: 'var(--amber)',     bg: 'rgba(232,160,32,0.1)',  border: 'rgba(232,160,32,0.3)',  label: 'Detail' },
  overview:     { icon: '🌐', color: '#C084FC',          bg: 'rgba(192,132,252,0.1)', border: 'rgba(192,132,252,0.3)', label: 'Overview' },
}

function AspectTag({ aspect }) {
  const m = ASPECT_META[aspect] || ASPECT_META.overview
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-bold"
      style={{ background: m.bg, border: '1px solid ' + m.border, color: m.color }}>
      {m.icon} {m.label}
    </span>
  )
}

function SectionHeader({ icon, title, color = 'var(--gold)', subtitle }) {
  return (
    <div className="mb-6">
      <div className="flex items-center gap-3 pb-3 border-b border-[rgba(212,175,55,0.15)]">
        <div className="w-10 h-10 rounded-xl flex items-center justify-center text-xl flex-shrink-0"
          style={{ background: color + '18', border: '1px solid ' + color + '40' }}>{icon}</div>
        <div>
          <h2 className="text-lg font-bold" style={{ color }}>{title}</h2>
          {subtitle && <p className="text-xs font-medium mt-0.5" style={{ color: 'var(--ivory-dim)' }}>{subtitle}</p>}
        </div>
      </div>
    </div>
  )
}

// ── Journey Stop Card ─────────────────────────────────────────────────────────

function JourneyStop({ stop, index, total, isActive, onClick }) {
  const conf = confColor(stop.confidence || 0)
  const aspect = ASPECT_META[stop.aspect] || ASPECT_META.overview
  const isHighlight = stop.highlight === true

  const dotColors = [
    'linear-gradient(135deg,#D4AF37,#E8A020)',
    'linear-gradient(135deg,#2A9D8F,#1A6B7C)',
    'linear-gradient(135deg,#B22222,#8B1A1A)',
    'linear-gradient(135deg,#40916C,#2D6A4F)',
    'linear-gradient(135deg,#C084FC,#9333EA)',
    'linear-gradient(135deg,#F08080,#DC2626)',
    'linear-gradient(135deg,#E8A020,#D4AF37)',
    'linear-gradient(135deg,#74C69D,#40916C)',
  ]
  const dotBg = dotColors[index % dotColors.length]

  return (
    <motion.div
      initial={{ opacity: 0, x: -30 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.07, type: 'spring', stiffness: 200, damping: 20 }}
      className="relative pl-16 cursor-pointer"
      onClick={onClick}
    >
      {/* Timeline dot */}
      <div className="absolute left-3.5 top-5 w-8 h-8 rounded-full flex items-center justify-center text-sm font-black z-10"
        style={{
          background: dotBg,
          color: '#0D1020',
          boxShadow: isActive ? '0 0 0 3px rgba(212,175,55,0.4), 0 0 16px rgba(212,175,55,0.3)' : '0 2px 8px rgba(0,0,0,0.4)',
          border: '2px solid #0D1020',
          transform: isActive ? 'scale(1.15)' : 'scale(1)',
          transition: 'all 0.3s ease',
        }}>
        {index + 1}
      </div>

      {/* Highlight star */}
      {isHighlight && (
        <div className="absolute left-9 top-2 w-4 h-4 rounded-full flex items-center justify-center text-xs z-20"
          style={{ background: 'var(--gold)', color: '#0D1020', fontSize: '8px' }}>
          ★
        </div>
      )}

      {/* Card */}
      <motion.div
        whileHover={{ y: -2, boxShadow: '0 8px 32px rgba(0,0,0,0.4), 0 0 16px rgba(212,175,55,0.1)' }}
        className="rounded-xl overflow-hidden transition-all duration-300"
        style={{
          background: isActive
            ? 'linear-gradient(135deg, rgba(26,31,58,0.98), rgba(20,24,48,0.98))'
            : 'linear-gradient(135deg, rgba(20,24,48,0.85), rgba(13,16,32,0.85))',
          border: isActive
            ? '1px solid rgba(212,175,55,0.45)'
            : isHighlight
              ? '1px solid rgba(212,175,55,0.25)'
              : '1px solid rgba(212,175,55,0.12)',
          boxShadow: isActive ? '0 4px 24px rgba(0,0,0,0.5), inset 0 1px 0 rgba(212,175,55,0.1)' : 'none',
        }}
      >
        {/* Highlight banner */}
        {isHighlight && (
          <div className="px-4 py-1.5 flex items-center gap-2"
            style={{ background: 'linear-gradient(90deg, rgba(212,175,55,0.15), transparent)', borderBottom: '1px solid rgba(212,175,55,0.2)' }}>
            <span className="text-xs font-black tracking-widest uppercase" style={{ color: 'var(--gold)' }}>★ Key Moment</span>
          </div>
        )}

        <div className="p-4">
          {/* Top row: title + aspect + confidence */}
          <div className="flex items-start justify-between gap-3 mb-3">
            <div className="flex-1 min-w-0">
              <h3 className="text-base font-black leading-tight" style={{ color: 'var(--ivory)' }}>
                {stop.title || stop.monument}
              </h3>
              <p className="text-xs font-semibold mt-1" style={{ color: 'var(--ivory-dim)' }}>
                📍 {stop.location || stop.monument}
              </p>
            </div>
            <div className="flex flex-col items-end gap-1.5 flex-shrink-0">
              <AspectTag aspect={stop.aspect || 'overview'} />
              <span className="text-xs font-bold px-2 py-0.5 rounded-full"
                style={{ background: conf.bg, border: '1px solid ' + conf.border, color: conf.color }}>
                {conf.label}
              </span>
            </div>
          </div>

          {/* Description */}
          {stop.description && (
            <p className="text-sm font-medium leading-relaxed mb-3"
              style={{ color: 'var(--ivory-muted)' }}>
              {stop.description}
            </p>
          )}

          {/* Confidence bar */}
          <div className="mb-3">
            <div className="flex justify-between items-center mb-1">
              <span className="text-xs font-semibold" style={{ color: 'var(--ivory-dim)' }}>Detection Confidence</span>
              <span className="text-xs font-black" style={{ color: conf.color }}>
                {((stop.confidence || 0) * 100).toFixed(0)}%
              </span>
            </div>
            <div className="h-1.5 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.06)' }}>
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: ((stop.confidence || 0) * 100) + '%' }}
                transition={{ delay: index * 0.07 + 0.3, duration: 0.8, ease: 'easeOut' }}
                className="h-full rounded-full"
                style={{ background: 'linear-gradient(90deg,' + conf.color + '80,' + conf.color + ')' }}
              />
            </div>
          </div>

          {/* Time + duration chips */}
          <div className="flex flex-wrap gap-2">
            {[
              { icon: '▶', label: 'Start', value: fmt(stop.start_time), color: 'var(--teal-lt)', bg: 'rgba(42,157,143,0.1)', border: 'rgba(42,157,143,0.25)' },
              { icon: '⏹', label: 'End',   value: fmt(stop.end_time),   color: '#F08080',        bg: 'rgba(240,128,128,0.1)', border: 'rgba(240,128,128,0.25)' },
              { icon: '⏱', label: 'Duration', value: fmtDuration(stop.duration || 0), color: 'var(--amber)', bg: 'rgba(232,160,32,0.1)', border: 'rgba(232,160,32,0.25)' },
              { icon: '🎞', label: 'Frames', value: (stop.frames_count || 1) + ' frames', color: 'var(--ivory-muted)', bg: 'rgba(255,255,255,0.04)', border: 'rgba(255,255,255,0.1)' },
            ].map((chip, ci) => (
              <div key={ci} className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg"
                style={{ background: chip.bg, border: '1px solid ' + chip.border }}>
                <span className="text-xs" style={{ color: chip.color }}>{chip.icon}</span>
                <div>
                  <p className="text-xs font-black leading-none" style={{ color: chip.color }}>{chip.value}</p>
                  <p className="text-xs font-semibold leading-none mt-0.5" style={{ color: 'var(--ivory-dim)', fontSize: '9px' }}>{chip.label}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </motion.div>
    </motion.div>
  )
}

// ── Journey Stats Bar ─────────────────────────────────────────────────────────

function JourneyStats({ journey }) {
  const totalDuration = journey.reduce((s, j) => s + (j.duration || 0), 0)
  const highlights = journey.filter(j => j.highlight).length
  const avgConf = journey.length ? journey.reduce((s, j) => s + (j.confidence || 0), 0) / journey.length : 0
  const aspects = [...new Set(journey.map(j => j.aspect).filter(Boolean))]

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
      {[
        { icon: '🗺️', label: 'Journey Stops',   value: journey.length,              color: 'var(--gold)',    bg: 'rgba(212,175,55,0.08)',  border: 'rgba(212,175,55,0.25)' },
        { icon: '⏱️', label: 'Total Coverage',  value: fmtDuration(totalDuration),  color: 'var(--teal-lt)', bg: 'rgba(42,157,143,0.08)',  border: 'rgba(42,157,143,0.25)' },
        { icon: '★',  label: 'Key Moments',     value: highlights,                  color: 'var(--amber)',   bg: 'rgba(232,160,32,0.08)',  border: 'rgba(232,160,32,0.25)' },
        { icon: '🎯', label: 'Avg Confidence',  value: (avgConf * 100).toFixed(0) + '%', color: '#74C69D',  bg: 'rgba(116,198,157,0.08)', border: 'rgba(116,198,157,0.25)' },
      ].map((s, i) => (
        <motion.div key={i} whileHover={{ scale: 1.04, y: -2 }}
          className="rounded-xl p-3 text-center"
          style={{ background: s.bg, border: '1px solid ' + s.border }}>
          <div className="text-xl mb-1">{s.icon}</div>
          <div className="text-xl font-black" style={{ color: s.color }}>{s.value}</div>
          <div className="text-xs font-semibold mt-0.5" style={{ color: 'var(--ivory-dim)' }}>{s.label}</div>
        </motion.div>
      ))}
    </div>
  )
}

// ── Aspect Distribution ───────────────────────────────────────────────────────

function AspectDistribution({ journey }) {
  const counts = {}
  journey.forEach(j => {
    const a = j.aspect || 'overview'
    counts[a] = (counts[a] || 0) + 1
  })
  const total = journey.length || 1
  const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1])

  return (
    <div className="p-4 rounded-xl mb-6"
      style={{ background: 'rgba(26,31,58,0.6)', border: '1px solid rgba(212,175,55,0.12)' }}>
      <p className="text-xs font-bold uppercase tracking-widest mb-3" style={{ color: 'var(--ivory-dim)' }}>
        Content Breakdown
      </p>
      <div className="space-y-2">
        {sorted.map(([aspect, count], i) => {
          const m = ASPECT_META[aspect] || ASPECT_META.overview
          const pct = (count / total) * 100
          return (
            <div key={i} className="flex items-center gap-3">
              <span className="text-sm w-5 flex-shrink-0">{m.icon}</span>
              <span className="text-xs font-semibold w-20 flex-shrink-0" style={{ color: m.color }}>{m.label}</span>
              <div className="flex-1 h-1.5 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.06)' }}>
                <motion.div
                  initial={{ width: 0 }}
                  animate={{ width: pct + '%' }}
                  transition={{ delay: i * 0.1, duration: 0.6, ease: 'easeOut' }}
                  className="h-full rounded-full"
                  style={{ background: m.color }}
                />
              </div>
              <span className="text-xs font-black w-8 text-right" style={{ color: m.color }}>{count}</span>
            </div>
          )
        })}
      </div>
    </div>
  )
}

// ── Main Component ────────────────────────────────────────────────────────────

export default function YouTubeResults({ results }) {
  const [activeTab,    setActiveTab]    = useState('summary')
  const [activeStop,   setActiveStop]   = useState(null)
  const [journeyView,  setJourneyView]  = useState('timeline')

  const aiInsights      = results.ai_insights           || {}
  const monumentJourney = results.monument_journey      || []
  const scenes          = results.scenes                || []
  const primary         = results.primary_monument      || null
  const videoMeta       = results.video_metadata        || {}
  const videoInfo       = results.video_info            || {}
  const confDist        = results.confidence_distribution || {}

  const details = primary
    ? (results.monument_details?.['_title_' + primary.category] || Object.values(results.monument_details || {})[0] || null)
    : null

  const totalMonuments = Object.keys(results.monument_summary || {}).filter(k => !k.startsWith('_title_')).length
  const avgConf = confDist.avg ? (confDist.avg * 100).toFixed(1) : '—'

  const TABS = [
    { id: 'summary',  label: '📊 Summary'   },
    { id: 'journey',  label: '🗺️ Journey'   },
    { id: 'scenes',   label: '🎬 Scenes'    },
    { id: 'insights', label: '💡 Insights'  },
    { id: 'map',      label: '📍 Map'       },
    { id: 'analysis', label: '📈 Analysis'  },
  ]

  return (
    <div className="mt-10 space-y-6 animate-slide-up">

      {/* ── Primary monument hero banner ── */}
      {primary?.primary_monument && (
        <motion.div initial={{ opacity: 0, y: -16 }} animate={{ opacity: 1, y: 0 }}
          className="card animate-glow-gold" style={{ borderColor: 'rgba(212,175,55,0.4)' }}>
          <div className="flex items-start gap-4 mb-4">
            <div className="w-16 h-16 rounded-xl flex items-center justify-center text-3xl flex-shrink-0"
              style={{ background: 'rgba(212,175,55,0.12)', border: '1px solid rgba(212,175,55,0.4)' }}>🏆</div>
            <div className="flex-1 min-w-0">
              <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--ivory-dim)' }}>
                Primary Monument Identified from Video
              </p>
              <h2 className="text-3xl md:text-4xl font-black gradient-gold break-words leading-tight">
                {primary.primary_monument}
              </h2>
              <div className="flex flex-wrap gap-2 mt-2">
                {primary.location  && <span className="badge-teal">📍 {primary.location}</span>}
                {primary.category  && <span className="badge-gold">🏛️ {primary.category}</span>}
                {primary.dynasty_period && <span className="badge-purple">👑 {primary.dynasty_period}</span>}
                <span className="badge-jade">✅ HIGH CONFIDENCE</span>
              </div>
              {primary.reasoning && (
                <p className="text-xs font-medium mt-2" style={{ color: 'var(--ivory-dim)' }}>
                  🤖 {primary.reasoning}
                </p>
              )}
            </div>
          </div>

          {/* Video metadata strip */}
          <div className="flex flex-wrap gap-3 pt-4 border-t border-[rgba(212,175,55,0.15)]">
            {videoMeta.channel && (
              <div className="flex items-center gap-1.5 text-xs font-semibold" style={{ color: 'var(--ivory-muted)' }}>
                <span>📺</span><span>{videoMeta.channel}</span>
              </div>
            )}
            {videoMeta.duration_str && (
              <div className="flex items-center gap-1.5 text-xs font-semibold" style={{ color: 'var(--ivory-muted)' }}>
                <span>⏱️</span><span>{videoMeta.duration_str}</span>
              </div>
            )}
            {videoMeta.upload_date && (
              <div className="flex items-center gap-1.5 text-xs font-semibold" style={{ color: 'var(--ivory-muted)' }}>
                <span>📅</span><span>{videoMeta.upload_date}</span>
              </div>
            )}
            {videoMeta.view_count > 0 && (
              <div className="flex items-center gap-1.5 text-xs font-semibold" style={{ color: 'var(--ivory-muted)' }}>
                <span>👁️</span><span>{videoMeta.view_count.toLocaleString()} views</span>
              </div>
            )}
            {videoInfo.resolution && (
              <div className="flex items-center gap-1.5 text-xs font-semibold" style={{ color: 'var(--ivory-muted)' }}>
                <span>🎥</span><span>{videoInfo.resolution}</span>
              </div>
            )}
          </div>
        </motion.div>
      )}

      {/* ── Stats row ── */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {[
          { icon: '🎞️', label: 'Frames Analyzed',  value: results.total_frames || 0,      color: 'var(--teal-lt)', bg: 'rgba(26,107,124,0.1)',   border: 'rgba(42,157,143,0.25)' },
          { icon: '🏛️', label: 'ML Categories',    value: totalMonuments,                  color: 'var(--gold)',    bg: 'rgba(212,175,55,0.08)',  border: 'rgba(212,175,55,0.25)' },
          { icon: '🎬', label: 'Scenes Detected',  value: scenes.length,                   color: '#F08080',        bg: 'rgba(139,26,26,0.1)',    border: 'rgba(178,34,34,0.25)'  },
          { icon: '🎯', label: 'Avg ML Confidence', value: avgConf + '%',                  color: 'var(--amber)',   bg: 'rgba(232,160,32,0.08)',  border: 'rgba(232,160,32,0.25)' },
        ].map((s, i) => (
          <motion.div key={i} whileHover={{ scale: 1.04, y: -3 }}
            className="stat-card text-center" style={{ background: s.bg, borderColor: s.border }}>
            <div className="text-2xl mb-1">{s.icon}</div>
            <div className="text-xl font-black" style={{ color: s.color }}>{s.value}</div>
            <div className="text-xs font-semibold mt-0.5" style={{ color: 'var(--ivory-dim)' }}>{s.label}</div>
          </motion.div>
        ))}
      </div>

      {/* ── Tabs ── */}
      <div className="flex gap-2 flex-wrap">
        {TABS.map(t => (
          <button key={t.id} onClick={() => setActiveTab(t.id)}
            className={'tab-btn ' + (activeTab === t.id ? 'active' : '')}>
            {t.label}
          </button>
        ))}
      </div>

      {/* ── Tab content ── */}
      <AnimatePresence mode="wait">
        <motion.div key={activeTab}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -10 }}
          transition={{ duration: 0.25 }}>

          {/* ════════════════════════════════════════════════════════════════
              SUMMARY TAB — comprehensive overview
          ════════════════════════════════════════════════════════════════ */}
          {activeTab === 'summary' && (
            <div className="space-y-5">

              {/* AI Video Summary */}
              <div className="card-hover">
                <SectionHeader icon="🤖" title="AI-Generated Video Summary" color="var(--teal-lt)"
                  subtitle="Powered by Groq LLaMA 3.3 70B — based on video title, metadata & ML analysis" />
                <div className="p-4 rounded-xl mb-5"
                  style={{ background: 'rgba(26,107,124,0.08)', border: '1px solid rgba(42,157,143,0.2)' }}>
                  <p className="text-base leading-relaxed font-medium" style={{ color: 'var(--ivory)' }}>
                    {aiInsights.video_summary || 'Generating summary…'}
                  </p>
                </div>

                {/* Key Highlights */}
                {aiInsights.key_highlights?.length > 0 && (
                  <div className="mb-5">
                    <p className="text-sm font-bold mb-3" style={{ color: 'var(--gold)' }}>🌟 Key Historical Highlights</p>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      {aiInsights.key_highlights.map((h, i) => (
                        <div key={i} className="flex items-start gap-3 p-3 rounded-lg"
                          style={{ background: 'rgba(212,175,55,0.05)', border: '1px solid rgba(212,175,55,0.15)' }}>
                          <span className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-black flex-shrink-0"
                            style={{ background: 'rgba(212,175,55,0.2)', color: 'var(--gold)' }}>{i + 1}</span>
                          <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{h}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Architecture Style */}
                {aiInsights.architecture_style && (
                  <div className="p-4 rounded-xl mb-4"
                    style={{ background: 'rgba(42,157,143,0.06)', border: '1px solid rgba(42,157,143,0.2)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--teal-lt)' }}>
                      🏗️ Architecture Style
                    </p>
                    <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{aiInsights.architecture_style}</p>
                  </div>
                )}

                {/* Educational Value */}
                {aiInsights.educational_value && (
                  <div className="p-4 rounded-xl"
                    style={{ background: 'rgba(45,106,79,0.08)', border: '1px solid rgba(64,145,108,0.2)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--jade-lt)' }}>
                      📚 Educational Value
                    </p>
                    <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{aiInsights.educational_value}</p>
                  </div>
                )}
              </div>

              {/* Historical Facts from monument details */}
              {details && (
                <div className="card-hover">
                  <SectionHeader icon="📜" title={'Historical Facts — ' + (primary?.primary_monument || '')} />
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-4">
                    {[
                      { key: 'location',           label: 'Location',      icon: '📍' },
                      { key: 'built_year',         label: 'Built',         icon: '📅' },
                      { key: 'built_by',           label: 'Built By',      icon: '👑' },
                      { key: 'architecture_style', label: 'Architecture',  icon: '🏛️' },
                      { key: 'best_time_to_visit', label: 'Best Time',     icon: '🌤️' },
                      { key: 'unesco_status',      label: 'UNESCO',        icon: '🏆' },
                    ].filter(f => details[f.key]).map((f, i) => (
                      <div key={i} className="p-3 rounded-lg"
                        style={{ background: 'rgba(212,175,55,0.05)', border: '1px solid rgba(212,175,55,0.12)' }}>
                        <p className="text-xs font-bold uppercase tracking-widest" style={{ color: 'var(--gold-dark)' }}>
                          {f.icon} {f.label}
                        </p>
                        <p className="text-sm font-semibold mt-0.5" style={{ color: 'var(--ivory)' }}>{details[f.key]}</p>
                      </div>
                    ))}
                  </div>
                  {details.brief_history && (
                    <div className="p-4 rounded-xl mb-4"
                      style={{ background: 'rgba(26,107,124,0.06)', border: '1px solid rgba(42,157,143,0.15)' }}>
                      <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--teal-lt)' }}>
                        📖 Brief History
                      </p>
                      <p className="text-sm leading-relaxed font-medium" style={{ color: 'var(--ivory-muted)' }}>
                        {details.brief_history}
                      </p>
                    </div>
                  )}
                  {details.interesting_facts?.length > 0 && (
                    <div>
                      <p className="text-sm font-bold mb-3" style={{ color: 'var(--amber)' }}>✨ Interesting Facts</p>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        {(Array.isArray(details.interesting_facts) ? details.interesting_facts : [details.interesting_facts]).map((f, i) => (
                          <motion.div key={i} whileHover={{ scale: 1.02 }}
                            className="flex items-start gap-3 p-3 rounded-xl"
                            style={{ background: 'rgba(232,160,32,0.06)', border: '1px solid rgba(232,160,32,0.18)' }}>
                            <span className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-black flex-shrink-0 mt-0.5"
                              style={{ background: 'rgba(232,160,32,0.2)', color: 'var(--amber)' }}>{i + 1}</span>
                            <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--ivory-muted)' }}>{f}</p>
                          </motion.div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Visitor Tips */}
              {aiInsights.visitor_tips && (
                <div className="card-hover" style={{ borderColor: 'rgba(116,198,157,0.3)' }}>
                  <SectionHeader icon="🧳" title="Visitor Tips" color="#74C69D" />
                  <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--ivory-muted)' }}>
                    {aiInsights.visitor_tips}
                  </p>
                </div>
              )}

              {/* Recommended For */}
              {aiInsights.recommended_for && (
                <div className="card-hover">
                  <SectionHeader icon="👥" title="Recommended For" color="var(--teal-lt)" />
                  <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{aiInsights.recommended_for}</p>
                </div>
              )}
            </div>
          )}


          {/* ════════════════════════════════════════════════════════════════
              JOURNEY TAB — FULLY REDESIGNED
          ════════════════════════════════════════════════════════════════ */}
          {activeTab === 'journey' && (
            <div className="space-y-5">

              {/* Journey header card */}
              <div className="card" style={{ borderColor: 'rgba(42,157,143,0.35)', background: 'linear-gradient(135deg, rgba(26,31,58,0.98), rgba(13,16,32,0.98))' }}>
                <div className="flex items-start justify-between gap-4 mb-5">
                  <div>
                    <div className="flex items-center gap-2 mb-2">
                      <div className="w-9 h-9 rounded-xl flex items-center justify-center text-xl"
                        style={{ background: 'rgba(42,157,143,0.15)', border: '1px solid rgba(42,157,143,0.4)' }}>🗺️</div>
                      <div>
                        <h2 className="text-xl font-black" style={{ color: 'var(--teal-lt)' }}>Monument Journey Timeline</h2>
                        <p className="text-xs font-semibold" style={{ color: 'var(--ivory-dim)' }}>
                          AI-generated scene-by-scene exploration of {primary?.primary_monument || 'the monument'}
                        </p>
                      </div>
                    </div>
                  </div>
                  {/* View toggle */}
                  <div className="flex gap-1 p-1 rounded-lg flex-shrink-0"
                    style={{ background: 'rgba(26,31,58,0.8)', border: '1px solid rgba(212,175,55,0.15)' }}>
                    {[
                      { id: 'timeline', icon: '≡', label: 'Timeline' },
                      { id: 'grid',     icon: '⊞', label: 'Grid' },
                    ].map(v => (
                      <button key={v.id} onClick={() => setJourneyView(v.id)}
                        className="px-3 py-1.5 rounded-md text-xs font-bold transition-all"
                        style={{
                          background: journeyView === v.id ? 'rgba(212,175,55,0.2)' : 'transparent',
                          color: journeyView === v.id ? 'var(--gold)' : 'var(--ivory-dim)',
                          border: journeyView === v.id ? '1px solid rgba(212,175,55,0.35)' : '1px solid transparent',
                        }}>
                        {v.icon} {v.label}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Journey description from AI */}
                {aiInsights.journey_description && (
                  <div className="p-4 rounded-xl mb-5"
                    style={{ background: 'rgba(42,157,143,0.08)', border: '1px solid rgba(42,157,143,0.2)' }}>
                    <div className="flex items-start gap-3">
                      <span className="text-xl flex-shrink-0">🤖</span>
                      <div>
                        <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--teal-lt)' }}>
                          AI Journey Description
                        </p>
                        <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--ivory-muted)' }}>
                          {aiInsights.journey_description}
                        </p>
                      </div>
                    </div>
                  </div>
                )}

                {/* Journey stats */}
                {monumentJourney.length > 0 && <JourneyStats journey={monumentJourney} />}

                {/* Aspect distribution */}
                {monumentJourney.length > 0 && <AspectDistribution journey={monumentJourney} />}

                {/* Legend */}
                <div className="flex flex-wrap gap-3 mb-6 p-3 rounded-xl"
                  style={{ background: 'rgba(13,16,32,0.5)', border: '1px solid rgba(255,255,255,0.05)' }}>
                  <p className="text-xs font-bold uppercase tracking-widest w-full mb-1" style={{ color: 'var(--ivory-dim)' }}>
                    Content Types
                  </p>
                  {Object.entries(ASPECT_META).map(([key, m]) => (
                    <span key={key} className="inline-flex items-center gap-1 text-xs font-semibold"
                      style={{ color: m.color }}>
                      {m.icon} {m.label}
                    </span>
                  ))}
                </div>
              </div>

              {/* No journey data */}
              {monumentJourney.length === 0 && (
                <div className="card text-center py-12">
                  <div className="text-6xl mb-4">🗺️</div>
                  <h3 className="text-xl font-bold mb-2" style={{ color: 'var(--ivory)' }}>Journey Data Not Available</h3>
                  <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
                    The video may be too short or no frames were extracted. Try a longer heritage video.
                  </p>
                </div>
              )}

              {/* TIMELINE VIEW */}
              {monumentJourney.length > 0 && journeyView === 'timeline' && (
                <div className="relative">
                  {/* Vertical timeline line */}
                  <div className="absolute left-7 top-0 bottom-0 w-0.5 rounded-full"
                    style={{ background: 'linear-gradient(180deg, var(--teal-lt) 0%, var(--gold) 40%, #F08080 70%, var(--jade-lt) 100%)' }} />

                  <div className="space-y-4">
                    {monumentJourney.map((stop, i) => (
                      <JourneyStop
                        key={i}
                        stop={stop}
                        index={i}
                        total={monumentJourney.length}
                        isActive={activeStop === i}
                        onClick={() => setActiveStop(activeStop === i ? null : i)}
                      />
                    ))}
                  </div>

                  {/* End marker */}
                  <div className="relative pl-16 mt-4">
                    <div className="absolute left-4 top-2 w-7 h-7 rounded-full flex items-center justify-center text-sm border-2 border-[#0D1020]"
                      style={{ background: 'linear-gradient(135deg, var(--jade-lt), var(--jade))', color: '#0D1020' }}>
                      ✓
                    </div>
                    <div className="p-3 rounded-xl"
                      style={{ background: 'rgba(45,106,79,0.08)', border: '1px solid rgba(64,145,108,0.2)' }}>
                      <p className="text-sm font-bold" style={{ color: 'var(--jade-lt)' }}>
                        Journey Complete — {monumentJourney.length} stops explored
                      </p>
                      <p className="text-xs font-medium mt-0.5" style={{ color: 'var(--ivory-dim)' }}>
                        Total video coverage: {fmtDuration(monumentJourney.reduce((s, j) => s + (j.duration || 0), 0))}
                      </p>
                    </div>
                  </div>
                </div>
              )}

              {/* GRID VIEW */}
              {monumentJourney.length > 0 && journeyView === 'grid' && (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {monumentJourney.map((stop, i) => {
                    const conf = confColor(stop.confidence || 0)
                    const aspect = ASPECT_META[stop.aspect] || ASPECT_META.overview
                    return (
                      <motion.div key={i}
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        transition={{ delay: i * 0.05 }}
                        whileHover={{ y: -4, boxShadow: '0 12px 40px rgba(0,0,0,0.5)' }}
                        className="rounded-xl overflow-hidden cursor-pointer"
                        style={{
                          background: 'linear-gradient(135deg, rgba(26,31,58,0.95), rgba(13,16,32,0.95))',
                          border: stop.highlight ? '1px solid rgba(212,175,55,0.4)' : '1px solid rgba(212,175,55,0.15)',
                        }}
                        onClick={() => setActiveStop(activeStop === i ? null : i)}
                      >
                        {/* Card header */}
                        <div className="px-4 py-3 flex items-center justify-between"
                          style={{ background: aspect.bg, borderBottom: '1px solid ' + aspect.border }}>
                          <div className="flex items-center gap-2">
                            <span className="w-7 h-7 rounded-full flex items-center justify-center text-sm font-black"
                              style={{ background: 'rgba(0,0,0,0.3)', color: aspect.color }}>
                              {i + 1}
                            </span>
                            <span className="text-sm font-bold" style={{ color: aspect.color }}>
                              {aspect.icon} {aspect.label}
                            </span>
                          </div>
                          {stop.highlight && (
                            <span className="text-xs font-black px-2 py-0.5 rounded-full"
                              style={{ background: 'rgba(212,175,55,0.2)', color: 'var(--gold)', border: '1px solid rgba(212,175,55,0.4)' }}>
                              ★ KEY
                            </span>
                          )}
                        </div>

                        <div className="p-4">
                          <h3 className="text-sm font-black mb-1" style={{ color: 'var(--ivory)' }}>
                            {stop.title || stop.monument}
                          </h3>
                          {stop.description && (
                            <p className="text-xs font-medium leading-relaxed mb-3" style={{ color: 'var(--ivory-muted)' }}>
                              {stop.description}
                            </p>
                          )}
                          <div className="flex items-center justify-between text-xs font-semibold" style={{ color: 'var(--ivory-dim)' }}>
                            <span>▶ {fmt(stop.start_time)} → {fmt(stop.end_time)}</span>
                            <span style={{ color: conf.color }}>{((stop.confidence || 0) * 100).toFixed(0)}%</span>
                          </div>
                          <div className="mt-2 h-1 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.06)' }}>
                            <div className="h-full rounded-full" style={{
                              width: ((stop.confidence || 0) * 100) + '%',
                              background: conf.color,
                            }} />
                          </div>
                        </div>
                      </motion.div>
                    )
                  })}
                </div>
              )}

              {/* Interesting facts from monument details */}
              {details?.interesting_facts?.length > 0 && (
                <div className="card-hover">
                  <SectionHeader icon="✨" title="Did You Know?" color="var(--amber)"
                    subtitle={'Fascinating facts about ' + (primary?.primary_monument || 'this monument')} />
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {(Array.isArray(details.interesting_facts) ? details.interesting_facts : [details.interesting_facts]).map((f, i) => (
                      <motion.div key={i} whileHover={{ scale: 1.02 }}
                        className="flex items-start gap-3 p-3 rounded-xl"
                        style={{ background: 'rgba(232,160,32,0.06)', border: '1px solid rgba(232,160,32,0.18)' }}>
                        <span className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-black flex-shrink-0 mt-0.5"
                          style={{ background: 'rgba(232,160,32,0.2)', color: 'var(--amber)' }}>{i + 1}</span>
                        <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--ivory-muted)' }}>{f}</p>
                      </motion.div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}


          {/* ════════════════════════════════════════════════════════════════
              SCENES TAB
          ════════════════════════════════════════════════════════════════ */}
          {activeTab === 'scenes' && (
            <div className="card-hover">
              <SectionHeader icon="🎬" title="Scene-by-Scene Breakdown" color="#F08080"
                subtitle={scenes.length + ' scenes detected by ML frame analysis'} />
              {scenes.length === 0 ? (
                <div className="text-center py-10">
                  <p className="text-4xl mb-3">🎬</p>
                  <p className="font-semibold" style={{ color: 'var(--ivory-muted)' }}>No scene data available</p>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {scenes.map((scene, i) => {
                    const specific = results.specific_identifications?.[scene.monument] || {}
                    const pct = scene.avg_confidence * 100
                    return (
                      <motion.div key={i} whileHover={{ scale: 1.02, y: -2 }} className="scene-card">
                        <div className="flex items-center gap-2 mb-3">
                          <span className="px-2.5 py-1 rounded-full text-xs font-bold"
                            style={{ background: 'rgba(178,34,34,0.3)', color: '#F08080' }}>
                            Scene {i + 1}
                          </span>
                          <span className="text-xs font-medium" style={{ color: 'var(--ivory-dim)' }}>
                            {fmt(scene.start_time)} – {fmt(scene.end_time)}
                          </span>
                          <span className="ml-auto text-xs font-semibold" style={{ color: 'var(--ivory-dim)' }}>
                            ⏱ {fmtDuration(scene.duration || 0)}
                          </span>
                        </div>
                        <h3 className="text-sm font-bold mb-1" style={{ color: 'var(--ivory)' }}>
                          {specific.specific_name || scene.monument.replace(/_/g, ' ')}
                        </h3>
                        {specific.location && (
                          <p className="text-xs font-medium mb-2" style={{ color: 'var(--ivory-dim)' }}>📍 {specific.location}</p>
                        )}
                        <div className="flex items-center gap-2 mb-2">
                          <span className="text-xs font-medium" style={{ color: 'var(--ivory-dim)' }}>Confidence</span>
                          <div className="flex-1 h-1.5 rounded-full" style={{ background: 'rgba(212,175,55,0.1)' }}>
                            <div className="h-full rounded-full transition-all" style={{
                              width: pct + '%',
                              background: pct > 70 ? 'linear-gradient(90deg,#2D6A4F,#40916C)' : pct > 50 ? 'linear-gradient(90deg,#7B5E00,#E8A020)' : 'linear-gradient(90deg,#5C0F0F,#B22222)',
                            }} />
                          </div>
                          <span className="text-xs font-black" style={{ color: 'var(--ivory-muted)' }}>{pct.toFixed(0)}%</span>
                        </div>
                        <div className="flex justify-between text-xs font-medium" style={{ color: 'var(--ivory-dim)' }}>
                          <span>🎞️ {scene.frames?.length || 1} frames</span>
                          <span>ML: {scene.monument.replace(/_/g, ' ')}</span>
                        </div>
                      </motion.div>
                    )
                  })}
                </div>
              )}
            </div>
          )}

          {/* ════════════════════════════════════════════════════════════════
              INSIGHTS TAB
          ════════════════════════════════════════════════════════════════ */}
          {activeTab === 'insights' && (
            <div className="space-y-5">
              {aiInsights.cultural_significance && (
                <div className="card-hover">
                  <SectionHeader icon="🏛️" title="Cultural Significance" />
                  <p className="text-sm leading-relaxed font-medium" style={{ color: 'var(--ivory-muted)' }}>{aiInsights.cultural_significance}</p>
                </div>
              )}
              {aiInsights.recommended_for && (
                <div className="card-hover">
                  <SectionHeader icon="👥" title="Recommended For" color="var(--teal-lt)" />
                  <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{aiInsights.recommended_for}</p>
                </div>
              )}
              {aiInsights.best_moments?.length > 0 && (
                <div className="card-hover">
                  <SectionHeader icon="⭐" title="Best Moments in Video" color="var(--amber)" />
                  <div className="space-y-3">
                    {aiInsights.best_moments.map((m, i) => (
                      <div key={i} className="flex items-start gap-3 p-3 rounded-lg"
                        style={{ background: 'rgba(232,160,32,0.06)', border: '1px solid rgba(232,160,32,0.2)' }}>
                        <span className="text-xl flex-shrink-0">⭐</span>
                        <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{m}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {details?.interesting_facts?.length > 0 && (
                <div className="card-hover">
                  <SectionHeader icon="✨" title="Interesting Facts" color="var(--jade-lt)" />
                  <ul className="space-y-2">
                    {(Array.isArray(details.interesting_facts) ? details.interesting_facts : [details.interesting_facts]).map((f, i) => (
                      <li key={i} className="flex items-start gap-3 p-3 rounded-lg"
                        style={{ background: 'rgba(64,145,108,0.06)', border: '1px solid rgba(64,145,108,0.15)' }}>
                        <span className="w-5 h-5 rounded-full flex items-center justify-center text-xs font-black flex-shrink-0"
                          style={{ background: 'rgba(64,145,108,0.2)', color: 'var(--jade-lt)' }}>{i + 1}</span>
                        <span className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{f}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {!aiInsights.cultural_significance && !aiInsights.recommended_for && !aiInsights.best_moments?.length && (
                <div className="card-hover text-center py-10">
                  <p className="text-4xl mb-3">💡</p>
                  <p className="font-semibold" style={{ color: 'var(--ivory-muted)' }}>Insights not available for this video</p>
                </div>
              )}
            </div>
          )}

          {/* ════════════════════════════════════════════════════════════════
              MAP TAB
          ════════════════════════════════════════════════════════════════ */}
          {activeTab === 'map' && (
            <div className="space-y-5">
              <div className="card-hover">
                <SectionHeader icon="🗺️" title={'Location — ' + (primary?.primary_monument || 'Monument')} color="var(--teal-lt)" />
                <Suspense fallback={<div className="h-64 rounded-xl skeleton" />}>
                  <MonumentMap monumentName={primary?.primary_monument} location={primary?.location} nearbyMonuments={[]} />
                </Suspense>
                {primary?.location && (
                  <p className="text-xs mt-2 text-center font-medium" style={{ color: 'var(--ivory-dim)' }}>📍 {primary.location}</p>
                )}
              </div>
              {details && (
                <div className="card-hover">
                  <SectionHeader icon="📋" title="Monument Quick Facts" color="var(--gold)" />
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    {[
                      { key: 'location', label: 'Location' }, { key: 'built_year', label: 'Built' },
                      { key: 'built_by', label: 'Built By' }, { key: 'architecture_style', label: 'Architecture' },
                      { key: 'best_time_to_visit', label: 'Best Time' }, { key: 'unesco_status', label: 'UNESCO' },
                    ].filter(f => details[f.key]).map((f, i) => (
                      <div key={i} className="p-3 rounded-lg"
                        style={{ background: 'rgba(212,175,55,0.05)', border: '1px solid rgba(212,175,55,0.12)' }}>
                        <p className="text-xs font-bold uppercase tracking-widest" style={{ color: 'var(--gold-dark)' }}>{f.label}</p>
                        <p className="text-sm font-semibold mt-0.5" style={{ color: 'var(--ivory)' }}>{details[f.key]}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* ════════════════════════════════════════════════════════════════
              ANALYSIS TAB — ML stats + confidence distribution
          ════════════════════════════════════════════════════════════════ */}
          {activeTab === 'analysis' && (
            <div className="space-y-5">

              {/* Video technical info */}
              {(videoInfo.duration_sec || videoInfo.resolution) && (
                <div className="card-hover">
                  <SectionHeader icon="🎥" title="Video Technical Details" color="var(--teal-lt)" />
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                    {[
                      { label: 'Duration',    value: videoInfo.duration_sec ? `${videoInfo.duration_sec}s` : '—',  color: 'var(--teal-lt)' },
                      { label: 'Resolution',  value: videoInfo.resolution || '—',                                   color: 'var(--gold)' },
                      { label: 'Video FPS',   value: videoInfo.video_fps ? `${videoInfo.video_fps} fps` : '—',      color: '#74C69D' },
                      { label: 'Extracted',   value: videoInfo.total_frames ? `${videoInfo.total_frames} frames` : '—', color: 'var(--amber)' },
                    ].map((s, i) => (
                      <div key={i} className="stat-card text-center">
                        <p className="text-base font-black" style={{ color: s.color }}>{s.value}</p>
                        <p className="text-xs font-semibold mt-1" style={{ color: 'var(--ivory-dim)' }}>{s.label}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Confidence distribution */}
              {confDist.avg !== undefined && (
                <div className="card-hover">
                  <SectionHeader icon="📊" title="ML Confidence Distribution" color="var(--amber)" />
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-5">
                    {[
                      { label: 'High (>60%)',    value: confDist.high   || 0, color: '#74C69D',        bg: 'rgba(116,198,157,0.08)',  border: 'rgba(116,198,157,0.25)' },
                      { label: 'Medium (30-60%)', value: confDist.medium || 0, color: 'var(--gold)',    bg: 'rgba(212,175,55,0.08)',   border: 'rgba(212,175,55,0.25)'  },
                      { label: 'Low (<30%)',      value: confDist.low    || 0, color: '#F08080',        bg: 'rgba(240,128,128,0.08)', border: 'rgba(240,128,128,0.25)' },
                      { label: 'Avg Confidence', value: avgConf + '%',         color: 'var(--amber)',   bg: 'rgba(232,160,32,0.08)',   border: 'rgba(232,160,32,0.25)'  },
                    ].map((s, i) => (
                      <div key={i} className="stat-card text-center" style={{ background: s.bg, borderColor: s.border }}>
                        <p className="text-xl font-black" style={{ color: s.color }}>{s.value}</p>
                        <p className="text-xs font-semibold mt-1" style={{ color: 'var(--ivory-dim)' }}>{s.label}</p>
                      </div>
                    ))}
                  </div>
                  {/* Visual confidence bar */}
                  {(confDist.high || confDist.medium || confDist.low) && (() => {
                    const total = (confDist.high || 0) + (confDist.medium || 0) + (confDist.low || 0)
                    if (!total) return null
                    return (
                      <div>
                        <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--ivory-dim)' }}>
                          Frame Confidence Breakdown
                        </p>
                        <div className="h-4 rounded-full overflow-hidden flex">
                          {confDist.high > 0 && (
                            <div className="h-full" title={`High: ${confDist.high} frames`}
                              style={{ width: `${(confDist.high / total) * 100}%`, background: '#74C69D' }} />
                          )}
                          {confDist.medium > 0 && (
                            <div className="h-full" title={`Medium: ${confDist.medium} frames`}
                              style={{ width: `${(confDist.medium / total) * 100}%`, background: 'var(--gold)' }} />
                          )}
                          {confDist.low > 0 && (
                            <div className="h-full" title={`Low: ${confDist.low} frames`}
                              style={{ width: `${(confDist.low / total) * 100}%`, background: '#F08080' }} />
                          )}
                        </div>
                        <div className="flex gap-4 mt-2">
                          {[
                            { label: 'High', color: '#74C69D' },
                            { label: 'Medium', color: 'var(--gold)' },
                            { label: 'Low', color: '#F08080' },
                          ].map((l, i) => (
                            <div key={i} className="flex items-center gap-1.5">
                              <div className="w-3 h-3 rounded-full" style={{ background: l.color }} />
                              <span className="text-xs font-semibold" style={{ color: 'var(--ivory-dim)' }}>{l.label}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )
                  })()}
                </div>
              )}

              {/* Primary identification */}
              {primary && (
                <div className="card-hover">
                  <SectionHeader icon="🎯" title="Primary Monument Identification" color="var(--gold)" />
                  <div className="p-4 rounded-xl mb-4"
                    style={{ background: 'rgba(212,175,55,0.06)', border: '1px solid rgba(212,175,55,0.2)' }}>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      {[
                        { label: 'Monument',  value: primary.primary_monument, color: 'var(--gold)' },
                        { label: 'Location',  value: primary.location,          color: 'var(--teal-lt)' },
                        { label: 'Category',  value: primary.category,          color: '#74C69D' },
                        { label: 'Dynasty',   value: primary.dynasty_period,    color: '#C084FC' },
                        { label: 'Confidence',value: primary.confidence,        color: 'var(--amber)' },
                      ].filter(f => f.value).map((f, i) => (
                        <div key={i}>
                          <p className="text-xs font-bold uppercase tracking-widest" style={{ color: 'var(--ivory-dim)' }}>{f.label}</p>
                          <p className="text-sm font-bold mt-0.5" style={{ color: f.color }}>{f.value}</p>
                        </div>
                      ))}
                    </div>
                    {primary.reasoning && (
                      <div className="mt-3 pt-3 border-t border-[rgba(212,175,55,0.15)]">
                        <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--ivory-dim)' }}>AI Reasoning</p>
                        <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{primary.reasoning}</p>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* ML Frame Detection Summary */}
              {Object.keys(results.monument_summary || {}).filter(k => !k.startsWith('_title_')).length > 0 && (
                <div className="card-hover">
                  <SectionHeader icon="🧠" title="ML Frame Detection Summary" color="var(--teal-lt)"
                    subtitle="Categories detected by EfficientNet/MobileNet model across all frames" />
                  <div className="space-y-3">
                    {Object.entries(results.monument_summary || {})
                      .filter(([k]) => !k.startsWith('_title_'))
                      .sort(([, a], [, b]) => b.occurrences - a.occurrences)
                      .slice(0, 10)
                      .map(([name, info], i) => {
                        const pct = info.avg_confidence * 100
                        const maxPct = info.max_confidence ? info.max_confidence * 100 : pct
                        return (
                          <div key={i} className="p-3 rounded-lg"
                            style={{
                              background: i === 0 ? 'rgba(212,175,55,0.06)' : 'rgba(26,31,58,0.5)',
                              border: `1px solid ${i === 0 ? 'rgba(212,175,55,0.25)' : 'rgba(212,175,55,0.08)'}`,
                            }}>
                            <div className="flex items-center justify-between mb-2">
                              <div className="flex items-center gap-2">
                                <span className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-black"
                                  style={{ background: i === 0 ? 'var(--gold)' : 'rgba(212,175,55,0.15)', color: i === 0 ? '#0D1020' : 'var(--gold)' }}>
                                  {i + 1}
                                </span>
                                <span className="text-sm font-semibold" style={{ color: i === 0 ? 'var(--ivory)' : 'var(--ivory-muted)' }}>
                                  {name.replace(/_/g, ' ')}
                                </span>
                              </div>
                              <div className="flex items-center gap-3 text-xs font-bold" style={{ color: 'var(--ivory-dim)' }}>
                                <span>{info.occurrences} frames</span>
                                <span style={{ color: i === 0 ? 'var(--gold)' : 'var(--ivory-dim)' }}>
                                  avg {pct.toFixed(0)}%
                                </span>
                                {info.max_confidence && (
                                  <span style={{ color: '#74C69D' }}>max {maxPct.toFixed(0)}%</span>
                                )}
                              </div>
                            </div>
                            <div className="progress-gold">
                              <div className="progress-gold-fill"
                                style={{ width: Math.max(pct, 1) + '%', opacity: i === 0 ? 1 : 0.4 }} />
                            </div>
                          </div>
                        )
                      })}
                  </div>
                </div>
              )}
            </div>
          )}

        </motion.div>
      </AnimatePresence>
    </div>
  )
}
