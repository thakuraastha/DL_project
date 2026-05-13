import { motion, AnimatePresence } from 'framer-motion'
import { useState, lazy, Suspense } from 'react'
import YouTubeResults from './YouTubeResults'

const MonumentMap = lazy(() => import('./MonumentMap'))

// ── Helpers ───────────────────────────────────────────────────────────────────

function ConfBadge({ level }) {
  const cfg = {
    high:   { cls: 'badge-jade',    label: 'HIGH CONFIDENCE'   },
    medium: { cls: 'badge-gold',    label: 'MEDIUM CONFIDENCE' },
    low:    { cls: 'badge-crimson', label: 'LOW CONFIDENCE'    },
  }
  const c = cfg[level] || cfg.low
  return <span className={c.cls}>{c.label}</span>
}

function SectionHeader({ icon, title, color = 'var(--gold)', subtitle }) {
  return (
    <div className="section-header">
      <div className="section-icon" style={{ background: color + '18', border: '1px solid ' + color + '40' }}>{icon}</div>
      <div>
        <h2 className="text-lg font-bold" style={{ color }}>{title}</h2>
        {subtitle && <p className="text-xs font-medium mt-0.5" style={{ color: 'var(--ivory-dim)' }}>{subtitle}</p>}
      </div>
    </div>
  )
}

// Rich info grid with icons per field
const FIELD_META = {
  location:           { label: 'Location',       icon: '📍', color: 'var(--teal-lt)' },
  built_year:         { label: 'Built',           icon: '📅', color: 'var(--gold)'    },
  built_by:           { label: 'Built By',        icon: '👑', color: '#C084FC'        },
  architecture_style: { label: 'Architecture',    icon: '🏛️', color: 'var(--amber)'   },
  material:           { label: 'Material',        icon: '🪨', color: 'var(--ivory-muted)' },
  dimensions:         { label: 'Dimensions',      icon: '📏', color: 'var(--jade-lt)' },
  best_time_to_visit: { label: 'Best Time',       icon: '🌤️', color: '#74C69D'        },
  unesco_status:      { label: 'UNESCO',          icon: '🏆', color: 'var(--gold)'    },
  entry_fee:          { label: 'Entry Fee',       icon: '🎟️', color: 'var(--amber)'   },
  visiting_hours:     { label: 'Timings',         icon: '🕐', color: 'var(--teal-lt)' },
  annual_visitors:    { label: 'Annual Visitors', icon: '👥', color: '#74C69D'        },
  nearby_city:        { label: 'Nearest City',    icon: '🚗', color: 'var(--ivory-muted)' },
}

function InfoGrid({ data }) {
  const fields = Object.entries(FIELD_META)
    .filter(([key]) => data[key] && data[key] !== 'N/A' && data[key] !== 'Unknown')
  if (!fields.length) return null
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
      {fields.map(([key, meta]) => (
        <div key={key} className="flex items-start gap-3 p-3 rounded-lg"
          style={{ background: 'rgba(26,31,58,0.6)', border: '1px solid rgba(212,175,55,0.12)' }}>
          <span className="text-lg flex-shrink-0 mt-0.5">{meta.icon}</span>
          <div className="min-w-0">
            <p className="text-xs font-bold uppercase tracking-widest" style={{ color: meta.color }}>{meta.label}</p>
            <p className="text-sm font-semibold mt-0.5 break-words" style={{ color: 'var(--ivory)' }}>{data[key]}</p>
          </div>
        </div>
      ))}
    </div>
  )
}

