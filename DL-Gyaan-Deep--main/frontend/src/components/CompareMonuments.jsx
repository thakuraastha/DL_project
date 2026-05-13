import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const POPULAR = [
  'Taj Mahal', 'Red Fort', 'Qutub Minar', 'India Gate', 'Chittorgarh Fort',
  'Mehrangarh Fort', 'Amber Fort', 'Mysore Palace', 'Hampi', 'Konark Sun Temple',
  'Meenakshi Temple', 'Ajanta Caves', 'Ellora Caves', 'Sanchi Stupa',
  'Gateway of India', 'Hawa Mahal', 'Fatehpur Sikri', "Humayun's Tomb",
  'Khajuraho Temples', 'Mahabalipuram', 'Victoria Memorial', 'Gwalior Fort',
  'Kumbhalgarh Fort', 'Jaisalmer Fort', 'Brihadeeswarar Temple',
]

function MonumentCard({ data, accent }) {
  if (!data) return null
  const fields = [
    { key: 'location',     icon: '📍', label: 'Location' },
    { key: 'built_year',   icon: '📅', label: 'Built' },
    { key: 'built_by',     icon: '👑', label: 'Built By' },
    { key: 'architecture', icon: '🏛️', label: 'Architecture' },
    { key: 'material',     icon: '🪨', label: 'Material' },
    { key: 'height_or_size', icon: '📏', label: 'Size' },
    { key: 'unesco',       icon: '🏆', label: 'UNESCO' },
    { key: 'best_time',    icon: '🌤️', label: 'Best Time' },
    { key: 'entry_fee',    icon: '🎟️', label: 'Entry Fee' },
    { key: 'visitors_per_year', icon: '👥', label: 'Annual Visitors' },
  ].filter(f => data[f.key])

  return (
    <div className="rounded-xl overflow-hidden" style={{ border: `1px solid ${accent}40` }}>
      {/* Header */}
      <div className="p-4" style={{ background: `${accent}15`, borderBottom: `1px solid ${accent}30` }}>
        <h3 className="text-xl font-black" style={{ color: accent }}>{data.name}</h3>
        {data.location && <p className="text-xs font-medium mt-1" style={{ color: 'var(--ivory-muted)' }}>📍 {data.location}</p>}
      </div>

      {/* Fields */}
      <div className="p-4 space-y-2.5" style={{ background: 'rgba(13,16,32,0.6)' }}>
        {fields.map((f, i) => (
          <div key={i} className="flex items-start gap-2">
            <span className="text-sm flex-shrink-0 mt-0.5">{f.icon}</span>
            <div>
              <span className="text-[10px] font-bold uppercase tracking-widest" style={{ color: `${accent}90` }}>{f.label}: </span>
              <span className="text-sm font-semibold" style={{ color: 'var(--ivory)' }}>{data[f.key]}</span>
            </div>
          </div>
        ))}
      </div>

      {/* Significance */}
      {data.significance && (
        <div className="p-4" style={{ background: `${accent}08`, borderTop: `1px solid ${accent}20` }}>
          <p className="text-xs font-bold uppercase tracking-widest mb-1.5" style={{ color: accent }}>Significance</p>
          <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--ivory-muted)' }}>{data.significance}</p>
        </div>
      )}

      {/* Unique feature */}
      {data.unique_feature && (
        <div className="p-4" style={{ borderTop: `1px solid ${accent}15` }}>
          <p className="text-xs font-bold uppercase tracking-widest mb-1.5" style={{ color: accent }}>✨ Unique Feature</p>
          <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{data.unique_feature}</p>
        </div>
      )}
    </div>
  )
}

function ComparisonRow({ label, val1, val2, icon }) {
  return (
    <div className="grid grid-cols-[1fr_auto_1fr] gap-3 items-start py-3 border-b border-[rgba(212,175,55,0.08)]">
      <p className="text-sm font-medium text-right" style={{ color: 'var(--ivory-muted)' }}>{val1}</p>
      <div className="flex flex-col items-center gap-1 px-2">
        <span className="text-base">{icon}</span>
        <p className="text-[9px] font-bold uppercase tracking-widest text-center whitespace-nowrap" style={{ color: 'var(--ivory-dim)' }}>{label}</p>
      </div>
      <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{val2}</p>
    </div>
  )
}

