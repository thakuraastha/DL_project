import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const POPULAR_MONUMENTS = [
  'Taj Mahal', 'Red Fort', 'Qutub Minar', 'Chittorgarh Fort', 'Mehrangarh Fort',
  'Amber Fort', 'Mysore Palace', 'Hampi', 'Konark Sun Temple', 'Meenakshi Temple',
  'Ajanta Caves', 'Ellora Caves', 'Sanchi Stupa', 'Gateway of India', 'Hawa Mahal',
  'Fatehpur Sikri', "Humayun's Tomb", 'Khajuraho Temples', 'Mahabalipuram',
  'Gwalior Fort', 'Kumbhalgarh Fort', 'Jaisalmer Fort', 'Brihadeeswarar Temple',
]

const TIME_SLOTS = [
  { key: 'morning',   icon: '🌅', label: 'Morning',   color: 'var(--amber)' },
  { key: 'afternoon', icon: '☀️', label: 'Afternoon', color: 'var(--gold)' },
  { key: 'evening',   icon: '🌙', label: 'Evening',   color: 'var(--teal-lt)' },
]

function DayCard({ day, index }) {
  const [expanded, setExpanded] = useState(index === 0)

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      className="rounded-xl overflow-hidden"
      style={{ border: '1px solid rgba(212,175,55,0.2)' }}>

      {/* Day header */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between p-4 text-left transition-all hover:bg-[rgba(212,175,55,0.04)]"
        style={{ background: 'linear-gradient(135deg, rgba(26,31,58,0.95), rgba(20,24,48,0.95))' }}>
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl flex items-center justify-center text-lg font-black"
            style={{ background: 'linear-gradient(135deg, rgba(212,175,55,0.2), rgba(212,175,55,0.08))', border: '1px solid rgba(212,175,55,0.35)', color: 'var(--gold)' }}>
            {day.day}
          </div>
          <div>
            <p className="text-xs font-bold uppercase tracking-widest" style={{ color: 'var(--ivory-dim)' }}>Day {day.day}</p>
            <p className="text-base font-black" style={{ color: 'var(--ivory)' }}>{day.theme}</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {day.local_food && (
            <span className="hidden md:flex items-center gap-1 text-xs font-semibold px-2 py-1 rounded-full"
              style={{ background: 'rgba(232,160,32,0.1)', border: '1px solid rgba(232,160,32,0.25)', color: 'var(--amber)' }}>
              🍽️ {day.local_food}
            </span>
          )}
          <span className="text-lg" style={{ color: 'var(--ivory-dim)' }}>{expanded ? '▼' : '▶'}</span>
        </div>
      </button>

      {/* Day content */}
      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.3 }}
            className="overflow-hidden"
            style={{ background: 'rgba(13,16,32,0.6)', borderTop: '1px solid rgba(212,175,55,0.1)' }}>
            <div className="p-4 space-y-3">
              {TIME_SLOTS.map(slot => {
                const slotData = day[slot.key]
                if (!slotData) return null
                return (
                  <div key={slot.key} className="flex gap-3">
                    <div className="flex flex-col items-center gap-1 flex-shrink-0">
                      <div className="w-8 h-8 rounded-lg flex items-center justify-center text-base"
                        style={{ background: `${slot.color}15`, border: `1px solid ${slot.color}30` }}>
                        {slot.icon}
                      </div>
                      <div className="w-0.5 flex-1 rounded-full" style={{ background: `${slot.color}20`, minHeight: '20px' }} />
                    </div>
                    <div className="flex-1 pb-3">
                      <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: slot.color }}>
                        {slot.label}
                      </p>
                      <p className="text-sm font-bold mb-0.5" style={{ color: 'var(--ivory)' }}>
                        {slotData.monument || slotData.place || slotData.activity}
                      </p>
                      <p className="text-xs font-medium mb-1" style={{ color: 'var(--ivory-muted)' }}>
                        {slotData.activity}
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {slotData.duration && (
                          <span className="text-xs font-semibold px-2 py-0.5 rounded-full"
                            style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', color: 'var(--ivory-dim)' }}>
                            ⏱ {slotData.duration}
                          </span>
                        )}
                        {slotData.tip && (
                          <span className="text-xs font-semibold px-2 py-0.5 rounded-full"
                            style={{ background: 'rgba(116,198,157,0.08)', border: '1px solid rgba(116,198,157,0.2)', color: '#74C69D' }}>
                            💡 {slotData.tip}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                )
              })}

              {/* Local food */}
              {day.local_food && (
                <div className="flex items-center gap-2 p-3 rounded-lg"
                  style={{ background: 'rgba(232,160,32,0.06)', border: '1px solid rgba(232,160,32,0.15)' }}>
                  <span className="text-lg">🍽️</span>
                  <div>
                    <p className="text-xs font-bold uppercase tracking-widest" style={{ color: 'var(--amber)' }}>Must Try Today</p>
                    <p className="text-sm font-semibold" style={{ color: 'var(--ivory-muted)' }}>{day.local_food}</p>
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

export default function TravelPlanner() {
  const [monument,     setMonument]     = useState('')
  const [days,         setDays]         = useState(3)
  const [itinerary,    setItinerary]    = useState(null)
  const [loading,      setLoading]      = useState(false)
  const [error,        setError]        = useState(null)
  const [showDropdown, setShowDropdown] = useState(false)

  const generateItinerary = async () => {
    if (!monument.trim()) { setError('Please enter a monument name'); return }
    setLoading(true)
    setError(null)
    setItinerary(null)
    try {
      const res = await fetch('http://localhost:8000/travel-itinerary', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ monument_name: monument, days }),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      setItinerary(data)
    } catch (e) {
      setError(e.message || 'Failed to generate itinerary. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto">
      {/* Setup */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="card mb-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-12 h-12 rounded-xl flex items-center justify-center text-2xl"
            style={{ background: 'rgba(116,198,157,0.12)', border: '1px solid rgba(116,198,157,0.3)' }}>
            🗺️
          </div>
          <div>
            <h2 className="text-2xl font-black gradient-gold">Travel Planner</h2>
            <p className="text-xs font-medium" style={{ color: 'var(--ivory-muted)' }}>
              AI-generated heritage travel itinerary
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-[1fr_auto] gap-4 mb-5">
          {/* Monument */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--gold)' }}>
              Primary Monument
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

          {/* Days */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-widest mb-2" style={{ color: 'var(--ivory-dim)' }}>
              Days
            </label>
            <div className="flex gap-2">
              {[2, 3, 5].map(d => (
                <button key={d} onClick={() => setDays(d)}
                  className="w-12 h-12 rounded-xl font-black text-base transition-all hover:scale-105"
                  style={{
                    background: days === d ? 'rgba(212,175,55,0.15)' : 'rgba(26,31,58,0.8)',
                    border: `1.5px solid ${days === d ? 'rgba(212,175,55,0.5)' : 'rgba(212,175,55,0.1)'}`,
                    color: days === d ? 'var(--gold)' : 'var(--ivory-dim)',
                  }}>
                  {d}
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

        <button onClick={generateItinerary} disabled={loading || !monument.trim()}
          className="btn-gold w-full disabled:opacity-40 disabled:cursor-not-allowed">
          {loading ? (
            <span className="flex items-center justify-center gap-2">
              <span className="w-4 h-4 border-2 border-[#0D1020] border-t-transparent rounded-full animate-spin" />
              Planning your trip…
            </span>
          ) : `🗺️ Plan ${days}-Day Trip`}
        </button>
      </motion.div>

      {/* Itinerary output */}
      <AnimatePresence>
        {itinerary && (
          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} className="space-y-5">

            {/* Trip header */}
            <div className="card" style={{ borderColor: 'rgba(116,198,157,0.3)' }}>
              <h2 className="text-2xl font-black gradient-gold mb-2">{itinerary.trip_title}</h2>
              <div className="flex flex-wrap gap-2 mb-4">
                {itinerary.base_city && (
                  <span className="badge-teal">🏨 Base: {itinerary.base_city}</span>
                )}
                {itinerary.best_season && (
                  <span className="badge-gold">🌤️ {itinerary.best_season}</span>
                )}
                <span className="badge-jade">📅 {days} Days</span>
              </div>

              {/* Heritage highlights */}
              {itinerary.heritage_highlights?.length > 0 && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                  {itinerary.heritage_highlights.map((h, i) => (
                    <div key={i} className="flex items-start gap-2 p-3 rounded-lg"
                      style={{ background: 'rgba(116,198,157,0.06)', border: '1px solid rgba(116,198,157,0.15)' }}>
                      <span className="text-base flex-shrink-0">⭐</span>
                      <p className="text-xs font-semibold" style={{ color: 'var(--ivory-muted)' }}>{h}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Day-by-day */}
            <div className="space-y-3">
              <p className="text-xs font-bold uppercase tracking-widest" style={{ color: 'var(--ivory-dim)' }}>
                Day-by-Day Itinerary
              </p>
              {itinerary.days?.map((day, i) => (
                <DayCard key={i} day={day} index={i} />
              ))}
            </div>

            {/* Practical info */}
            {itinerary.practical_info && (
              <div className="card-hover">
                <div className="section-header">
                  <div className="section-icon" style={{ background: 'rgba(42,157,143,0.1)', border: '1px solid rgba(42,157,143,0.3)' }}>ℹ️</div>
                  <h2 className="text-lg font-bold" style={{ color: 'var(--teal-lt)' }}>Practical Information</h2>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {[
                    { key: 'how_to_reach',    icon: '✈️', label: 'How to Reach' },
                    { key: 'local_transport', icon: '🚗', label: 'Local Transport' },
                    { key: 'budget_estimate', icon: '💰', label: 'Budget Estimate' },
                    { key: 'avoid',           icon: '⚠️', label: 'Things to Avoid' },
                  ].filter(f => itinerary.practical_info[f.key]).map((f, i) => (
                    <div key={i} className="p-3 rounded-lg"
                      style={{ background: 'rgba(26,31,58,0.6)', border: '1px solid rgba(212,175,55,0.1)' }}>
                      <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: 'var(--gold)' }}>
                        {f.icon} {f.label}
                      </p>
                      <p className="text-sm font-medium" style={{ color: 'var(--ivory-muted)' }}>
                        {itinerary.practical_info[f.key]}
                      </p>
                    </div>
                  ))}
                </div>

                {itinerary.practical_info.must_carry?.length > 0 && (
                  <div className="mt-4 p-3 rounded-lg"
                    style={{ background: 'rgba(116,198,157,0.06)', border: '1px solid rgba(116,198,157,0.15)' }}>
                    <p className="text-xs font-bold uppercase tracking-widest mb-2" style={{ color: '#74C69D' }}>
                      🎒 Must Carry
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {itinerary.practical_info.must_carry.map((item, i) => (
                        <span key={i} className="badge-jade text-xs">{item}</span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            <div className="text-center">
              <button onClick={() => { setItinerary(null); setMonument('') }} className="btn-outline-gold">
                🗺️ Plan Another Trip
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