export default function Results({ results, type }) {
  const [activeTab, setActiveTab] = useState('overview')
  if (!results) return null
  if (type === 'youtube') return <YouTubeResults results={results} />

  let historicalInfo = null
  let specificId     = null
  let imageInfo      = null
  if (results.historical_info) {
    try {
      const p = JSON.parse(results.historical_info)
      specificId     = p.specific_identification || null
      imageInfo      = p.image_info || null
      const { specific_identification: _a, image_info: _b, ...rest } = p
      historicalInfo = rest
    } catch {
      historicalInfo = { description: results.historical_info }
    }
  }

  const monumentName = results.specific_monument && results.specific_monument !== results.monument_name
    ? results.specific_monument.replace(/_/g, ' ')
    : results.monument_name?.replace(/_/g, ' ')

  const location      = specificId?.location      || historicalInfo?.location      || ''
  const dynastyPeriod = specificId?.dynasty_period || ''
  const nearby        = results.nearby_monuments   || []
  const confidence    = ((results.confidence || 0) * 100).toFixed(1)

  const TABS = [
    { id: 'overview',  label: '📋 Overview'    },
    { id: 'history',   label: '📜 History'     },
    { id: 'map',       label: '🗺️ Map & Nearby' },
    { id: 'analysis',  label: '🔍 AI Analysis' },
  ]

  return (
    <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} className="mt-10 space-y-6">

      {/* ── Hero banner ── */}
      <div className="card animate-slide-up" style={{ borderColor: 'rgba(212,175,55,0.35)' }}>

        {/* 3-stage pipeline indicator */}
        <div className="flex flex-wrap gap-2 mb-5">
          {[
            { step: '1', label: 'Deep Learning',  sub: 'MobileNetV2 predicted category',          color: 'var(--teal-lt)', bg: 'rgba(26,107,124,0.12)',  border: 'rgba(42,157,143,0.3)'  },
            { step: '2', label: 'AI Reasoning',   sub: 'Groq LLaMA identified specific monument', color: 'var(--gold)',    bg: 'rgba(212,175,55,0.08)',  border: 'rgba(212,175,55,0.3)'  },
            { step: '3', label: 'Enrichment',     sub: 'Historical facts + nearby monuments',     color: '#74C69D',        bg: 'rgba(116,198,157,0.08)', border: 'rgba(116,198,157,0.3)' },
          ].map((s, i) => (
            <div key={i} className="flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-bold"
              style={{ background: s.bg, border: '1px solid ' + s.border, color: s.color }}>
              <span className="w-5 h-5 rounded-full flex items-center justify-center text-xs font-black flex-shrink-0"
                style={{ background: s.color, color: '#0D1020' }}>{s.step}</span>
              <div>
                <p>{s.label}</p>
                <p className="font-normal opacity-70">{s.sub}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Broad category badge */}
        {results.monument_name && (
          <div className="mb-3 flex flex-wrap gap-2">
            <span className="badge-category">ML Category: {results.monument_name.replace(/_/g, ' ')}</span>
            {imageInfo && (
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full"
                style={{ background: 'rgba(255,255,255,0.04)', color: 'var(--ivory-dim)', border: '1px solid rgba(255,255,255,0.08)' }}>
                🖼️ {imageInfo.width}×{imageInfo.height}px
              </span>
            )}
          </div>
        )}

        {/* Monument name + badges */}
        <div className="flex items-start gap-4 mb-4">
          <div className="w-14 h-14 rounded-xl flex items-center justify-center text-3xl flex-shrink-0 animate-glow-gold"
            style={{ background: 'linear-gradient(135deg, rgba(212,175,55,0.2), rgba(212,175,55,0.08))', border: '1px solid rgba(212,175,55,0.4)' }}>
            🏆
          </div>
          <div className="flex-1 min-w-0">
            <h2 className="text-3xl md:text-4xl font-black gradient-gold leading-tight break-words">{monumentName}</h2>
            <div className="flex flex-wrap items-center gap-2 mt-2">
              <span className="badge-jade">🎯 {confidence}% ML Confidence</span>
              {location      && <span className="badge-teal">📍 {location}</span>}
              {dynastyPeriod && <span className="badge-purple">👑 {dynastyPeriod}</span>}
              {specificId?.confidence_level && <ConfBadge level={specificId.confidence_level} />}
            </div>
          </div>
        </div>

        {/* AI Reasoning */}
        {specificId?.reasoning && (
          <div className="p-3 rounded-lg text-sm font-medium mb-3"
            style={{ background: 'rgba(26,107,124,0.1)', border: '1px solid rgba(42,157,143,0.2)', color: 'var(--ivory-muted)' }}>
            <span className="font-bold" style={{ color: 'var(--teal-lt)' }}>🤖 AI Reasoning: </span>
            {specificId.reasoning}
          </div>
        )}

        {/* Visual clues */}
        {specificId?.visual_clues && (
          <div className="p-3 rounded-lg text-sm font-medium"
            style={{ background: 'rgba(212,175,55,0.05)', border: '1px solid rgba(212,175,55,0.15)', color: 'var(--ivory-muted)' }}>
            <span className="font-bold" style={{ color: 'var(--gold)' }}>👁️ Visual Clues: </span>
            {specificId.visual_clues}
          </div>
        )}
      </div>

      {/* ── Stats row ── */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {[
          { icon: '🎯', label: 'ML Confidence',  value: confidence + '%',                                       color: 'var(--gold)',    bg: 'rgba(212,175,55,0.08)',  border: 'rgba(212,175,55,0.25)'  },
          { icon: '🧠', label: 'AI Confidence',  value: (specificId?.confidence_level || 'N/A').toUpperCase(), color: 'var(--jade-lt)', bg: 'rgba(64,145,108,0.08)',  border: 'rgba(64,145,108,0.25)'  },
          { icon: '🏛️', label: 'Category',       value: results.monument_name?.replace(/_/g, ' ') || 'N/A',    color: 'var(--teal-lt)', bg: 'rgba(42,157,143,0.08)',  border: 'rgba(42,157,143,0.25)'  },
          { icon: '📍', label: 'Location',       value: location || 'India',                                    color: '#F08080',        bg: 'rgba(240,128,128,0.08)', border: 'rgba(240,128,128,0.25)' },
        ].map((s, i) => (
          <motion.div key={i} whileHover={{ scale: 1.04, y: -3 }}
            className="stat-card text-center" style={{ background: s.bg, borderColor: s.border }}>
            <div className="text-2xl mb-1">{s.icon}</div>
            <div className="text-sm font-black truncate" style={{ color: s.color }}>{s.value}</div>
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
        <motion.div key={activeTab} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.2 }}>

          {/* ══════════════════════════════════════════════════════════════
              OVERVIEW TAB
          ══════════════════════════════════════════════════════════════ */}
          {activeTab === 'overview' && (
            <div className="space-y-5">

              {/* Quick facts grid */}
              {historicalInfo && Object.keys(historicalInfo).length > 0 && (
                <div className="card-hover">
                  <SectionHeader icon="📋" title="Quick Facts" subtitle="Verified historical data" />
                  <InfoGrid data={historicalInfo} />
                </div>
              )}

              {/* ML Predictions */}
              <div className="card-hover">
                <SectionHeader icon="🧠" title="Deep Learning Predictions" color="var(--teal-lt)"
                  subtitle="Top-5 categories predicted by MobileNetV2 model" />
                <div className="space-y-3">
                  {results.top_5_predictions?.map((p, i) => {
                    const pct = (p.confidence || 0) * 100
                    return (
                      <div key={i} className="flex items-center gap-3">
                        <span className="text-xs font-black w-5 text-center flex-shrink-0"
                          style={{ color: i === 0 ? 'var(--gold)' : 'var(--ivory-dim)' }}>{i + 1}</span>
                        <div className="flex-1">
                          <div className="flex justify-between mb-1">
                            <span className="text-sm font-semibold" style={{ color: i === 0 ? 'var(--ivory)' : 'var(--ivory-muted)' }}>
                              {p.monument_name?.replace(/_/g, ' ')}
                            </span>
                            <span className="text-xs font-bold" style={{ color: i === 0 ? 'var(--gold)' : 'var(--ivory-dim)' }}>
                              {pct.toFixed(1)}%
                            </span>
                          </div>
                          <div className="progress-gold">
                            <div className="progress-gold-fill" style={{ width: Math.max(pct, 2) + '%', opacity: i === 0 ? 1 : 0.45 }} />
                          </div>
                        </div>
                      </div>
                    )
                  })}
                </div>
              </div>

              {/* Alternative possibilities */}
              {specificId?.alternative_possibilities?.length > 0 && (
                <div className="card-hover">
                  <SectionHeader icon="🔄" title="Alternative Possibilities" color="var(--ivory-muted)" />
                  <div className="flex flex-wrap gap-2">
                    {specificId.alternative_possibilities.map((a, i) => (
                      <span key={i} className="badge-teal">{a.replace(/_/g, ' ')}</span>
                    ))}
                  </div>
                </div>
              )}

              {/* Interesting facts */}
              {historicalInfo?.interesting_facts && (
                <div className="card-hover">
                  <SectionHeader icon="✨" title="Interesting Facts" color="var(--amber)" />
                  <ul className="space-y-3">
                    {(Array.isArray(historicalInfo.interesting_facts)
                      ? historicalInfo.interesting_facts
                      : [historicalInfo.interesting_facts]
                    ).map((f, i) => (
                      <li key={i} className="fact-item">
                        <span className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-black flex-shrink-0"
                          style={{ background: 'rgba(232,160,32,0.15)', border: '1px solid rgba(232,160,32,0.3)', color: 'var(--amber)' }}>
                          {i + 1}
                        </span>
                        <span className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{f}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Similar monuments — now shows actual monument names */}
              {results.similar_monuments?.length > 0 && (
                <div className="card-hover">
                  <SectionHeader icon="🏛️" title="Similar Monuments to Explore" color="var(--jade-lt)" />
                  <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                    {results.similar_monuments.map((m, i) => (
                      <div key={i} className="flex items-center gap-2 p-2.5 rounded-lg"
                        style={{ background: 'rgba(64,145,108,0.06)', border: '1px solid rgba(64,145,108,0.2)' }}>
                        <span className="text-base flex-shrink-0">🏛️</span>
                        <span className="text-xs font-semibold" style={{ color: 'var(--jade-lt)' }}>{m}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* ══════════════════════════════════════════════════════════════
              HISTORY TAB
          ══════════════════════════════════════════════════════════════ */}
          {activeTab === 'history' && historicalInfo && (
            <div className="space-y-5">
              <div className="card-hover">
                <SectionHeader icon="📜" title={'Historical Information — ' + monumentName} />
                <InfoGrid data={historicalInfo} />
              </div>
              {historicalInfo.brief_history && (
                <div className="card-hover">
                  <SectionHeader icon="📖" title="Brief History" color="var(--teal-lt)" />
                  <p className="text-sm leading-relaxed font-medium" style={{ color: 'var(--ivory-muted)' }}>
                    {historicalInfo.brief_history}
                  </p>
                </div>
              )}
              {historicalInfo.interesting_facts && (
                <div className="card-hover">
                  <SectionHeader icon="✨" title="Interesting Facts" color="var(--amber)" />
                  <ul className="space-y-3">
                    {(Array.isArray(historicalInfo.interesting_facts)
                      ? historicalInfo.interesting_facts
                      : [historicalInfo.interesting_facts]
                    ).map((f, i) => (
                      <li key={i} className="fact-item">
                        <span className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-black flex-shrink-0"
                          style={{ background: 'rgba(232,160,32,0.15)', border: '1px solid rgba(232,160,32,0.3)', color: 'var(--amber)' }}>
                          {i + 1}
                        </span>
                        <span className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{f}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {historicalInfo.description && !historicalInfo.brief_history && (
                <div className="card-hover">
                  <p className="text-sm leading-relaxed font-medium" style={{ color: 'var(--ivory-muted)' }}>
                    {historicalInfo.description}
                  </p>
                </div>
              )}
            </div>
          )}
          {activeTab === 'history' && !historicalInfo && (
            <div className="card-hover text-center py-12">
              <p className="text-4xl mb-3">📜</p>
              <p className="text-lg font-bold mb-2" style={{ color: 'var(--ivory)' }}>Historical information unavailable</p>
              <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
                The AI could not fetch details for this monument. Try asking the chatbot for historical information.
              </p>
            </div>
          )}

          {/* ══════════════════════════════════════════════════════════════
              MAP & NEARBY TAB
          ══════════════════════════════════════════════════════════════ */}
          {activeTab === 'map' && (
            <div className="space-y-5">
              <div className="card-hover">
                <SectionHeader icon="🗺️" title={'Location — ' + monumentName} color="var(--teal-lt)" />
                <Suspense fallback={
                  <div className="h-64 rounded-xl skeleton flex items-center justify-center">
                    <p className="text-sm font-medium" style={{ color: 'var(--ivory-dim)' }}>Loading map…</p>
                  </div>
                }>
                  <MonumentMap monumentName={monumentName} location={location} nearbyMonuments={nearby} />
                </Suspense>
                {location && (
                  <p className="text-xs mt-2 font-medium text-center" style={{ color: 'var(--ivory-dim)' }}>
                    📍 {location} · Gold pin = this monument · Teal pins = nearby monuments
                  </p>
                )}
              </div>

              {nearby.length > 0 ? (
                <div className="card-hover">
                  <SectionHeader icon="🏯" title="Nearby Monuments to Visit" color="var(--jade-lt)"
                    subtitle="AI-recommended monuments near this location" />
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {nearby.map((nm, i) => (
                      <motion.div key={i} whileHover={{ scale: 1.02, y: -2 }} className="rec-card">
                        <div className="flex items-start justify-between gap-2 mb-2">
                          <h3 className="text-sm font-bold" style={{ color: 'var(--jade-lt)' }}>{nm.name}</h3>
                          <span className="badge-jade text-xs flex-shrink-0">{nm.category}</span>
                        </div>
                        <div className="flex flex-wrap gap-3 text-xs font-medium mb-2" style={{ color: 'var(--ivory-dim)' }}>
                          {nm.distance    && <span>📏 {nm.distance}</span>}
                          {nm.travel_time && <span>🚗 {nm.travel_time}</span>}
                          {nm.location    && <span>📍 {nm.location}</span>}
                        </div>
                        {nm.why_visit && (
                          <p className="text-xs font-medium" style={{ color: 'var(--ivory-muted)' }}>{nm.why_visit}</p>
                        )}
                      </motion.div>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="card-hover text-center py-8">
                  <p className="text-4xl mb-3">🗺️</p>
                  <p className="font-semibold" style={{ color: 'var(--ivory-muted)' }}>Nearby monuments data not available</p>
                  <p className="text-xs mt-1" style={{ color: 'var(--ivory-dim)' }}>
                    Ask the chatbot: "What monuments are near {monumentName}?"
                  </p>
                </div>
              )}
            </div>
          )}

          {/* ══════════════════════════════════════════════════════════════
              AI ANALYSIS TAB
          ══════════════════════════════════════════════════════════════ */}
          {activeTab === 'analysis' && (
            <div className="space-y-5">

              {/* AI identification details */}
              {specificId && (
                <div className="card-hover" style={{ borderColor: 'rgba(212,175,55,0.3)' }}>
                  <SectionHeader icon="🔍" title="AI Intelligent Identification"
                    subtitle="Groq LLaMA 3.3 70B analysis" />
                  <div className="flex items-center gap-3 mb-4">
                    <h3 className="text-2xl font-black gradient-gold">
                      {specificId.specific_name?.replace(/_/g, ' ')}
                    </h3>
                    <ConfBadge level={specificId.confidence_level} />
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4">
                    {specificId.location && (
                      <div className="p-3 rounded-lg"
                        style={{ background: 'rgba(42,157,143,0.06)', border: '1px solid rgba(42,157,143,0.2)' }}>
                        <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--teal-lt)' }}>📍 Location</p>
                        <p className="text-sm font-semibold" style={{ color: 'var(--ivory)' }}>{specificId.location}</p>
                      </div>
                    )}
                    {specificId.dynasty_period && (
                      <div className="p-3 rounded-lg"
                        style={{ background: 'rgba(192,132,252,0.06)', border: '1px solid rgba(192,132,252,0.2)' }}>
                        <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: '#C084FC' }}>👑 Dynasty / Period</p>
                        <p className="text-sm font-semibold" style={{ color: 'var(--ivory)' }}>{specificId.dynasty_period}</p>
                      </div>
                    )}
                  </div>
                  {specificId.reasoning && (
                    <div className="p-4 rounded-xl mb-3"
                      style={{ background: 'rgba(26,107,124,0.1)', border: '1px solid rgba(42,157,143,0.2)' }}>
                      <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--teal-lt)' }}>
                        🤖 AI Reasoning Process
                      </p>
                      <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--ivory-muted)' }}>
                        {specificId.reasoning}
                      </p>
                    </div>
                  )}
                  {specificId.visual_clues && (
                    <div className="p-4 rounded-xl mb-3"
                      style={{ background: 'rgba(212,175,55,0.06)', border: '1px solid rgba(212,175,55,0.2)' }}>
                      <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--gold)' }}>
                        👁️ Visual Clues Used
                      </p>
                      <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--ivory-muted)' }}>
                        {specificId.visual_clues}
                      </p>
                    </div>
                  )}
                  {specificId.alternative_possibilities?.length > 0 && (
                    <div>
                      <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--ivory-dim)' }}>
                        🔄 Alternative Possibilities
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {specificId.alternative_possibilities.map((a, i) => (
                          <span key={i} className="badge-teal">{a.replace(/_/g, ' ')}</span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Result stats */}
              <div className="card-hover">
                <SectionHeader icon="📊" title="Result Analysis" color="var(--amber)" />
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
                  {[
                    { label: 'ML Confidence',  value: confidence + '%',                                       color: 'var(--gold)'    },
                    { label: 'AI Confidence',  value: (specificId?.confidence_level || 'N/A').toUpperCase(), color: 'var(--jade-lt)' },
                    { label: 'Category',       value: results.monument_name?.replace(/_/g, ' ') || 'N/A',    color: 'var(--teal-lt)' },
                    { label: 'Specific Match', value: results.specific_monument ? 'Yes ✓' : 'No',            color: 'var(--amber)'   },
                  ].map((s, i) => (
                    <div key={i} className="stat-card">
                      <p className="text-xs font-semibold mb-1" style={{ color: 'var(--ivory-dim)' }}>{s.label}</p>
                      <p className="text-base font-black" style={{ color: s.color }}>{s.value}</p>
                    </div>
                  ))}
                </div>
                {imageInfo && (
                  <div className="flex flex-wrap gap-3 p-3 rounded-lg"
                    style={{ background: 'rgba(26,31,58,0.6)', border: '1px solid rgba(212,175,55,0.1)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest w-full mb-1" style={{ color: 'var(--ivory-dim)' }}>
                      🖼️ Image Details
                    </p>
                    <span className="text-xs font-semibold" style={{ color: 'var(--ivory-muted)' }}>
                      📐 {imageInfo.width}×{imageInfo.height}px
                    </span>
                    {imageInfo.filename && imageInfo.filename !== 'uploaded_image' && (
                      <span className="text-xs font-semibold" style={{ color: 'var(--ivory-muted)' }}>
                        📄 {imageInfo.filename}
                      </span>
                    )}
                  </div>
                )}
              </div>

              {/* Top-5 predictions detailed */}
              <div className="card-hover">
                <SectionHeader icon="🎯" title="Top-5 Model Predictions" color="var(--teal-lt)"
                  subtitle="Raw output from MobileNetV2 deep learning model" />
                <div className="space-y-3">
                  {results.top_5_predictions?.map((p, i) => {
                    const pct = (p.confidence || 0) * 100
                    return (
                      <div key={i} className="p-3 rounded-lg" style={{
                        background: i === 0 ? 'rgba(212,175,55,0.06)' : 'rgba(26,31,58,0.5)',
                        border: '1px solid ' + (i === 0 ? 'rgba(212,175,55,0.25)' : 'rgba(212,175,55,0.08)'),
                      }}>
                        <div className="flex items-center justify-between mb-2">
                          <div className="flex items-center gap-2">
                            <span className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-black"
                              style={{ background: i === 0 ? 'var(--gold)' : 'rgba(212,175,55,0.15)', color: i === 0 ? '#0D1020' : 'var(--gold)' }}>
                              {i + 1}
                            </span>
                            <span className="text-sm font-semibold" style={{ color: i === 0 ? 'var(--ivory)' : 'var(--ivory-muted)' }}>
                              {p.monument_name?.replace(/_/g, ' ')}
                            </span>
                          </div>
                          <span className="text-sm font-black" style={{ color: i === 0 ? 'var(--gold)' : 'var(--ivory-dim)' }}>
                            {pct.toFixed(2)}%
                          </span>
                        </div>
                        <div className="progress-gold">
                          <div className="progress-gold-fill" style={{ width: Math.max(pct, 1) + '%', opacity: i === 0 ? 1 : 0.4 }} />
                        </div>
                      </div>
                    )
                  })}
                </div>
              </div>
            </div>
          )}

        </motion.div>
      </AnimatePresence>
    </motion.div>
  )
}