export default function CompareMonuments() {
  const [m1,       setM1]       = useState('')
  const [m2,       setM2]       = useState('')
  const [result,   setResult]   = useState(null)
  const [loading,  setLoading]  = useState(false)
  const [error,    setError]    = useState(null)
  const [show1,    setShow1]    = useState(false)
  const [show2,    setShow2]    = useState(false)

  const handleCompare = async () => {
    if (!m1.trim() || !m2.trim()) { setError('Please select or enter both monuments'); return }
    if (m1.trim().toLowerCase() === m2.trim().toLowerCase()) { setError('Please select two different monuments'); return }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const res = await fetch('http://localhost:8000/compare-monuments', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ monument1: m1.trim(), monument2: m2.trim() }),
      })
      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(err.detail || `HTTP ${res.status}`)
      }
      const data = await res.json()
      setResult(data)
    } catch (e) {
      setError(e.message || 'Comparison failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const MonumentInput = ({ value, onChange, placeholder, show, setShow, id }) => (
    <div className="relative">
      <input
        value={value}
        onChange={e => { onChange(e.target.value); setShow(true) }}
        onFocus={() => setShow(true)}
        onBlur={() => setTimeout(() => setShow(false), 200)}
        placeholder={placeholder}
        className="input-royal w-full"
        id={id}
      />
      {show && (
        <div className="absolute top-full left-0 right-0 mt-1 rounded-xl overflow-hidden z-20 max-h-52 overflow-y-auto"
          style={{ background: '#1A1F3A', border: '1px solid rgba(212,175,55,0.3)', boxShadow: '0 8px 32px rgba(0,0,0,0.6)' }}>
          {POPULAR.filter(p => !value || p.toLowerCase().includes(value.toLowerCase())).map((p, i) => (
            <button key={i} onMouseDown={() => { onChange(p); setShow(false) }}
              className="w-full text-left px-4 py-2.5 text-sm font-medium transition-colors hover:bg-[rgba(212,175,55,0.1)]"
              style={{ color: 'var(--ivory-muted)', borderBottom: '1px solid rgba(212,175,55,0.06)' }}>
              🏛️ {p}
            </button>
          ))}
        </div>
      )}
    </div>
  )

  return (
    <div className="max-w-5xl mx-auto">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="card">

        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full mb-4"
            style={{ background: 'rgba(212,175,55,0.08)', border: '1px solid rgba(212,175,55,0.25)' }}>
            <span className="w-2 h-2 rounded-full bg-[var(--gold)] animate-pulse" />
            <span className="text-xs font-bold tracking-widest uppercase" style={{ color: 'var(--gold)' }}>AI-Powered Comparison</span>
          </div>
          <h2 className="text-3xl font-black gradient-gold mb-2">Compare Monuments</h2>
          <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
            Select any two Indian heritage monuments for a deep AI-powered side-by-side analysis
          </p>
        </div>

        {/* Input row */}
        <div className="grid grid-cols-1 md:grid-cols-[1fr_auto_1fr] gap-4 items-end mb-6">
          <div>
            <label className="block text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--gold)' }}>
              Monument 1
            </label>
            <MonumentInput value={m1} onChange={setM1} placeholder="e.g. Taj Mahal" show={show1} setShow={setShow1} id="m1" />
          </div>

          <div className="flex items-center justify-center">
            <div className="w-10 h-10 rounded-full flex items-center justify-center text-lg font-black"
              style={{ background: 'rgba(212,175,55,0.1)', border: '1px solid rgba(212,175,55,0.3)', color: 'var(--gold)' }}>
              ⚖️
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--teal-lt)' }}>
              Monument 2
            </label>
            <MonumentInput value={m2} onChange={setM2} placeholder="e.g. Red Fort" show={show2} setShow={setShow2} id="m2" />
          </div>
        </div>

        {/* Popular pairs */}
        <div className="mb-6">
          <p className="text-xs font-bold uppercase tracking-widest mb-3" style={{ color: 'var(--ivory-dim)' }}>Popular Comparisons</p>
          <div className="flex flex-wrap gap-2">
            {[
              ['Taj Mahal', 'Red Fort'],
              ['Chittorgarh Fort', 'Mehrangarh Fort'],
              ['Ajanta Caves', 'Ellora Caves'],
              ['Konark Sun Temple', 'Meenakshi Temple'],
              ['Hampi', 'Mahabalipuram'],
            ].map(([a, b], i) => (
              <button key={i} onClick={() => { setM1(a); setM2(b) }}
                className="text-xs px-3 py-1.5 rounded-full font-semibold transition-all hover:scale-105"
                style={{ background: 'rgba(26,107,124,0.1)', border: '1px solid rgba(42,157,143,0.25)', color: 'var(--teal-lt)' }}>
                {a} vs {b}
              </button>
            ))}
          </div>
        </div>

        {/* Compare button */}
        <button onClick={handleCompare} disabled={loading || !m1.trim() || !m2.trim()}
          className="btn-gold w-full text-base disabled:opacity-40 disabled:cursor-not-allowed">
          {loading ? (
            <span className="flex items-center justify-center gap-2">
              <span className="w-5 h-5 border-2 border-[#0D1020] border-t-transparent rounded-full animate-spin" />
              Generating AI Comparison…
            </span>
          ) : '⚖️ Compare Monuments'}
        </button>

        {/* Error */}
        <AnimatePresence>
          {error && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="mt-4 p-4 rounded-xl" style={{ background: 'rgba(139,26,26,0.12)', border: '1px solid rgba(178,34,34,0.35)' }}>
              <p className="text-sm font-semibold text-[#F08080]">⚠️ {error}</p>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>

      {/* ── Results ─────────────────────────────────────────────────────── */}
      <AnimatePresence>
        {result && (
          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} className="mt-8 space-y-6">

            {/* Side-by-side cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <MonumentCard data={result.monument1} accent="var(--gold)" />
              <MonumentCard data={result.monument2} accent="var(--teal-lt)" />
            </div>

            {/* Head-to-head comparison */}
            {result.comparison && (
              <div className="card-hover">
                <div className="section-header">
                  <div className="section-icon" style={{ background: 'rgba(212,175,55,0.1)', border: '1px solid rgba(212,175,55,0.3)' }}>⚖️</div>
                  <h2 className="text-lg font-bold" style={{ color: 'var(--gold)' }}>Head-to-Head Comparison</h2>
                </div>

                {/* Column headers */}
                <div className="grid grid-cols-[1fr_auto_1fr] gap-3 mb-2 pb-2 border-b border-[rgba(212,175,55,0.15)]">
                  <p className="text-sm font-black text-right" style={{ color: 'var(--gold)' }}>{result.monument1?.name}</p>
                  <div className="w-16" />
                  <p className="text-sm font-black" style={{ color: 'var(--teal-lt)' }}>{result.monument2?.name}</p>
                </div>

                <ComparisonRow label="Age"          icon="📅" val1={result.monument1?.built_year}   val2={result.monument2?.built_year} />
                <ComparisonRow label="Builder"      icon="👑" val1={result.monument1?.built_by}     val2={result.monument2?.built_by} />
                <ComparisonRow label="Architecture" icon="🏛️" val1={result.monument1?.architecture} val2={result.monument2?.architecture} />
                <ComparisonRow label="UNESCO"       icon="🏆" val1={result.monument1?.unesco}       val2={result.monument2?.unesco} />
                <ComparisonRow label="Entry Fee"    icon="🎟️" val1={result.monument1?.entry_fee}    val2={result.monument2?.entry_fee} />
                <ComparisonRow label="Visitors/yr"  icon="👥" val1={result.monument1?.visitors_per_year} val2={result.monument2?.visitors_per_year} />

                {/* Additional rich comparison fields */}
                {result.comparison.which_older && (
                  <div className="mt-4 p-3 rounded-lg"
                    style={{ background: 'rgba(212,175,55,0.05)', border: '1px solid rgba(212,175,55,0.15)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--gold)' }}>⏳ Age Comparison</p>
                    <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{result.comparison.which_older}</p>
                  </div>
                )}
                {result.comparison.architectural_contrast && (
                  <div className="mt-3 p-3 rounded-lg"
                    style={{ background: 'rgba(42,157,143,0.05)', border: '1px solid rgba(42,157,143,0.15)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--teal-lt)' }}>🏗️ Architectural Contrast</p>
                    <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{result.comparison.architectural_contrast}</p>
                  </div>
                )}
                {result.comparison.cultural_contrast && (
                  <div className="mt-3 p-3 rounded-lg"
                    style={{ background: 'rgba(192,132,252,0.05)', border: '1px solid rgba(192,132,252,0.15)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: '#C084FC' }}>🎭 Cultural Contrast</p>
                    <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{result.comparison.cultural_contrast}</p>
                  </div>
                )}
              </div>
            )}

            {/* Similarities & Differences */}
            {result.comparison && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                <div className="card-jade">
                  <p className="text-sm font-bold mb-3" style={{ color: 'var(--jade-lt)' }}>✅ Similarities</p>
                  <ul className="space-y-2">
                    {result.comparison.similarities?.map((s, i) => (
                      <li key={i} className="flex items-start gap-2 text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
                        <span className="text-[var(--jade-lt)] mt-0.5 flex-shrink-0">•</span>{s}
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="card-crimson">
                  <p className="text-sm font-bold mb-3" style={{ color: '#F08080' }}>🔄 Key Differences</p>
                  <ul className="space-y-2">
                    {result.comparison.differences?.map((d, i) => (
                      <li key={i} className="flex items-start gap-2 text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
                        <span className="text-[#F08080] mt-0.5 flex-shrink-0">•</span>{d}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            )}

            {/* Verdicts */}
            {result.comparison && (
              <div className="card-hover">
                <div className="section-header">
                  <div className="section-icon" style={{ background: 'rgba(232,160,32,0.1)', border: '1px solid rgba(232,160,32,0.3)' }}>🏅</div>
                  <h2 className="text-lg font-bold" style={{ color: 'var(--amber)' }}>AI Verdicts</h2>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {[
                    { label: 'Historical Significance', value: result.comparison.verdict_history,      icon: '📜', color: 'var(--gold)' },
                    { label: 'Architecture',            value: result.comparison.verdict_architecture, icon: '🏛️', color: 'var(--teal-lt)' },
                    { label: 'Best for Tourism',        value: result.comparison.verdict_tourism,      icon: '🧳', color: 'var(--jade-lt)' },
                  ].map((v, i) => v.value && (
                    <div key={i} className="p-4 rounded-xl" style={{ background: `${v.color}08`, border: `1px solid ${v.color}25` }}>
                      <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: v.color }}>
                        {v.icon} {v.label}
                      </p>
                      <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{v.value}</p>
                    </div>
                  ))}
                </div>
                {result.comparison.combined_visit && (
                  <div className="mt-4 p-4 rounded-xl" style={{ background: 'rgba(212,175,55,0.05)', border: '1px solid rgba(212,175,55,0.2)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--gold)' }}>🗺️ Combined Visit Advice</p>
                    <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{result.comparison.combined_visit}</p>
                  </div>
                )}
              </div>
            )}

            {/* Fun facts */}
            {result.fun_facts?.length > 0 && (
              <div className="card-hover">
                <div className="section-header">
                  <div className="section-icon" style={{ background: 'rgba(116,198,157,0.1)', border: '1px solid rgba(116,198,157,0.3)' }}>🎯</div>
                  <h2 className="text-lg font-bold" style={{ color: '#74C69D' }}>Fun Facts</h2>
                </div>
                <div className="space-y-3">
                  {result.fun_facts.map((f, i) => (
                    <div key={i} className="flex items-start gap-3 p-3 rounded-lg"
                      style={{ background: 'rgba(116,198,157,0.05)', border: '1px solid rgba(116,198,157,0.15)' }}>
                      <span className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-black flex-shrink-0"
                        style={{ background: 'rgba(116,198,157,0.2)', color: '#74C69D' }}>{i + 1}</span>
                      <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>{f}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
